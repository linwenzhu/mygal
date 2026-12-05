/** M22-R2 rc.5 Host adapter. The packaged entry exposes inspection only. */
import { readdirSync } from 'node:fs';
import { join } from 'node:path';
import { GuardError, exactKeys, identifier, need, route, routeKey, safeCwd, sameRoute } from './contract.mjs';
import { approvedSession } from './router.mjs';

export const name = 'mygal-m22-strict-router';
export const TOOL = 'mygal_strict_delegate';
export const PROFILE = 'm22-router-test';
export const inject = ['profileContext', 'tools', 'llm'];

const POLICY_EVENT = 'subagent/model-selection-policy';

function checkedConfig(input) {
  exactKeys(input, ['workspaceRoot', 'parent', 'trialChild', 'children'], [], 'CONFIG_REQUIRED');
  const parent = route(input.parent);
  const selected = route(input.trialChild);
  need(Array.isArray(input.children) && input.children.length > 0, 'CONFIG_REQUIRED', 'Explicit child routes are required.');
  const keys = new Set();
  for (const candidate of input.children) {
    const current = route(candidate);
    const key = routeKey(current);
    need(!keys.has(key) && !sameRoute(parent, current), 'DUPLICATE_ROUTE', 'Duplicate or non-cross-model route.');
    keys.add(key);
  }
  need(keys.has(routeKey(selected)), 'UNKNOWN_ROUTE', 'The trial child must be in the configuration.');
  need(typeof input.workspaceRoot === 'string', 'UNSAFE_CWD', 'An isolated workspace is required.');
  return { parent, selected, keys, root: input.workspaceRoot };
}

function checkWorkspace(root) {
  const path = safeCwd(root, join(root, 'case-a'));
  need(readdirSync(path).length === 0, 'UNSAFE_CWD', 'The synthetic trial directory must be empty.');
}

function liveParent(ctx, agent) {
  const agents = ctx.get('agents');
  const sessions = ctx.get('sessions');
  const query = ctx.get('sessionQuery');
  const spawn = ctx.get('subagents');
  need(typeof agents?.get === 'function' && typeof sessions?.get === 'function' &&
    typeof query?.observeSession === 'function' && typeof spawn?.getProvider === 'function' &&
    typeof spawn?.startActivation === 'function', 'HOST_MISSING', 'Required Host services are unavailable.');
  const id = identifier(agent?.id, 'NO_SESSION');
  const session = agent.session;
  need(session && session === sessions.get(id) && agent === agents.get(id) &&
    session.header?.isSeeded === false && session.header?.parentSession === undefined &&
    session.header?.origin !== 'subagent' && session.inheritedEventCount === 0 &&
    Number.isSafeInteger(session.seq) && session.seq >= 0, 'NO_SESSION', 'Use the exact live unseeded top-level Session.');
  return { id, session, agents, sessions, query, spawn };
}

async function readPolicy(ctx, agent, signal, parent, child, isActive) {
  const start = liveParent(ctx, agent);
  const lease = await start.query.observeSession(start.id, { signal, projectionMode: 'none' });
  need(typeof lease?.[Symbol.dispose] === 'function', 'NO_POLICY', 'Host did not return a Session observation lease.');
  try {
    signal.throwIfAborted();
    need(isActive(), 'UNLOADED', 'The inspection plugin was unloaded.');
    const current = liveParent(ctx, agent);
    // Cordis may return a different service proxy on each get(). Identity
    // checks apply to the live Agent and Session, not those proxy wrappers.
    need(current.session === start.session &&
      lease.source === 'live' && lease.header === current.session.header && lease.inheritedEventCount === 0 &&
      lease.cursor === current.session.seq - 1, 'STALE_POLICY', 'Session changed while authorization was observed.');
    const events = lease.events;
    need(Array.isArray(events) && events.length === current.session.seq, 'STALE_POLICY', 'The live authorization observation is incomplete.');
    let allowed;
    for (const event of events) {
      if (event?.type !== POLICY_EVENT) continue;
      need(allowed === undefined, 'INVALID_POLICY', 'Multiple Session policy events require a fresh Session.');
      // Trust the durable Host event on this exact live Session, never request arguments.
      allowed = event.data?.allowedModels ?? null;
    }
    const parentId = approvedSession(agent, parent, child, current, {
      stateOf: (session) => session === current.session && lease.cursor === session.seq - 1 ? allowed : null,
    });
    need(typeof current.spawn.getProvider('spawn')?.prepareContinuable === 'function',
      'NO_SPAWN', 'The local spawn backend is unavailable.');
    return parentId;
  } finally {
    lease[Symbol.dispose]();
  }
}

const textSchema = { type: 'string' };
const boolSchema = { type: 'boolean' };
const routeSchema = {
  type: 'object', additionalProperties: false, properties: { provider: textSchema, model: textSchema },
  required: ['provider', 'model'],
};
const optionalRoute = { oneOf: [routeSchema, { type: 'null' }] };
const resultFields = {
  status: textSchema, code: textSchema, diagnostic: textSchema, requested: optionalRoute, selected: optionalRoute,
  fallback: boolSchema, parentId: { oneOf: [textSchema, { type: 'null' }] }, childId: { type: 'null' },
  stopReason: textSchema, hostChildRoute: textSchema, providerReturnedIdentity: textSchema,
  providerRequestId: textSchema, providerUsage: textSchema, providerBilling: textSchema,
};
const resultSchema = {
  type: 'object', additionalProperties: false, required: Object.keys(resultFields), properties: resultFields,
};

function blocked(code, diagnostic, requested, selected, parentId) {
  return {
    status: 'blocked', code, diagnostic, requested, selected, parentId, childId: null, fallback: false,
    stopReason: 'not_started', hostChildRoute: 'unknown', providerReturnedIdentity: 'unknown',
    providerRequestId: 'unknown', providerUsage: 'unknown', providerBilling: 'unknown',
  };
}

export function apply(ctx, config) {
  need(ctx.get('profileContext')?.name === PROFILE, 'WRONG_PROFILE', 'Install only in the isolated M22 Router profile.');
  const tools = ctx.get('tools');
  need(typeof tools?.get === 'function' && typeof tools?.register === 'function' &&
    typeof ctx.get('llm')?.stream === 'function', 'HOST_MISSING', 'Required tool registry or LLM service is unavailable.');
  let active = true;
  const definition = {
    name: TOOL,
    description: 'Inspect an explicitly configured and authorized MyGal synthetic route. Paid delegation is disabled.',
    parameters: routeSchema,
    output: { schema: resultSchema, render: (_args, result) => [{ type: 'text', text: JSON.stringify(result) }] },
    timeoutMs: 3000,
    isConcurrencySafe: () => false,
    async execute(args, exec) {
      let requested = null;
      let selected = null;
      let parentId = null;
      try {
        need(active, 'UNLOADED', 'The inspection plugin was unloaded.');
        requested = route(args);
        const scope = checkedConfig(config);
        need(scope.keys.has(routeKey(requested)), 'UNKNOWN_ROUTE', 'Exact route is outside the configured set.');
        need(sameRoute(requested, scope.selected), 'OUTSIDE_TRIAL', 'Only the configured first-trial child is in scope.');
        selected = scope.selected;
        need(!tools.get('delegate', exec?.agent), 'ORIGINAL_PLUGIN_PRESENT', 'Remove the original delegate from this test profile.');
        const signal = exec?.signal;
        need(signal instanceof AbortSignal, 'NO_SIGNAL', 'A live tool cancellation signal is required.');
        signal.throwIfAborted();
        checkWorkspace(scope.root);
        parentId = await readPolicy(ctx, exec.agent, signal, scope.parent, selected, () => active);
        checkWorkspace(scope.root);
        signal.throwIfAborted();
        // Do not query llm.listModels: adapter discovery can make a provider request.
        // Host has no authorized paid dispatch branch, even if a price is injected.
        return blocked('PAID_HOST_BLOCKED', 'No verified full-chain spending limit or authoritative billing evidence.',
          requested, selected, parentId);
      } catch (error) {
        const known = error instanceof GuardError;
        const cancelled = exec?.signal?.aborted === true;
        return blocked(known ? error.code : cancelled ? 'CANCELLED' : 'HOST_CHECK_FAILED',
          known ? error.message : 'Inspect isolated Host lifecycle and authorization.', requested, selected, parentId);
      }
    },
  };
  // Both registrations are owned by this plugin fiber, including HMR unload.
  ctx.effect(() => {
    const dispose = tools.register(definition);
    return () => {
      active = false;
      return dispose();
    };
  }, name);
  ctx.on('llm/stream', function rejectUnverifiedStream() {
    throw new GuardError('PAID_HOST_BLOCKED', 'R2 inspection blocks model streams in the isolated profile.');
  }, { prepend: true });
  ctx.logger.info('[mygal-m22-strict-router] tool registered: mygal_strict_delegate; llm/stream denied; paid blocked');
}
