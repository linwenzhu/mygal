// Independent Model Router adaptation, based on the pinned MIT upstream's
// config -> Session authorization -> dispatch -> result flow. No live Host mount.
import {
  GuardError, asUsd, count, digest, exactKeys, identifier, need, offline, policyConfig, publicText,
  route, routeKey, safeCwd, sameRoute, string,
} from './contract.mjs';

function delayError(signal) {
  return signal.reason instanceof GuardError ? signal.reason : new GuardError('CANCELLED', 'Parent cancelled the trial.');
}

async function until(promise, signal) {
  // Handle both a late rejection and cancellation without leaving event listeners.
  const operation = Promise.resolve(promise);
  if (signal.aborted) {
    operation.catch(() => {});
    throw delayError(signal);
  }
  let abort;
  try {
    return await Promise.race([operation, new Promise((_, reject) => {
      abort = () => reject(delayError(signal));
      signal.addEventListener('abort', abort, { once: true });
    })]);
  } finally {
    signal.removeEventListener('abort', abort);
  }
}

function clock(ms, code) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(new GuardError(code, 'The operation exceeded its local wait limit.')), ms);
  return { signal: controller.signal, close: () => clearTimeout(timer) };
}

function errorDetails(error, fallback) {
  return {
    code: typeof error?.code === 'string' && /^[A-Z][A-Z_0-9]{0,63}$/.test(error.code) ? error.code : fallback,
    message: publicText(error instanceof Error ? error.message : null),
  };
}

function hostServices(ctx, policyHandle) {
  const agents = ctx?.get?.('agents');
  const sessions = ctx?.get?.('sessions');
  const llm = ctx?.get?.('llm');
  const subagents = ctx?.get?.('subagents');
  need(typeof agents?.get === 'function' && typeof sessions?.get === 'function' &&
    typeof llm?.listProviders === 'function' && typeof llm?.listModels === 'function' &&
    typeof subagents?.getProvider === 'function' && typeof subagents?.startActivation === 'function' &&
    typeof policyHandle?.stateOf === 'function', 'HOST_MISSING', 'Required catalog, live session, policy or spawn port is unavailable.');
  return { agents, sessions, llm, subagents };
}

export function approvedSession(agent, parent, child, services, policyHandle) {
  const { sessions, agents } = services;
  const id = identifier(agent?.id, 'NO_SESSION');
  const session = sessions.get(id);
  need(session && session === agent.session && agents.get(id) === agent &&
    session.inheritedEventCount === 0, 'NO_SESSION', 'Use the exact live isolated parent Session.');
  const current = agent.model?.current?.();
  need(sameRoute(current, parent), 'PARENT_MISMATCH', 'Active parent route differs from the approved route.');
  const allowlist = policyHandle.stateOf(session);
  need(Array.isArray(allowlist) && allowlist.length > 0, 'NO_POLICY', 'A verified explicit Session policy is required.');
  const routes = new Set();
  for (const value of allowlist) {
    const entry = routeKey(route(value));
    need(!routes.has(entry), 'INVALID_POLICY', 'Session policy contains repeated pairs.');
    routes.add(entry);
  }
  need(routes.has(routeKey(child)), 'UNAUTHORIZED_ROUTE', 'Exact child route is absent from the Session allowlist.');
  return id;
}

async function checkCatalog(llm, targets, signal) {
  const providers = await until(llm.listProviders(), signal);
  need(Array.isArray(providers), 'BAD_CATALOG', 'Invalid provider inventory.');
  for (const target of targets) {
    need(providers.filter((p) => p?.id === target.provider).length === 1, 'NO_PROVIDER', 'Approved provider is missing or ambiguous.');
    const models = await until(llm.listModels(target.provider), signal);
    need(Array.isArray(models) && models.every((m) => m?.provider === target.provider &&
      typeof m.id === 'string' && m.id !== ''), 'BAD_CATALOG', 'Model inventory is invalid or cross-provider.');
    need(new Set(models.map((m) => m.id)).size === models.length, 'BAD_CATALOG', 'Model inventory is ambiguous.');
    need(models.some((m) => m.id === target.model), 'NO_MODEL', 'Approved exact model is absent from the Host catalog.');
  }
}

function readChildRoute(agents, id) {
  const choice = agents.get(id)?.model?.current?.();
  return choice ? route({ provider: choice.provider, model: choice.model }) : null;
}

function outputOf(result) {
  const rows = Array.isArray(result?.output) ? result.output : [];
  return publicText(rows.filter((row) => row?.type === 'text')
    .map(({ text }) => typeof text === 'string' ? text : '').join('\n').trim());
}

function prepare(input, config) {
  exactKeys(input, ['trialId', 'provider', 'model', 'cwd', 'brief'], ['retry']);
  const requested = route({ provider: input.provider, model: input.model });
  const child = config.children.get(routeKey(requested));
  need(child, 'UNKNOWN_ROUTE', 'Exact provider/model is not approved. No fallback.');
  const trial = identifier(input.trialId, 'INVALID_TRIAL');
  const brief = string(input.brief, 8192, 'INVALID_BRIEF');
  need(input.retry === undefined || typeof input.retry === 'boolean', 'INVALID_RETRY', 'Retry must be explicit.');
  const cwd = safeCwd(config.workspaceRoot, input.cwd);
  const intentHash = digest({ scope: 'M22-R', parent: config.parent.route, child: requested, brief });
  return { trial, requested, child, brief, cwd, intentHash, retry: input.retry === true };
}

export function inspect(contract, input) {
  offline();
  const config = policyConfig(contract);
  const plan = prepare(input, config);
  return { requested: plan.requested, parent: config.parent.route, intentHash: plan.intentHash,
    parentUsd: asUsd(config.parent.usd), childUsd: asUsd(plan.child.usd),
    combinedUsd: asUsd(config.parent.usd + plan.child.usd) };
}

export function createOfflineRouter({ ctx, policyHandle, contract, ledger, timeoutMs = 30000, cleanupTimeoutMs = 3000 }) {
  offline();
  const config = policyConfig(contract);
  need(count(timeoutMs, 300_000) > 0 && count(cleanupTimeoutMs, 60_000) > 0, 'INVALID_TIMEOUT', 'Use positive local deadlines.');

  return Object.freeze({
    async delegate(input, exec) {
      const trial = prepare(input, config);
      need(exec?.signal instanceof AbortSignal, 'NO_SIGNAL', 'A parent cancellation signal is required.');
      if (exec.signal.aborted) throw delayError(exec.signal);
      const services = hostServices(ctx, policyHandle);
      const { agents, llm, subagents } = services;
      const deadline = clock(timeoutMs, 'TIMEOUT');
      const signal = AbortSignal.any([exec.signal, deadline.signal]);
      let reserved;
      let activation;
      let cleanupDeferred = false;
      const result = {
        status: 'awaiting-reconciliation', requested: trial.requested, selected: trial.child.route, fallback: false,
        hostChildRoute: 'unknown', providerReturnedIdentity: 'unknown', providerUsage: 'unknown',
        parentId: null, childId: null, stopReason: 'unknown', output: null, diagnostic: null,
        error: null, cleanupError: null,
      };

      try {
        const spawn = subagents.getProvider('spawn');
        need(spawn && typeof spawn.prepareContinuable === 'function', 'NO_SPAWN', 'A local spawn backend is required.');
        const parentId = approvedSession(exec.agent, config.parent.route, trial.requested, services, policyHandle);
        await checkCatalog(llm, [config.parent.route, trial.requested], signal);
        // The allowlist and active parent may have changed during discovery.
        approvedSession(exec.agent, config.parent.route, trial.requested, services, policyHandle);
        need(subagents.getProvider('spawn') === spawn, 'HOST_CHANGED', 'Spawn backend changed during preflight.');
        const cwd = safeCwd(config.workspaceRoot, trial.cwd);
        if (signal.aborted) throw delayError(signal);
        reserved = ledger.reserve({ ...trial, parentId, parent: config.parent, approvalRef: config.approvalRef });
        Object.assign(result, reserved, { parentId });

        // Packaged rc.5 uses flattened SubagentActivationSpec. maxDepth: 1
        // and maxTokens request bounded choices but do not prove provider caps.
        const pending = Promise.resolve().then(() => {
          if (signal.aborted) throw delayError(signal);
          approvedSession(exec.agent, config.parent.route, trial.requested, services, policyHandle);
          need(subagents.getProvider('spawn') === spawn, 'HOST_CHANGED', 'Spawn backend changed during reservation.');
          safeCwd(config.workspaceRoot, cwd);
          return subagents.startActivation({
            provider: 'spawn', label: 'MyGal M22-R synthetic trial', parent: exec.agent, cwd,
            prompt: [{ type: 'text', text: trial.brief }], signal, delivery: 'caller', maxDepth: 1,
            agentOptions: { ...trial.requested, maxTokens: trial.child.caps.tokens.output },
          });
        });
        try {
          activation = await until(pending, signal);
        } catch (error) {
          if (signal.aborted) {
            cleanupDeferred = true;
            void pending.then(async (late) => {
              Promise.resolve(late?.result).catch(() => {});
              try {
                ledger.bindChild(reserved.fingerprint, late.childId);
              } finally {
                await late?.dispose?.();
              }
            }).catch(() => { /* original hold remains in the ledger */ });
          }
          throw error;
        }
        result.childId = identifier(activation?.childId, 'INVALID_CHILD');
        ledger.bindChild(reserved.fingerprint, result.childId);
        const initialChild = readChildRoute(agents, result.childId);
        if (initialChild) result.hostChildRoute = initialChild;
        need(!initialChild || sameRoute(initialChild, trial.requested), 'CHILD_MISMATCH', 'Observed child route differs from approved pair.');
        need(typeof activation?.result?.then === 'function', 'INVALID_CHILD', 'Missing Host result.');
        const childResult = await until(activation.result, signal);
        result.stopReason = publicText(childResult?.stopReason) ?? 'unknown';
        result.diagnostic = publicText(childResult?.diagnostic);
        const laterChild = readChildRoute(agents, result.childId) ?? initialChild;
        if (laterChild) result.hostChildRoute = laterChild;
        result.fallback = childResult?.fallback === true;
        need(childResult?.fallback === undefined || childResult.fallback === false,
          'UNEXPECTED_FALLBACK', 'Unexpected Host fallback indication. Hold the budget for reconciliation.');
        need(laterChild, 'UNKNOWN_CHILD_ROUTE', 'Host child route is unavailable.');
        need(sameRoute(laterChild, trial.requested), 'CHILD_MISMATCH', 'Observed child route differs from approved pair.');
        result.output = outputOf(childResult);
        need(result.stopReason === 'completed', 'CHILD_NOT_COMPLETED', 'Child did not complete successfully.');
      } catch (error) {
        if (!reserved) throw error;
        result.status = 'unknown';
        result.error = errorDetails(error, 'ACTIVATION_FAILED');
      } finally {
        deadline.close();
        if (reserved && activation) {
          // A rejected result can occur before its waiter is attached; absorb it
          // when an earlier identity or shape gate rejected the activation.
          Promise.resolve(activation.result).catch(() => {});
          const cleanup = clock(cleanupTimeoutMs, 'CLEANUP_TIMEOUT');
          try {
            need(typeof activation.dispose === 'function', 'CLEANUP_MISSING', 'The Host did not supply activation cleanup.');
            await until(Promise.resolve().then(() => activation.dispose()), cleanup.signal);
          } catch (error) {
            result.status = 'unknown';
            result.cleanupError = errorDetails(error, 'CLEANUP_FAILED');
          } finally {
            cleanup.close();
          }
        }
        if (reserved) {
          result.cleanupDeferred = cleanupDeferred;
          ledger.uncertain(reserved.fingerprint, result.error?.code ?? result.cleanupError?.code ?? 'BILLING_UNVERIFIED');
        }
      }
      return result;
    },
  });
}
