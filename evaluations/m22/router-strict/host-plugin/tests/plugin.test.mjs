import assert from 'node:assert/strict';
import test from 'node:test';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { apply, name, TOOL } from '../lib/index.mjs';
import { createOfflineRouter } from '../lib/router.mjs';
import { LIMIT_USD, offline } from '../lib/contract.mjs';
import { Ledger } from '../../ledger.mjs';
import { env, PARENT, CHILD, OTHER, receipt } from '../../tests/mock.mjs';

const code = (expected) => (error) => error?.code === expected;
const POLICY = 'subagent/model-selection-policy';

function mock(f, options = {}) {
  const disposal = [];
  const defs = new Map();
  const middleware = [];
  const counts = { stream: 0, spawn: 0, lookedUp: 0, released: 0 };
  const events = options.events ?? [{ type: POLICY, data: { allowedModels: [CHILD] } }];
  const { parent: agent } = f.h;
  Object.assign(agent.session, {
    header: { id: agent.id, isSeeded: false },
    seq: events.length,
  });
  const llm = {
    stream(request) {
      const next = () => ++counts.stream;
      return middleware[0] ? middleware[0](request, next) : next();
    },
    listModels() { throw new Error('Forbidden provider discovery'); },
  };
  const services = {
    ...f.h.services, llm,
    profileContext: { name: options.profile ?? 'm22-router-test' },
    tools: {
      get: (key) => defs.get(key),
      register(tool) {
        assert.ok(!defs.has(tool.name), 'Duplicate Tool');
        defs.set(tool.name, tool);
        return () => defs.delete(tool.name);
      },
    },
    subagents: {
      getProvider: () => options.noSpawn ? null : { prepareContinuable() {} },
      startActivation() { counts.spawn++; throw new Error('Forbidden activation'); },
    },
    sessionQuery: {
      async observeSession(id, args) {
        counts.lookedUp++;
        assert.equal(id, agent.id);
        assert.equal(args.signal, f.h.exec.signal);
        assert.equal(args.projectionMode, 'none');
        await options.pause?.();
        return {
          source: options.source ?? 'live', header: agent.session.header, inheritedEventCount: 0,
          cursor: agent.session.seq - 1 + (options.offset ?? 0), events,
          [Symbol.dispose]() { counts.released++; },
        };
      },
    },
  };
  const ctx = {
    get: (key) => options.missing === key ? undefined : services[key],
    effect(action) { disposal.push(action()); },
    on(event, cb, settings) {
      assert.equal(event, 'llm/stream');
      assert.equal(settings.prepend, true);
      middleware.unshift(cb);
      disposal.push(() => middleware.shift());
    },
    logger: { info() {} },
  };
  const config = {
    workspaceRoot: f.contract.workspaceRoot,
    parent: PARENT, trialChild: CHILD, children: [CHILD, OTHER],
  };
  return {
    services, config, events, counts, defs, llm, ctx, agent,
    load(override = config) { return apply(ctx, override); },
    unload() { disposal.reverse().forEach((effect) => effect()); },
    tool() { return defs.get(TOOL); },
    run(args = CHILD) { return defs.get(TOOL).execute(args, f.h.exec); },
  };
}

test('the installed package has a separate name and registers only its inspection tool', (t) => {
  offline();
  const h = mock(env(t));
  h.load();
  assert.equal(name, 'mygal-m22-strict-router');
  assert.deepEqual([...h.defs.keys()], [TOOL]);
  assert.equal(h.counts.stream, 0);
  assert.equal(h.counts.spawn, 0);
  assert.equal(h.counts.lookedUp, 0);
  assert.throws(() => h.load(), /Duplicate Tool/);
});

test('wrong profile never registers a tool or stream hook', (t) => {
  const h = mock(env(t), { profile: 'desktop' });
  assert.throws(() => h.load(), code('WRONG_PROFILE'));
  assert.equal(h.defs.size, 0);
  assert.equal(h.llm.stream({}), 1);
});

test('empty configuration, duplicates and attempted paid override cannot dispatch', async (t) => {
  for (const [settings, expected] of [
    [() => ({}), 'CONFIG_REQUIRED'],
    [(h) => ({ ...h.config, paid: true }), 'CONFIG_REQUIRED'],
    [(h) => ({ ...h.config, children: [CHILD, CHILD] }), 'DUPLICATE_ROUTE'],
  ]) {
    const h = mock(env(t));
    h.load(settings(h));
    assert.equal((await h.run()).code, expected);
    assert.equal(h.counts.lookedUp, 0);
    assert.equal(h.counts.spawn, 0);
    assert.throws(() => h.llm.stream({}), code('PAID_HOST_BLOCKED'));
  }
});

test('known route stays blocked without paid evidence while preserving structured unknowns', async (t) => {
  const h = mock(env(t));
  h.load();
  const result = await h.run();
  assert.equal(result.code, 'PAID_HOST_BLOCKED');
  assert.equal(result.parentId, h.agent.id);
  assert.equal(result.childId, null);
  assert.deepEqual(result.selected, CHILD);
  assert.equal(result.providerRequestId, 'unknown');
  assert.equal(result.providerUsage, 'unknown');
  assert.equal(result.providerBilling, 'unknown');
  assert.equal(result.fallback, false);
  assert.deepEqual(JSON.parse(h.tool().output.render(CHILD, result)[0].text), result);
  assert.equal(h.counts.released, 1);
  assert.equal(h.counts.spawn, 0);
});

test('unknown, aliases, empty options and the non-trial GLM all refuse before lookup', async (t) => {
  const h = mock(env(t));
  h.load();
  for (const [args, expected] of [
    [{ ...CHILD, model: CHILD.model.toUpperCase() }, 'UNKNOWN_ROUTE'],
    [{ ...CHILD, provider: '' }, 'INVALID_ROUTE'],
    [{ ...CHILD, alias: CHILD.model }, 'INVALID_ROUTE'],
    [OTHER, 'OUTSIDE_TRIAL'],
  ]) assert.equal((await h.run(args)).code, expected);
  assert.equal(h.counts.lookedUp, 0);
  assert.equal(h.counts.spawn, 0);
});

test('coinstalled original delegate and missing services explicitly refuse', async (t) => {
  const h = mock(env(t));
  h.defs.set('delegate', { name: 'delegate' });
  h.load();
  assert.equal((await h.run()).code, 'ORIGINAL_PLUGIN_PRESENT');
  assert.equal(h.counts.lookedUp, 0);
  const missing = mock(env(t), { missing: 'sessionQuery' });
  missing.load();
  assert.equal((await missing.run()).code, 'HOST_MISSING');
});

for (const [label, options, expected] of [
  ['no authorization', { events: [] }, 'NO_POLICY'],
  ['wrong exact authorization', { events: [{ type: POLICY, data: { allowedModels: [OTHER] } }] }, 'UNAUTHORIZED_ROUTE'],
  ['bad observation cursor', { offset: -1 }, 'STALE_POLICY'],
  ['cold fallback observation', { source: 'prepared' }, 'STALE_POLICY'],
  ['missing local activation backend', { noSpawn: true }, 'NO_SPAWN'],
]) {
  test(label + ' blocks and releases the observation', async (t) => {
    const h = mock(env(t), options);
    h.load();
    assert.equal((await h.run()).code, expected);
    assert.equal(h.counts.spawn, 0);
    assert.equal(h.counts.released, 1);
  });
}

test('an authorization change during lookup is rejected using the live cursor', async (t) => {
  const f = env(t);
  const h = mock(f, { pause: async () => { f.h.parent.session.seq++; } });
  h.load();
  assert.equal((await h.run()).code, 'STALE_POLICY');
  assert.equal(h.counts.released, 1);
  assert.equal(h.counts.spawn, 0);
});

test('unloading closes the tool, restores the hook and rejects stale closures', async (t) => {
  const f = env(t);
  const h = mock(f, { pause: async () => { h.unload(); } });
  h.load();
  const tool = h.tool();
  assert.equal((await h.run()).code, 'UNLOADED');
  assert.equal(h.tool(), undefined);
  assert.equal((await tool.execute(CHILD, f.h.exec)).code, 'UNLOADED');
  assert.equal(h.llm.stream({}), 1);
  assert.equal(h.counts.released, 1);
});

test('parent changes, a nonempty directory and user cancellation deny activation', async (t) => {
  const f = env(t, { parentRoute: OTHER });
  const h = mock(f);
  h.load();
  assert.equal((await h.run()).code, 'PARENT_MISMATCH');
  writeFileSync(join(f.fixture.cwd, 'synthetic-file'), 'fixture');
  assert.equal((await h.run()).code, 'UNSAFE_CWD');
  f.h.abort();
  assert.equal((await h.run()).code, 'CANCELLED');
  assert.equal(h.counts.spawn, 0);
});

test('a working directory symlink cannot be authorized', async (t) => {
  const f = env(t);
  const h = mock(f);
  h.load({ ...h.config, workspaceRoot: join(process.env.MODEL_ROUTER_TEST_ROOT, 'alias') });
  assert.equal((await h.run()).code, 'UNSAFE_CWD');
  assert.equal(h.counts.lookedUp, 0);
});

test('first parent, later parent, child and retry all hit the stream middleware', (t) => {
  const h = mock(env(t));
  h.load();
  for (const selected of [PARENT, PARENT, CHILD, CHILD]) {
    assert.throws(() => h.llm.stream({ ...selected, messages: [] }), code('PAID_HOST_BLOCKED'));
  }
  assert.equal(h.counts.stream, 0);
});

test('bundled offline router uses the exact rc.5 spec and preserves the ledger across restart', async (t) => {
  const f = env(t);
  const adapter = createOfflineRouter({ ...f.h, contract: f.contract, ledger: f.ledger });
  const turn = await adapter.delegate(f.fixture, f.h.exec);
  const [spec] = f.h.reqs;
  assert.deepEqual(Object.keys(spec).sort(),
    ['agentOptions', 'cwd', 'delivery', 'label', 'maxDepth', 'parent', 'prompt', 'provider', 'signal']);
  assert.equal(spec.provider, 'spawn');
  assert.equal(spec.parent, f.h.parent);
  assert.equal(spec.cwd, f.fixture.cwd);
  assert.equal(spec.delivery, 'caller');
  assert.deepEqual(spec.prompt, [{ type: 'text', text: f.fixture.brief }]);
  assert.deepEqual(spec.agentOptions, { ...CHILD, maxTokens: 100_000 });
  assert.ok(spec.signal instanceof AbortSignal);
  assert.equal(turn.stopReason, 'completed');
  assert.equal(f.h.disposed, 1);
  const reopened = new Ledger(f.path);
  t.after(() => reopened.close());
  assert.equal(reopened.summary().held, LIMIT_USD);
  assert.equal(reopened.attempt(turn.fingerprint).child_id, turn.childId);
  assert.equal(reopened.settle(turn.fingerprint, receipt(turn)).actualUsd, '0.003000000');
  assert.equal(reopened.settle(turn.fingerprint, receipt(turn)).idempotent, true);
});

test('bundled offline API retains the permission and mode boundary', (t) => {
  const f = env(t);
  assert.throws(() => createOfflineRouter({ ...f.h, contract: { ...f.contract, mode: 'dsh' }, ledger: f.ledger }),
    code('PAID_HOST_BLOCKED'));
});
