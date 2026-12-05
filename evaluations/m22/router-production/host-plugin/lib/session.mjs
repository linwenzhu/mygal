/** Supported live Session Query seam from R2, plus the rc.5 owner prompt gate. */
import { exactKeys, identifier, need, route, routeKey, sameRoute, string } from './contract.mjs';
import { approvedSession } from './router.mjs';

export const TOOL = 'mygal_model_delegate';

export function parseConfig(config) {
  exactKeys(config, ['enabled'], ['parent', 'children'], 'INVALID_CONFIG');
  need(typeof config.enabled === 'boolean', 'INVALID_CONFIG', 'Set enabled explicitly.');
  if (!config.enabled) return null;
  const parent = route(config.parent);
  need(Array.isArray(config.children) && config.children.length > 0, 'INVALID_CONFIG', 'Configure exact child routes.');
  const children = new Set();
  for (const candidate of config.children) {
    const child = route(candidate);
    need(!children.has(routeKey(child)) && !sameRoute(parent, child), 'INVALID_CONFIG', 'Duplicate or same-model route.');
    children.add(routeKey(child));
  }
  return { parent, children };
}

/** Only the owner RPC accepted by rc.5, with one user-supplied text block. */
export function manualIntent(message) {
  const { source, content } = message ?? {};
  if (message?.role !== 'user' || source?.kind !== 'user' || !source.rpcId ||
      Object.hasOwn(source, 'principal') || content?.length !== 1 || content[0]?.type !== 'text') return null;
  const text = content[0].text;
  if (typeof text !== 'string' || text.length > 8384) return null;
  const split = text.indexOf('\n');
  if (split < 0) return null;
  const header = /^@mygal-route ([^ \r\n]+) ([^ \r\n]+)$/.exec(text.slice(0, split).replace(/\r$/, ''));
  if (!header) return null;
  try {
    const [, provider, model] = header;
    return { id: identifier(message.id), rpcId: identifier(source.rpcId),
      target: route({ provider, model }), brief: string(text.slice(split + 1).trim(), 8192) };
  } catch {
    return null;
  }
}

export function sameIntent(a, b) {
  return a && b && a.id === b.id && a.rpcId === b.rpcId && sameRoute(a.target, b.target) && a.brief === b.brief;
}

export function live(ctx, agent) {
  const services = {
    agents: ctx.get('agents'), sessions: ctx.get('sessions'), query: ctx.get('sessionQuery'),
    spawn: ctx.get('subagents'), llm: ctx.get('llm'), wd: ctx.get('workingDirectory'),
  };
  need(typeof services.agents?.get === 'function' && typeof services.sessions?.get === 'function' &&
    typeof services.query?.observeSession === 'function' && typeof services.spawn?.startActivation === 'function' &&
    typeof services.spawn?.getProvider === 'function' && typeof services.spawn?.resolveMaxDepth === 'function' &&
    typeof services.llm?.listProviders === 'function' && typeof services.llm?.listModels === 'function' &&
    typeof services.wd?.get === 'function', 'HOST_MISSING', 'Required rc.5 services are unavailable.');
  const id = identifier(agent?.id, 'NO_SESSION');
  const session = agent.session;
  need(session && services.sessions.get(id) === session && services.agents.get(id) === agent &&
    session.header?.isSeeded === false && session.header?.parentSession === undefined &&
    session.header?.origin !== 'subagent' && session.inheritedEventCount === 0,
  'NO_SESSION', 'An exact live, unseeded top-level session is required.');
  return { ...services, id, session };
}

export async function authorize(ctx, agent, before, phase, signal, parent, target, ensureActive) {
  const lease = await before.query.observeSession(before.id, { signal, projectionMode: 'none' });
  need(typeof lease?.[Symbol.dispose] === 'function', 'NO_POLICY', 'Live Session observation is unavailable.');
  try {
    signal.throwIfAborted();
    ensureActive();
    const current = live(ctx, agent);
    need(current.session === before.session && lease.source === 'live' && lease.header === current.session.header &&
      lease.cursor === current.session.seq - 1 && lease.inheritedEventCount === 0,
    'STALE_POLICY', 'The live Session cursor changed.');
    const events = lease.events;
    need(Array.isArray(events) && events.length === current.session.seq, 'STALE_POLICY', 'Incomplete live Session observation.');
    let allowed;
    for (const event of events) {
      if (event?.type !== 'subagent/model-selection-policy') continue;
      need(allowed === undefined, 'INVALID_POLICY', 'Multiple policy events require a fresh Session.');
      allowed = event.data?.allowedModels ?? null;
    }
    const young = events.slice(phase.start + 1).filter((event) => event?.type === 'user/message' &&
      ['user', 'retry'].includes(event.data?.source?.kind));
    need(young.length === 1 && sameIntent(manualIntent(young[0].data), phase.intent),
      'NO_MANUAL_INTENT', 'No matching committed owner prompt in this turn.');
    approvedSession(agent, parent, target, current, {
      stateOf: (session) => session === current.session && lease.cursor === session.seq - 1 ? allowed : null,
    });
    const cwd = events.findLast((event) => event?.type === 'working-directory/change')?.data?.cwd
      ?? current.session.header.cwd;
    need(typeof cwd === 'string' && current.wd.get(current.session) === cwd,
      'UNSAFE_CWD', 'No committed current workspace for this Session.');
    return { ...current, cwd, cursor: lease.cursor };
  } finally {
    lease[Symbol.dispose]();
  }
}
