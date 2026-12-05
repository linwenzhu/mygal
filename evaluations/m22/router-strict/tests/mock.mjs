import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { Ledger } from '../ledger.mjs';
import { createOfflineRouter } from '../router.mjs';

export const PARENT = Object.freeze({ provider: 'synthetic-root-provider', model: 'synthetic-root-model' });
export const CHILD = Object.freeze({ provider: 'synthetic-private-k-provider', model: 'synthetic-k-model' });
export const OTHER = Object.freeze({ provider: 'synthetic-private-g-provider', model: 'synthetic-g-model' });
const date = '2026-12-05';

function priced(pair, input) {
  return {
    route: pair,
    pricing: { verified: true, source: 'https://rates.example.invalid/tariff', asOf: date, currency: 'USD', fx: null,
      perMillion: { input: '1', cacheRead: '0.001', cacheWrite: '0', output: '1', reasoning: '0' } },
    caps: { requests: 1, enforcement: 'verified-mock-boundary', evidence: 'synthetic-capped-transport',
      tokens: { input, cacheRead: 0, cacheWrite: 0, output: 100_000, reasoning: 0 } },
  };
}

export function config(workspaceRoot) {
  return {
    mode: 'offline-mock', scope: 'M22-R', approvalRef: 'synthetic-approval-evidence', workspaceRoot,
    parent: priced(PARENT, 900_000), children: [priced(CHILD, 3_900_000), priced(OTHER, 900_000)],
  };
}

export function host(options = {}) {
  const reqs = [];
  const live = new Map();
  const backend = { prepareContinuable() {} };
  const parentSession = { inheritedEventCount: 0 };
  const parent = {
    id: options.parentId ?? 'synthetic-parent-1', session: parentSession,
    model: { current: () => options.parentRoute ?? PARENT },
  };
  live.set(parent.id, parent);
  const metadata = [PARENT, CHILD, OTHER];
  const ready = { output: [{ type: 'text', text: 'Synthetic complete' }], stopReason: 'completed' };
  let disposed = 0;
  const services = {
    agents: { get: (id) => live.get(id) },
    sessions: { get: (id) => id === parent.id && !options.noSession ? parentSession : undefined },
    llm: {
      listProviders: () => options.providers ?? metadata.map(({ provider }) => ({ id: provider })),
      listModels: (provider) => options.models ? options.models(provider)
        : metadata.filter((p) => p.provider === provider).map((p) => ({ provider, id: p.model })),
    },
    subagents: {
      getProvider: (provider) => provider === 'spawn' && !options.noSpawn ? backend : undefined,
      startActivation(spec) {
        reqs.push(spec);
        if (options.activation) return options.activation(spec, make);
        return make(spec);
      },
    },
  };
  function make(spec) {
    const childId = options.childId ?? 'synthetic-child-for-' + parent.id;
    if (!options.hideChild) live.set(childId, { model: { current: () => options.childRoute ?? CHILD } });
    return {
      childId,
      result: options.result ? options.result(spec) : Promise.resolve(ready),
      dispose: () => {
        disposed++;
        return options.dispose?.();
      },
    };
  }
  const policyHandle = {
    stateOf: (session) => session === parentSession ? (Object.hasOwn(options, 'policy') ? options.policy : [CHILD, OTHER]) : undefined,
  };
  const controller = new AbortController();
  return {
    ctx: { get: (name) => options.missing === name ? undefined : services[name] },
    policyHandle, exec: { agent: parent, signal: controller.signal }, reqs,
    get disposed() { return disposed; }, abort: () => controller.abort(), parent, services,
  };
}

export function env(test, options = {}) {
  const safe = mkdtempSync(join(process.env.MODEL_ROUTER_TEST_ROOT, 'r1-'));
  const dir = join(safe, 'trials');
  const cwd = join(dir, 'case-a');
  mkdirSync(dir, { mode: 0o700 });
  mkdirSync(cwd, { mode: 0o700 });
  const path = join(safe, 'router.sqlite');
  const ledger = new Ledger(path);
  test.after(() => { ledger.close(); rmSync(safe, { recursive: true, force: true }); });
  const contract = config(dir);
  options.configure?.(contract);
  const h = host(options);
  const make = (other = h, database = ledger) => createOfflineRouter({
    ...other, contract, ledger: database, timeoutMs: options.timeoutMs ?? 1000,
    cleanupTimeoutMs: options.cleanupTimeoutMs ?? 1000,
  });
  const fixture = { trialId: 'T-synthetic-1', ...CHILD, cwd, brief: 'Only one synthetic trial.' };
  return { h, contract, ledger, path, fixture, make, safe,
    run: (input = fixture, other = h) => make(other).delegate(input, other.exec) };
}

export function receipt(turn, options = {}) {
  const { parentId, childId, fingerprint } = turn;
  const child = options.childRoute ?? CHILD;
  const tokens = { input: 60, cacheRead: 0, cacheWrite: 0, output: 11, reasoning: 0 };
  const requests = options.empty ? [] : [
    { role: 'parent', id: 'bill-parent-' + parentId, sessionId: parentId,
      requested: PARENT, returned: PARENT, currency: 'USD', amount: '0.001', tokens: { ...tokens } },
    { role: 'child', id: 'bill-child-' + parentId, sessionId: childId,
      requested: child, returned: child, currency: 'USD', amount: '0.002', tokens: { ...tokens } },
  ];
  return { fingerprint, parentId, childId, source: 'mock-billing', evidence: 'synthetic-complete-ledger',
    final: true, checkedRoles: ['parent', 'child'], requests,
    outcome: options.empty ? 'not_accepted' : 'closed', transientNotAccepted: Boolean(options.empty) };
}
