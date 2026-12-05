import { randomUUID } from 'node:crypto';
import { dirname } from 'node:path';
import { GuardError, need, route, routeKey, safeCwd, sameRoute } from './contract.mjs';
import { runActivation, waitFor } from './activation.mjs';
import { authorize, live, manualIntent, parseConfig, TOOL } from './session.mjs';

export const name = 'mygal-desktop-model-router';
export { TOOL };
export const inject = ['tools', 'profileContext'];
const text = { type: 'string' };
const nullableText = { oneOf: [text, { type: 'null' }] };
const pair = { type: 'object', additionalProperties: false,
  required: ['provider', 'model'], properties: { provider: text, model: text } };
const nullablePair = { oneOf: [pair, { type: 'null' }] };
const resultFields = {
  status: text, code: nullableText, requested: nullablePair, hostChildRoute: nullablePair,
  childId: nullableText, reservedChildId: nullableText, fallback: { type: 'boolean' }, stopReason: text,
  providerReturnedIdentity: text, providerRequestId: text, providerUsage: text,
  output: nullableText, diagnostic: nullableText, cleanup: text, cleanupError: nullableText,
};

function installChildScope(agent, child) {
  need(child.signal.aborted === false && agent.session?.header?.origin === 'subagent' &&
    agent.session.header.parentSession === child.parentId && agent.session.header.isSeeded === false &&
    agent.ctx?.get?.('workingDirectory')?.get(agent.session) === child.cwd && sameRoute(agent.model?.current?.(), child.target),
  'INVALID_CHILD', 'Spawned child does not match the reserved Session, cwd or route.');
  const scope = agent.ctx;
  const tools = scope?.get?.('tools');
  need(typeof tools?.restrict === 'function' && typeof tools?.guard === 'function' &&
    typeof tools?.definitions === 'function' && typeof scope.on === 'function',
  'CHILD_GUARD_MISSING', 'The child scope cannot restrict tools.');
  // rc.5 admits allow:[] and treats it as an empty inherited tool set.
  // The pre-step check also refuses any tool added in the child's own scope.
  tools.restrict({ allow: [] });
  tools.guard(() => ({ reason: 'MyGal delegated text tasks have no tools.' }));
  scope.on('agent/pre-step', ({ agent: caller, messages }, next) => {
    const prompt = messages?.[0];
    const onlyTask = messages?.length === 1 && prompt?.role === 'user' && prompt.source?.kind === 'user' &&
      prompt.source.rpcId === undefined && prompt.content?.length === 1 && prompt.content[0]?.type === 'text' &&
      prompt.content[0].text === child.brief;
    if (!onlyTask || child.signal.aborted || caller !== agent || child.requests !== 0 ||
        tools.definitions(agent).length !== 0 || !sameRoute(agent.model.current(), child.target)) {
      return Promise.resolve({ kind: 'reject' });
    }
    return next();
  }, { prepend: true });
  scope.on('agent/request', ({ agent: caller }, next) => {
    need(!child.signal.aborted && caller === agent && child.requests === 0 &&
      sameRoute(agent.model.current(), child.target), 'CHILD_LIMIT', 'The child is limited to one exact model request.');
    child.requests++;
    return next();
  }, { prepend: true });
  // rc.5 retries only if agent/request-error returns {kind:'retry'}.
  scope.on('agent/request-error', () => undefined, { prepend: true });
  child.route = { ...child.target };
  child.initialized = true;
}

async function checkCatalog(services, target, signal) {
  const providers = services.llm.listProviders();
  need(Array.isArray(providers) && providers.filter((x) => x?.id === target.provider).length === 1,
    'NO_PROVIDER', 'The exact child Provider is unavailable.');
  const models = await waitFor(services.llm.listModels(target.provider), signal);
  need(Array.isArray(models) && models.every((x) => x?.provider === target.provider && typeof x.id === 'string') &&
    new Set(models.map((x) => x.id)).size === models.length, 'BAD_CATALOG', 'The Provider model directory is ambiguous.');
  need(models.some((x) => x.id === target.model), 'NO_MODEL', 'The directory does not contain the exact model ID.');
}

function newResult() {
  return { status: 'blocked', code: null, requested: null, hostChildRoute: null, childId: null, reservedChildId: null,
    fallback: false, stopReason: 'not_started', providerReturnedIdentity: 'unknown', providerRequestId: 'unknown',
    providerUsage: 'unknown', output: null, diagnostic: null, cleanup: 'not_needed', cleanupError: null };
}

export function apply(ctx, configuration) {
  const config = parseConfig(configuration);
  if (!config) return;
  const tools = ctx.get('tools');
  need(typeof ctx.get('profileContext')?.name === 'string' && typeof tools?.get === 'function' &&
    typeof tools?.register === 'function', 'HOST_MISSING', 'The official Host tool registry is unavailable.');
  const lifecycle = new AbortController();
  const phases = new WeakMap();
  let activeChild = null;
  let busy = false;

  ctx.on('session/event', (session, event) => {
    if (session.header?.parentSession !== undefined || session.header?.origin === 'subagent') return;
    if (event.type === 'turn/start') {
      phases.set(session, { turn: event.data.turn, start: event.seq, claims: 0, open: false, first: false,
        consumed: false, intent: null });
    } else if (event.type === 'turn/end') {
      phases.delete(session);
    } else {
      const phase = phases.get(session);
      if (!phase || event.data?.turn !== phase.turn) return;
      if (event.type === 'step/start') {
        phase.open = !phase.first;
        phase.first = true;
      } else if (event.type === 'step/end') phase.open = false;
    }
  });
  ctx.on('agent/inbox/claimed', ({ agent, message, turn }) => {
    const phase = phases.get(agent?.session);
    if (!phase || phase.turn !== turn || phase.first) return;
    phase.claims++;
    phase.intent = phase.claims === 1 ? manualIntent(message) : null;
  });
  ctx.on('agent/created', ({ agent }) => {
    const child = activeChild;
    if (child?.id === agent.id) installChildScope(agent, child);
  });
  // A matching child must have completed scoped setup before any pre-step.
  ctx.on('agent/pre-step', (payload, next) => {
    if (activeChild?.id === payload.agent?.id && activeChild.initialized !== true) {
      return Promise.resolve({ kind: 'reject' });
    }
    return next();
  });

  const visible = (agent) => {
    const phase = phases.get(agent?.session);
    return !lifecycle.signal.aborted && !busy && Boolean(phase?.intent && !phase.first && !phase.consumed &&
      config.children.has(routeKey(phase.intent.target)) && !tools.get('delegate', agent) &&
      sameRoute(agent.model?.current?.(), config.parent));
  };

  const definition = {
    name: TOOL,
    description: 'Run the one explicit @mygal-route task on its exact model. Pass the exact provider and model in the owner message.',
    parameters: pair,
    output: { schema: { type: 'object', additionalProperties: false, required: Object.keys(resultFields), properties: resultFields },
      render: (_args, value) => [{ type: 'text', text: JSON.stringify(value) }] },
    timeoutMs: 64000,
    isConcurrencySafe: () => false,
    async execute(args, exec) {
      const result = newResult();
      let ownsSlot = false;
      let child;
      const { agent } = exec ?? {};
      const session = agent?.session;
      const phase = phases.get(session);
      const releaseSlot = () => {
        activeChild = null;
        busy = false;
      };
      try {
        need(!lifecycle.signal.aborted, 'UNLOADED', 'The Model Router was unloaded.');
        result.requested = route(args);
        need(config.children.has(routeKey(result.requested)), 'UNKNOWN_ROUTE', 'Route is outside the configured exact set.');
        need(!exec.parent && phase?.open && phase.intent && !phase.consumed && sameRoute(phase.intent.target, result.requested),
          'NO_MANUAL_INTENT', 'The owner did not explicitly choose this exact route for this step.');
        need(!tools.get('delegate', agent), 'ORIGINAL_PLUGIN_PRESENT', 'Disable the original delegate in this profile.');
        need(exec.signal instanceof AbortSignal, 'NO_SIGNAL', 'No caller cancellation signal.');
        exec.signal.throwIfAborted();
        need(!busy, 'ROUTER_BUSY', 'A previous child still owns the delegation slot.');
        phase.consumed = true;
        ownsSlot = busy = true;
        const signal = AbortSignal.any([exec.signal, lifecycle.signal, AbortSignal.timeout(60000)]);
        const ensureActive = () => {
          signal.throwIfAborted();
          need(phases.get(session) === phase && phase.open, 'NO_MANUAL_INTENT', 'The authorized step ended.');
        };
        const before = live(ctx, agent);
        const first = await authorize(ctx, agent, before, phase, signal, config.parent, result.requested, ensureActive);
        const backend = first.spawn.getProvider('spawn');
        need(backend?.inheritsParentContext === false && typeof backend.prepareContinuable === 'function' &&
          backend.capabilities?.depthLimit === true && first.spawn.resolveMaxDepth() >= 1,
        'NO_SPAWN', 'A fresh local spawn backend and permitted depth are required.');
        safeCwd(dirname(first.cwd), first.cwd);
        await checkCatalog(first, result.requested, signal);
        const services = await authorize(ctx, agent, before, phase, signal, config.parent, result.requested, ensureActive);
        need(first.cwd === services.cwd && services.spawn.getProvider('spawn') === backend &&
          services.spawn.resolveMaxDepth() >= 1, 'HOST_CHANGED', 'Workspace or backend changed during the check.');
        const cwd = safeCwd(dirname(services.cwd), services.cwd);
        ensureActive();
        child = { id: randomUUID(), parentId: services.id, target: result.requested, cwd,
          initialized: false, requests: 0, signal, brief: phase.intent.brief };
        result.reservedChildId = child.id;
        activeChild = child;
        await runActivation({ services, parent: agent, intent: phase.intent, cwd, child, signal, result,
          validateStart: () => {
            ensureActive();
            const latest = live(ctx, agent);
            need(latest.session === services.session && latest.session.seq - 1 === services.cursor &&
              sameRoute(agent.model.current(), config.parent) && latest.wd.get(session) === cwd &&
              latest.spawn.getProvider('spawn') === backend && latest.spawn.resolveMaxDepth() >= 1 &&
              !tools.get('delegate', agent), 'HOST_CHANGED', 'The authorized route or workspace changed before spawn.');
          },
          onCleanupSettled: (safe) => { if (safe && activeChild === child) releaseSlot(); },
        });
      } catch (error) {
        if (child) result.status = 'unknown';
        result.code = error instanceof GuardError ? error.code :
          error?.name === 'TimeoutError' ? 'TIMEOUT' : exec?.signal?.aborted ? 'CANCELLED' : 'HOST_FAILURE';
      } finally {
        if (ownsSlot && !['deferred', 'unconfirmed'].includes(result.cleanup)) releaseSlot();
      }
      return result;
    },
  };
  ctx.effect(() => {
    const dispose = tools.register(definition, { when: ({ agent }) => visible(agent) });
    return () => {
      lifecycle.abort(new GuardError('UNLOADED', 'The Model Router was unloaded.'));
      return dispose();
    };
  }, name);
}
