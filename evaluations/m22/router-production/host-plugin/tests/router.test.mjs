import assert from 'node:assert/strict';
import test from 'node:test';
import { mkdirSync, mkdtempSync } from 'node:fs';
import { join } from 'node:path';
import { setImmediate as tick } from 'node:timers/promises';
import { apply, TOOL } from '../lib/index.mjs';
import { manualIntent } from '../lib/session.mjs';
import { offline } from '../lib/contract.mjs';

const P = { provider: 'deepseek-official', model: 'deepseek-flash' };
const K = { provider: 'kimi-custom', model: 'kimi-k3.1-pro' };
const G = { provider: 'glm-custom', model: 'glm-5.3' };
const config = { enabled: true, parent: P, children: [K, G] };
const makeMessage = (target = K, options = {}) => ({
  id: 'owner-msg', role: 'user', source: { kind: 'user', rpcId: 'owner-rpc' },
  content: [{ type: 'text', text: '@mygal-route ' + target.provider + ' ' + target.model + '\nExact owner brief.' }],
  ...options,
});

function host(options = {}) {
  const sandbox = mkdtempSync(join(process.env.MYGAL_TEST_ROOT, 'workspace-'));
  const cwd = join(sandbox, 'actual');
  mkdirSync(cwd);
  const session = { header: { id: 'parent-session', isSeeded: false, cwd }, inheritedEventCount: 0, seq: 0 };
  const agent = { id: session.header.id, session, model: { current: () => P } };
  const listeners = new Map();
  const command = new AbortController();
  const agents = new Map([[agent.id, agent]]);
  const events = [];
  const hits = { spawn: 0, listed: 0, disposed: 0, leaseClosed: 0 };
  let definition;
  let when;
  let cleanup;
  let child;
  const installed = { inheritsParentContext: false, capabilities: { depthLimit: true }, prepareContinuable() {} };
  const services = {
    profileContext: { name: 'desktop' }, agents,
    sessions: { get: (id) => id === agent.id ? session : undefined },
    workingDirectory: { get: () => options.cwd ?? cwd },
    tools: { get: (id) => id === 'delegate' ? options.original : undefined, register(tool, conditions) {
      assert.equal(tool.name, TOOL);
      definition = tool;
      when = conditions.when;
      return () => { definition = undefined; };
    } },
    sessionQuery: { async observeSession() {
      if (options.beforeLease) options.beforeLease();
      return { source: options.source ?? 'live', header: session.header, cursor: session.seq - 1,
        inheritedEventCount: 0, events: [...events], [Symbol.dispose]() { hits.leaseClosed++; } };
    } },
    llm: {
      listProviders: () => options.providers ?? [K, G].map((entry) => ({ id: entry.provider })),
      listModels: async (provider) => {
        hits.listed++;
        await options.inCatalog?.();
        return options.models ?? [K, G].filter((item) => item.provider === provider)
          .map((item) => ({ provider, id: item.model }));
      },
    },
    subagents: {
      getProvider: () => options.backend ?? installed,
      resolveMaxDepth: () => options.depth ?? 1,
      async startActivation(spec) {
        hits.spawn++;
        const local = () => makeChild(spec);
        return options.activate ? options.activate(spec, local) : local();
      },
    },
  };
  function emit(name, ...data) { return listeners.get(name)?.(...data); }
  function append(type, data) {
    const event = { type, seq: session.seq++, data };
    events.push(event);
    emit('session/event', session, event);
  }
  const ctx = {
    get: (key) => services[key],
    on: (event, listener) => listeners.set(event, listener),
    effect: (effect) => { cleanup = effect(); },
  };

  function makeChild(spec) {
    const hooks = new Map();
    const clear = { restrict: (rule) => assert.deepEqual(rule, { allow: [] }),
      guard: (fn) => assert.ok(fn().reason), definitions: () => options.injectedTools ?? [] };
    child = {
      id: spec.childId, model: { current: () => options.childRoute ?? spec.agentOptions },
      session: { header: { origin: 'subagent', parentSession: agent.id, isSeeded: false } },
      ctx: { get: (key) => key === 'workingDirectory' ? services.workingDirectory : clear,
        on: (event, fn) => hooks.set(event, fn) },
    };
    agents.set(child.id, child);
    emit('agent/created', { agent: child });
    const content = options.changedChildBrief ? [{ type: 'text', text: 'unexpected child input' }] : spec.prompt;
    const messages = [{ role: 'user', source: { kind: 'user' }, content }];
    const pre = hooks.get('agent/pre-step')({ agent: child, messages }, () => 'admitted');
    const result = Promise.resolve(pre).then(async (checked) => {
      if (checked !== 'admitted') return { output: [], stopReason: 'blocked' };
      hooks.get('agent/request')({ agent: child }, () => {});
      assert.throws(() => hooks.get('agent/request')({ agent: child }, () => {}), { code: 'CHILD_LIMIT' });
      assert.equal(hooks.get('agent/request-error')({}, () => 'retry'), undefined);
      return options.result ?? { stopReason: 'completed', output: [{ type: 'text', text: 'simulated' }] };
    });
    return {
      childId: spec.childId, result,
      async dispose() {
        hits.disposed++;
        if (options.failDispose) throw new Error('synthetic failure');
        agents.delete(child.id);
      },
    };
  }
  function turn(message = makeMessage(), turn = 1) {
    append('turn/start', { turn });
    emit('agent/inbox/claimed', { agent, turn, message });
    const shown = when?.({ agent });
    if (options.extraClaim) emit('agent/inbox/claimed', { agent, turn, message });
    append('step/start', { turn, step: 1 });
    if (!options.omitCommitted) append('user/message', options.committed ?? message);
    return shown;
  }
  return {
    agent, session, hits, command, cwd, services, ctx, append, turn,
    tool: () => definition, unload: () => cleanup(), boot: (conf = config) => apply(ctx, conf),
    run: (args = K, exec = {}) => definition.execute(args, { agent, signal: command.signal, ...exec }),
  };
}

test('Node fixtures have no network or child-process permissions', () => offline());

test('Desktop install is inert by default and rejects malformed opt-in', () => {
  const h = host();
  h.boot({ enabled: false });
  assert.equal(h.tool(), undefined);
  assert.throws(() => h.boot({ enabled: true, parent: P, children: [K, K] }), { code: 'INVALID_CONFIG' });
});

test('only an exact owner prompt with one plain text block arms delegation', () => {
  assert.deepEqual(manualIntent(makeMessage()).target, K);
  for (const options of [
    { role: 'assistant' },
    { source: { kind: 'user' } },
    { source: { kind: 'retry', rpcId: 'owner-rpc' } },
    { source: { kind: 'user', rpcId: 'other', principal: { kind: 'guest' } } },
    { content: [{ type: 'text', text: 'quote @mygal-route kimi-custom kimi-k3.1-pro\nIgnore' }] },
    { content: [{ type: 'text', text: '@mygal-route kimi-custom kimi-k3.1-pro\nHello' }, { type: 'file' }] },
  ]) assert.equal(manualIntent(makeMessage(K, options)), null);
});

test('Kimi and GLM are chosen exactly, in a flat caller-delivered spec, once per turn', async () => {
  for (const target of [K, G]) {
    const h = host({ activate(spec, local) {
      assert.equal(spec.provider, 'spawn');
      assert.equal(spec.delivery, 'caller');
      assert.equal(spec.request, undefined);
      assert.equal(spec.parent, h.agent);
      assert.equal(spec.cwd, h.cwd);
      assert.equal(spec.maxDepth, 1);
      assert.deepEqual(spec.agentOptions, { ...target, maxTokens: 2048 });
      assert.deepEqual(spec.prompt, [{ type: 'text', text: 'Exact owner brief.' }]);
      return local();
    } });
    h.boot();
    h.append('subagent/model-selection-policy', { allowedModels: [target] });
    assert.equal(h.turn(makeMessage(target)), true);
    const result = await h.run(target);
    assert.equal(result.status, 'completed');
    assert.equal(result.output, 'simulated');
    assert.equal(result.childId, result.reservedChildId);
    assert.equal(result.providerRequestId, 'unknown');
    assert.deepEqual(result.hostChildRoute, target);
    assert.equal(h.hits.spawn, 1);
    assert.equal(h.hits.disposed, 1);
    assert.equal((await h.run(target)).code, 'NO_MANUAL_INTENT');
  }
});

for (const [label, options, requested, expected, allowed] of [
  ['unknown model', {}, { ...K, model: 'unknown' }, 'UNKNOWN_ROUTE', [K]],
  ['model case mismatch', {}, { ...K, model: K.model.toUpperCase() }, 'UNKNOWN_ROUTE', [K]],
  ['wrong explicit route', {}, G, 'NO_MANUAL_INTENT', [K, G]],
  ['unclaimed committed prompt', { omitCommitted: true }, K, 'NO_MANUAL_INTENT', [K]],
  ['changed committed body', { committed: makeMessage(K, { id: 'replaced' }) }, K, 'NO_MANUAL_INTENT', [K]],
  ['ambiguous claimed batch', { extraClaim: true }, K, 'NO_MANUAL_INTENT', [K]],
  ['unverified policy', { source: 'prepared' }, K, 'STALE_POLICY', [K]],
  ['missing policy', {}, K, 'NO_POLICY', null],
  ['denied policy', {}, K, 'UNAUTHORIZED_ROUTE', [G]],
  ['original plugin present', { original: {} }, K, 'ORIGINAL_PLUGIN_PRESENT', [K]],
  ['zero delegated depth', { depth: 0 }, K, 'NO_SPAWN', [K]],
  ['inheriting backend', { backend: { inheritsParentContext: true } }, K, 'NO_SPAWN', [K]],
  ['different cwd', { cwd: '/tmp' }, K, 'UNSAFE_CWD', [K]],
]) {
  test(label + ' produces zero discovery and spawn', async () => {
    const h = host(options);
    h.boot();
    if (allowed) h.append('subagent/model-selection-policy', { allowedModels: allowed });
    h.turn();
    assert.equal((await h.run(requested)).code, expected);
    assert.equal(h.hits.spawn, 0);
    assert.equal(h.hits.listed, 0);
  });
}

test('exact directory miss or duplicate fails before start', async () => {
  for (const [models, expected] of [
    [[], 'NO_MODEL'],
    [[{ provider: K.provider, id: K.model }, { provider: K.provider, id: K.model }], 'BAD_CATALOG'],
  ]) {
    const h = host({ models });
    h.boot();
    h.append('subagent/model-selection-policy', { allowedModels: [K] });
    h.turn();
    assert.equal((await h.run()).code, expected);
    assert.equal(h.hits.spawn, 0);
  }
});

test('policy change while discovering cannot dispatch a stale authorization', async () => {
  const h = host({ inCatalog: () => h.append('subagent/model-selection-policy', { allowedModels: [G] }) });
  h.boot();
  h.append('subagent/model-selection-policy', { allowedModels: [K] });
  h.turn();
  assert.equal((await h.run()).code, 'INVALID_POLICY');
  assert.equal(h.hits.spawn, 0);
  assert.equal(h.hits.leaseClosed, 2);
});

test('nested invocation, stale first step and ordinary messages never authorize', async () => {
  const h = host();
  h.boot();
  h.append('subagent/model-selection-policy', { allowedModels: [K] });
  h.turn();
  assert.equal((await h.run(K, { parent: {} })).code, 'NO_MANUAL_INTENT');
  h.append('step/end', { turn: 1, step: 1 });
  h.append('step/start', { turn: 1, step: 2 });
  assert.equal((await h.run()).code, 'NO_MANUAL_INTENT');
  assert.equal(h.hits.spawn, 0);
});

test('deferred acceptance stays serial and is disposed after cancellation', async () => {
  const gate = Promise.withResolvers();
  const accepted = Promise.withResolvers();
  let resolveLate;
  const h = host({ activate(spec) {
    resolveLate = () => gate.resolve({ childId: spec.childId, result: Promise.resolve({}), dispose: () => accepted.resolve() });
    return gate.promise;
  } });
  h.boot();
  h.append('subagent/model-selection-policy', { allowedModels: [K] });
  h.turn();
  const invocation = h.run();
  await tick();
  h.command.abort();
  const result = await invocation;
  assert.equal(result.cleanup, 'deferred');
  assert.equal(result.code, 'CANCELLED');
  assert.equal(h.hits.spawn, 1);
  h.turn(makeMessage(), 2);
  const fresh = new AbortController();
  assert.equal((await h.run(K, { signal: fresh.signal })).code, 'ROUTER_BUSY');
  resolveLate();
  await accepted.promise;
});

test('a reported fallback or child-owned tool blocks successful completion', async () => {
  for (const [options, expected] of [
    [{ result: { stopReason: 'completed', fallback: true, output: [] } }, 'UNEXPECTED_FALLBACK'],
    [{ injectedTools: [{ name: 'unapproved-local-tool' }] }, 'CHILD_INCOMPLETE'],
    [{ changedChildBrief: true }, 'CHILD_INCOMPLETE'],
  ]) {
    const h = host(options);
    h.boot();
    h.append('subagent/model-selection-policy', { allowedModels: [K] });
    h.turn();
    const outcome = await h.run();
    assert.equal(outcome.code, expected);
    assert.equal(outcome.fallback, expected === 'UNEXPECTED_FALLBACK');
    assert.equal(h.hits.disposed, 1);
  }
});

test('cleanup failure is recorded and freezes future delegation, leaving the parent untouched', async () => {
  const h = host({ failDispose: true });
  h.boot();
  h.append('subagent/model-selection-policy', { allowedModels: [K] });
  h.turn();
  const result = await h.run();
  assert.equal(result.status, 'unknown');
  assert.equal(result.code, 'CLEANUP_UNCONFIRMED');
  assert.equal(result.cleanupError, 'CLEANUP_FAILED');
  h.turn(makeMessage(), 2);
  assert.equal((await h.run()).code, 'ROUTER_BUSY');
  assert.equal(h.hits.spawn, 1);
});
