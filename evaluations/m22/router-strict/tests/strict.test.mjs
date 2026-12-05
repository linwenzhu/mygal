import test from 'node:test';
import assert from 'node:assert/strict';
import { chmodSync } from 'node:fs';
import { join } from 'node:path';
import { setImmediate as tick } from 'node:timers/promises';
import { LIMIT_USD, offline, policyConfig } from '../contract.mjs';
import { Ledger } from '../ledger.mjs';
import { inspect } from '../router.mjs';
import { CHILD, OTHER, PARENT, env, host, receipt } from './mock.mjs';

const code = (key) => (err) => err.code === key;
const fresh = (index, extras = {}) => host({ parentId: 'synthetic-parent-' + index, ...extras });

test('tests run with filesystem scoping, no network, no child process', () => {
  offline();
  assert.equal(process.permission.has('net'), false);
  assert.equal(process.permission.has('child'), false);
});

test('real Host mode is blocked before consulting services or pricing', (t) => {
  const f = env(t);
  f.contract.mode = 'dsh';
  assert.throws(() => f.make(), code('PAID_HOST_BLOCKED'));
  assert.throws(() => inspect(f.contract, f.fixture), code('PAID_HOST_BLOCKED'));
  assert.equal(f.h.reqs.length, 0);
});

test('exact custom route sends flattened rc.5 activation and keeps authoritative fields unknown', async (t) => {
  const f = env(t);
  const result = await f.run();
  assert.deepEqual(result.requested, CHILD);
  assert.deepEqual(result.selected, CHILD);
  assert.deepEqual(result.hostChildRoute, CHILD);
  assert.equal(result.fallback, false);
  assert.equal(result.providerReturnedIdentity, 'unknown');
  assert.equal(result.providerUsage, 'unknown');
  assert.equal(result.stopReason, 'completed');
  assert.equal(result.status, 'awaiting-reconciliation');
  assert.equal(result.output, 'Synthetic complete');
  const [spec] = f.h.reqs;
  assert.equal(spec.provider, 'spawn');
  assert.equal(spec.delivery, 'caller');
  assert.equal(spec.parent, f.h.parent);
  assert.equal(spec.request, undefined);
  assert.deepEqual(spec.agentOptions, { ...CHILD, maxTokens: 100_000 });
  assert.deepEqual(spec.prompt, [{ type: 'text', text: f.fixture.brief }]);
  assert.equal(spec.maxDepth, 1);
  assert.equal(f.h.disposed, 1);
  assert.equal(f.ledger.summary().held, LIMIT_USD);
});

test('a second explicitly approved custom provider is a distinct pair', async (t) => {
  const f = env(t, { childRoute: OTHER });
  const result = await f.run({ ...f.fixture, ...OTHER });
  assert.equal(result.status, 'awaiting-reconciliation');
  assert.deepEqual(result.hostChildRoute, OTHER);
});

for (const [label, overrides, expected] of [
  ['unknown model', { model: 'unknown' }, 'UNKNOWN_ROUTE'],
  ['wrong model case', { model: CHILD.model.toUpperCase() }, 'UNKNOWN_ROUTE'],
  ['wrong provider', { provider: OTHER.provider }, 'UNKNOWN_ROUTE'],
  ['empty model', { model: '' }, 'INVALID_ROUTE'],
  ['trailing route whitespace', { model: CHILD.model + ' ' }, 'INVALID_ROUTE'],
  ['implicit model', { model: undefined }, 'INVALID_ROUTE'],
  ['fallback override', { defaultModel: CHILD.model }, 'INVALID_INPUT'],
  ['alias input', { alias: CHILD.model }, 'INVALID_INPUT'],
]) {
  test(label + ' is rejected before spawn or hold', async (t) => {
    const f = env(t);
    await assert.rejects(f.run({ ...f.fixture, ...overrides }), code(expected));
    assert.equal(f.h.reqs.length, 0);
    assert.equal(f.ledger.summary().open, 0);
  });
}

test('malformed or conflicting catalog configuration and budgets fail closed', (t) => {
  const f = env(t);
  const valid = structuredClone(f.contract);
  const cases = [
    ['DUPLICATE_ROUTE', (c) => c.children.push(structuredClone(c.children[0]))],
    ['INVALID_ROUTE', (c) => delete c.children[0].route.provider],
    ['INVALID_INPUT', (c) => { c.children[0].alias = 'some-alias'; }],
    ['INVALID_INPUT', (c) => { c.defaultModel = CHILD.model; }],
    ['UNKNOWN_CAP', (c) => delete c.parent.caps.tokens.reasoning],
    ['UNKNOWN_CAP', (c) => { c.parent.caps.enforcement = 'prompt-length'; }],
    ['UNKNOWN_CAP', (c) => { c.children[0].caps.requests = 0; }],
    ['UNKNOWN_CURRENCY', (c) => { c.parent.pricing.currency = 'CNY'; }],
    ['UNKNOWN_CURRENCY', (c) => { c.parent.pricing.verified = false; }],
    ['UNKNOWN_PRICE', (c) => { c.parent.pricing.perMillion.input = 'unknown'; }],
    ['UNVERIFIED_EVIDENCE', (c) => { c.parent.pricing.asOf = '2026-02-31'; }],
  ];
  for (const [expected, edit] of cases) {
    const next = structuredClone(valid);
    edit(next);
    assert.throws(() => inspect(next, f.fixture), code(expected));
  }
});

for (const [title, settings, expected] of [
  ['policy absent', { policy: null }, 'NO_POLICY'],
  ['policy wrong shape', { policy: { allowedModels: [CHILD] } }, 'NO_POLICY'],
  ['policy duplicate route', { policy: [CHILD, CHILD] }, 'INVALID_POLICY'],
  ['policy missing exact route', { policy: [OTHER] }, 'UNAUTHORIZED_ROUTE'],
  ['policy wrong provider', { policy: [{ ...CHILD, provider: OTHER.provider }] }, 'UNAUTHORIZED_ROUTE'],
  ['session missing', { noSession: true }, 'NO_SESSION'],
  ['parent changed model', { parentRoute: OTHER }, 'PARENT_MISMATCH'],
  ['service missing', { missing: 'llm' }, 'HOST_MISSING'],
  ['spawn unavailable', { noSpawn: true }, 'NO_SPAWN'],
  ['provider absent', { providers: [{ id: PARENT.provider }] }, 'NO_PROVIDER'],
  ['model absent', { models: (p) => p === CHILD.provider ? [] : [{ provider: p, id: PARENT.model }] }, 'NO_MODEL'],
  ['invalid discovery model provider', { models: () => [{ provider: 'wrong', id: PARENT.model }] }, 'BAD_CATALOG'],
]) {
  test(title + ' blocks before dispatch', async (t) => {
    const f = env(t, settings);
    await assert.rejects(f.run(), code(expected));
    assert.equal(f.h.reqs.length, 0);
  });
}

test('policy change during catalog discovery is rechecked', async (t) => {
  const settings = {};
  settings.models = async (provider) => {
    if (provider === CHILD.provider) settings.policy = [OTHER];
    return [{ provider, id: provider === CHILD.provider ? CHILD.model : PARENT.model }];
  };
  // The policy handle observes a live fixture, while catalog calls complete.
  const f = env(t, settings);
  f.h.policyHandle.stateOf = () => settings.policy ?? [CHILD];
  await assert.rejects(f.run(), code('UNAUTHORIZED_ROUTE'));
  assert.equal(f.h.reqs.length, 0);
});

test('cwd escape, dot traversal and symlink are blocked', async (t) => {
  const f = env(t);
  const symbolic = join(process.env.MODEL_ROUTER_TEST_ROOT, 'symlink-cases');
  f.contract.workspaceRoot = symbolic;
  for (const cwd of [f.safe, join(symbolic, 'link'), join(symbolic, 'missing'), symbolic + '/real/../real', symbolic, 'real']) {
    await assert.rejects(f.run({ ...f.fixture, cwd }), code('UNSAFE_CWD'));
  }
  assert.equal(f.h.reqs.length, 0);
});

test('parent and child reserve exactly USD 5 and reject one extra nanoUSD', async (t) => {
  const f = env(t);
  const exact = inspect(f.contract, f.fixture);
  assert.equal(exact.parentUsd, '1.000000000');
  assert.equal(exact.childUsd, '4.000000000');
  assert.equal(exact.combinedUsd, '5.000000000');
  f.contract.children[0].caps.tokens.cacheRead = 1;
  assert.equal(inspect(f.contract, f.fixture).combinedUsd, '5.000000001');
  await assert.rejects(f.run(), code('OVER_BUDGET'));
  assert.equal(f.h.reqs.length, 0);
  f.contract.children[0].caps.tokens.cacheRead = 0;
  assert.equal((await f.run()).reservedUsd, '5.000000000');
});

test('non-USD amounts use an explicit conservative FX snapshot and round up', async (t) => {
  const f = env(t);
  const role = f.contract.children[0];
  role.pricing.currency = 'CNY';
  role.pricing.fx = { verified: true, source: 'https://fx.example.invalid/bound', asOf: '2026-12-05', usdUpperPerUnit: '0.1' };
  assert.equal(inspect(f.contract, f.fixture).combinedUsd, '1.400000000');
  const done = await f.run();
  const bill = receipt(done);
  bill.requests[1].currency = 'CNY';
  bill.requests[1].amount = '0.000000001';
  assert.equal(f.ledger.settle(done.fingerprint, bill).actualUsd, '0.001000001');
});

test('two asynchronous routes on separate DB connections produce one activation', async (t) => {
  const f = env(t);
  const second = new Ledger(f.path);
  t.after(() => second.close());
  const h2 = fresh(2);
  const candidates = await Promise.allSettled([
    f.run(),
    f.make(h2, second).delegate({ ...f.fixture, trialId: 'T-other', brief: 'Different synthetic intent.' }, h2.exec),
  ]);
  assert.equal(candidates.filter((r) => r.status === 'fulfilled').length, 1);
  assert.equal(candidates.find((r) => r.status === 'rejected').reason.code, 'ACTIVE_OR_BLOCKED');
  assert.equal(f.h.reqs.length + h2.reqs.length, 1);
});

test('completed or renamed trials cannot be replayed under a new session', async (t) => {
  const f = env(t);
  const done = await f.run({ ...f.fixture, ...OTHER }, fresh(10, { childRoute: OTHER }));
  f.ledger.settle(done.fingerprint, receipt(done, { childRoute: OTHER }));
  await assert.rejects(f.run({ ...f.fixture, ...OTHER }, fresh(11)), code('DUPLICATE_TRIAL'));
  await assert.rejects(f.run({ ...f.fixture, ...OTHER, trialId: 'renamed-trial' }, fresh(12)), code('DUPLICATE_TRIAL'));
  await assert.rejects(f.run({ ...f.fixture, ...OTHER, trialId: 'T-different', brief: 'new' }, fresh(10)), code('REUSED_SESSION'));
});

test('actual settled amounts are shared with later trial reservations', async (t) => {
  const f = env(t, { childRoute: OTHER });
  const done = await f.run({ ...f.fixture, ...OTHER });
  const billed = f.ledger.settle(done.fingerprint, receipt(done, { childRoute: OTHER }));
  assert.equal(billed.actualUsd, '0.003000000');
  await assert.rejects(f.run({ ...f.fixture, trialId: 'T-second', brief: 'New synthetic content.' }, fresh(20)), code('OVER_BUDGET'));
  assert.equal(f.ledger.summary().settled, 3_000_000);
});

test('session and provider request evidence is bound; settlement is idempotent', async (t) => {
  const f = env(t);
  const done = await f.run();
  const bill = receipt(done);
  const observed = bill.requests[1];
  const note = { role: 'child', provider: CHILD.provider, id: observed.id, sessionId: done.childId };
  f.ledger.observeRequest(done.fingerprint, note);
  f.ledger.observeRequest(done.fingerprint, note);
  assert.throws(() => f.ledger.settle(done.fingerprint,
    { ...bill, requests: bill.requests.slice(0, 1) }), code('INCOMPLETE_RECEIPT'));
  assert.throws(() => f.ledger.settle(done.fingerprint,
    { ...bill, parentId: 'other-session' }), code('SESSION_MISMATCH'));
  assert.equal(f.ledger.settle(done.fingerprint, bill).idempotent, false);
  assert.equal(f.ledger.settle(done.fingerprint, bill).idempotent, true);
  assert.throws(() => f.ledger.settle(done.fingerprint, { ...bill, evidence: 'other' }), code('ALREADY_SETTLED'));
  assert.equal(f.ledger.summary().settledUsd, '0.003000000');
  const stored = f.ledger.requests(done.fingerprint).find((request) => request.role === 'child');
  assert.deepEqual(stored.returned, CHILD);
  assert.deepEqual(stored.tokens, bill.requests[1].tokens);
  assert.equal(stored.session_id, done.childId);
  assert.equal(stored.usd, '0.002000000');
});

test('missing provider return identity holds funds; known mismatch books charge and freezes', async (t) => {
  const f = env(t);
  const done = await f.run();
  const bill = receipt(done);
  bill.requests[1].returned = null;
  assert.throws(() => f.ledger.settle(done.fingerprint, bill), code('UNKNOWN_IDENTITY'));
  assert.equal(f.ledger.summary().held, LIMIT_USD);
  bill.requests[1].returned = OTHER;
  assert.equal(f.ledger.settle(done.fingerprint, bill).state, 'violation');
  assert.equal(f.ledger.summary().settledUsd, '0.003000000');
  await assert.rejects(f.run({ ...f.fixture, trialId: 'new', brief: 'new' }, fresh(20)), code('ACTIVE_OR_BLOCKED'));
});

test('child route mismatch and missing Host identity cannot pass', async (t) => {
  for (const [settings, expected] of [[{ childRoute: OTHER }, 'CHILD_MISMATCH'], [{ hideChild: true }, 'UNKNOWN_CHILD_ROUTE']]) {
    const f = env(t, settings);
    const done = await f.run();
    assert.equal(done.status, 'unknown');
    assert.equal(done.error.code, expected);
    assert.equal(f.h.disposed, 1);
    assert.equal(f.ledger.summary().held, LIMIT_USD);
  }
});

test('unexpected fallback result is rejected and retains the hold', async (t) => {
  const f = env(t, { result: async () => ({ fallback: true, stopReason: 'completed', output: [] }) });
  const done = await f.run();
  assert.equal(done.error.code, 'UNEXPECTED_FALLBACK');
  assert.equal(done.fallback, true);
  assert.equal(f.ledger.summary().held, LIMIT_USD);
});

test('pre-aborted parent produces no spawn and no hold', async (t) => {
  const f = env(t);
  f.h.abort();
  await assert.rejects(f.run(), code('CANCELLED'));
  assert.equal(f.h.reqs.length, 0);
  assert.equal(f.ledger.summary().held, 0);
});

test('pending result cancels without automatic retry; cleanup is awaited', async (t) => {
  let finish;
  const f = env(t, { result: () => new Promise(() => {}),
    dispose: () => new Promise((resolve) => { finish = resolve; }) });
  let resolved = false;
  const p = f.run().then((val) => { resolved = true; return val; });
  await tick();
  f.h.abort();
  while (!finish) await tick();
  assert.equal(resolved, false);
  assert.equal(f.h.reqs.length, 1);
  finish();
  const done = await p;
  assert.equal(done.error.code, 'CANCELLED');
  assert.equal(f.ledger.summary().held, LIMIT_USD);
});

test('start or result rejection persists the reservation; cleanup failure retains the original error', async (t) => {
  const start = env(t, { activation: async () => { throw new Error('Synthetic startup failed'); } });
  const fail = await start.run();
  assert.equal(fail.error.message, 'Synthetic startup failed');
  assert.equal(start.ledger.summary().held, LIMIT_USD);
  const f = env(t, { result: async () => { throw new Error('Synthetic result failed'); },
    dispose: async () => { throw new Error('Synthetic disposal failed'); } });
  const done = await f.run();
  assert.equal(done.error.message, 'Synthetic result failed');
  assert.equal(done.cleanupError.message, 'Synthetic disposal failed');
  assert.equal(f.ledger.summary().held, LIMIT_USD);
});

test('bounded result and cleanup waits each retain the reservation', async (t) => {
  const f = env(t, { timeoutMs: 35, cleanupTimeoutMs: 35, result: () => new Promise(() => {}),
    dispose: () => new Promise(() => {}) });
  const done = await f.run();
  assert.equal(done.error.code, 'TIMEOUT');
  assert.equal(done.cleanupError.code, 'CLEANUP_TIMEOUT');
  assert.equal(f.h.reqs.length, 1);
  assert.equal(f.ledger.summary().open, 1);
});

test('late acceptance is associated and disposed after the caller deadline', async (t) => {
  let accept;
  const f = env(t, { timeoutMs: 35, activation: (spec, make) => new Promise((resolve) => {
    accept = () => resolve(make(spec));
  }) });
  const done = await f.run();
  assert.equal(done.error.code, 'TIMEOUT');
  assert.equal(done.cleanupDeferred, true);
  assert.equal(f.ledger.summary().open, 1);
  accept();
  await tick();
  assert.equal(f.h.disposed, 1);
  assert.ok(f.ledger.attempt(done.fingerprint).child_id);
});

test('only one explicitly reconciled transient retry is allowed', async (t) => {
  const f = env(t, { activation: async () => { throw new Error('Not yet proven'); } });
  const first = await f.run();
  await assert.rejects(f.run({ ...f.fixture, retry: true }, fresh(21)), code('ACTIVE_OR_BLOCKED'));
  const proof = receipt(first, { empty: true });
  assert.throws(() => f.ledger.settle(first.fingerprint, { ...proof, transientNotAccepted: false }), code('INVALID_RECEIPT'));
  assert.equal(f.ledger.settle(first.fingerprint, proof).state, 'retryable');
  const restarted = new Ledger(f.path);
  t.after(() => restarted.close());
  const h2 = fresh(22, { activation: async () => { throw new Error('Synthetic retry'); } });
  const second = await f.make(h2, restarted).delegate({ ...f.fixture, retry: true }, h2.exec);
  assert.equal(second.ordinal, 2);
  assert.notEqual(second.fingerprint, first.fingerprint);
  assert.equal(restarted.settle(second.fingerprint, receipt(second, { empty: true })).state, 'settled');
  await assert.rejects(f.run({ ...f.fixture, retry: true }, fresh(23)), code('DUPLICATE_TRIAL'));
});

test('request IDs cannot be charged twice across trials', async (t) => {
  const f = env(t, { childRoute: OTHER });
  const first = await f.run({ ...f.fixture, ...OTHER });
  const bill = receipt(first, { childRoute: OTHER });
  f.ledger.settle(first.fingerprint, bill);
  const next = await f.run({ ...f.fixture, ...OTHER, trialId: 'T-new', brief: 'New intent.' }, fresh(30, { childRoute: OTHER }));
  const duplicate = receipt(next, { childRoute: OTHER });
  duplicate.requests[0].id = bill.requests[0].id;
  assert.throws(() => f.ledger.settle(next.fingerprint, duplicate), code('DUPLICATE_REQUEST'));
  assert.equal(f.ledger.summary().settledUsd, '0.003000000');
  assert.equal(f.ledger.summary().open, 1);
});

test('coarse limits exceeding observed token caps trip a ledger violation', async (t) => {
  const f = env(t);
  const done = await f.run();
  const bill = receipt(done);
  bill.requests[1].tokens.reasoning = 1;
  assert.equal(f.ledger.settle(done.fingerprint, bill).state, 'violation');
  assert.equal(f.ledger.summary().violations, 1);
});

test('private ledger file modes are enforced', (t) => {
  const f = env(t);
  chmodSync(f.path, 0o640);
  assert.throws(() => new Ledger(f.path), code('UNSAFE_LEDGER'));
});

test('an interrupted process retains its reservation across a reopened DB', (t) => {
  const f = env(t);
  const cfg = policyConfig(f.contract);
  const { intentHash } = inspect(f.contract, f.fixture);
  const done = f.ledger.reserve({
    trial: f.fixture.trialId, intentHash, retry: false, parentId: f.h.parent.id,
    parent: cfg.parent, child: [...cfg.children.values()][0], approvalRef: cfg.approvalRef,
  });
  const reopened = new Ledger(f.path);
  t.after(() => reopened.close());
  assert.equal(reopened.pending()[0].fingerprint, done.fingerprint);
  const proof = receipt({ ...done, parentId: f.h.parent.id, childId: null }, { empty: true });
  assert.throws(() => reopened.settle(done.fingerprint, proof), code('ACTIVE_TRIAL'));
  assert.deepEqual(reopened.recover(done.fingerprint), { state: 'unknown', reason: 'PROCESS_INTERRUPTED' });
  assert.equal(reopened.summary().held, LIMIT_USD);
  assert.equal(reopened.settle(done.fingerprint, proof).state, 'retryable');
});

test('per-request overcharge freezes dispatch even below the combined reservation', async (t) => {
  const f = env(t);
  const done = await f.run();
  const bill = receipt(done);
  bill.requests[0].amount = '1.000000001';
  assert.equal(f.ledger.settle(done.fingerprint, bill).state, 'violation');
  assert.equal(f.ledger.summary().settledUsd, '1.002000001');
});

test('missing usage or incompatible currency cannot release the reservation', async (t) => {
  const f = env(t);
  const done = await f.run();
  const bill = receipt(done);
  delete bill.requests[0].tokens.input;
  assert.throws(() => f.ledger.settle(done.fingerprint, bill), code('UNKNOWN_USAGE'));
  bill.requests[0].tokens.input = 60;
  bill.requests[1].currency = 'CNY';
  assert.throws(() => f.ledger.settle(done.fingerprint, bill), code('UNKNOWN_CURRENCY'));
  assert.equal(f.ledger.summary().held, LIMIT_USD);
});
