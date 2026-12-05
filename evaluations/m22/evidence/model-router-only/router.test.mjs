import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { setImmediate as tick } from 'node:timers/promises';
import { DEFAULT, KIMI, GLM, config, host, policy, task } from './mock-fixtures.mjs';

assert.ok(process.env.MODEL_ROUTER_SOURCE, 'set MODEL_ROUTER_SOURCE to pinned local upstream');
const root = resolve(process.env.MODEL_ROUTER_SOURCE);
const lock = JSON.parse(readFileSync(new URL('./source-lock.json', import.meta.url)));
assert.equal(process.env.MODEL_ROUTER_VERIFIED_HEAD, lock.commit);
assert.equal(process.permission?.has('net'), false, 'run tests using the offline driver');
for (const [name, expected] of Object.entries(lock.files)) {
  assert.equal(createHash('sha256').update(readFileSync(resolve(root, name))).digest('hex'), expected, name);
}
const plugin = await import(pathToFileURL(resolve(root, 'index.js')).href);
const manifest = JSON.parse(readFileSync(resolve(root, 'package.json'), 'utf8'));
const require = createRequire(import.meta.url);
const semverModule = process.env.MODEL_ROUTER_SEMVER;
assert.ok(semverModule, 'set MODEL_ROUTER_SEMVER to an existing node-semver installation');
const semver = require(resolve(semverModule));
const pick = (entry) => entry.request.agentOptions;

test('default catalog and Host-only manifest', async () => {
  const h = host(plugin, { config: {} });
  assert.match(h.rendered[0].text, /deepseek-flash/);
  assert.deepEqual(plugin.inject, ['tools', 'systemPrompt']);
  assert.equal(manifest.dsh.bundle.patch, './cordis.patch.yml');
  assert.equal(manifest.dsh.client, undefined);
  assert.equal((await h.invoke(task(DEFAULT))).route, 'deepseek-account/deepseek-flash');
  assert.deepEqual(pick(h.requests[0]), DEFAULT);
});

test('register two custom provider and model IDs; outbound identity and parent signal match', async () => {
  const h = host(plugin);
  const { signal } = new AbortController();
  const result = await h.invoke({ ...task(), cwd: 'synthetic-relative-workdir' }, signal);
  await h.invoke(task(GLM), signal);
  assert.deepEqual(h.requests.map(pick), [KIMI, GLM]);
  const [activation] = h.requests;
  assert.equal(activation.provider, 'spawn');
  assert.equal(activation.delivery, 'caller');
  assert.equal(activation.signal, signal);
  assert.equal(activation.request.signal, signal);
  assert.equal(activation.request.parent, h.parentAgent);
  assert.equal(activation.request.cwd, 'synthetic-relative-workdir');
  assert.deepEqual(activation.request.prompt, [{ type: 'text', text: task().brief }]);
  assert.equal(result.subagentId, 'synthetic-child-1');
  assert.equal(result.stopReason, 'completed');
  assert.equal(result.output, 'synthetic result');
});

test('an override trims whitespace and keeps the built-in model ID', async () => {
  const route = { provider: KIMI.provider, model: DEFAULT.model };
  const h = host(plugin, {
    config: { models: [{ id: ' deepseek-flash ', provider: ' synthetic-kimi-site ' }] },
    events: [policy(route)],
  });
  await h.invoke(task(route));
  assert.deepEqual(pick(h.requests[0]), route);
});

test('duplicate catalog ID is overwritten by the last valid row', async () => {
  const route = { ...KIMI, provider: GLM.provider };
  const h = host(plugin, {
    config: { models: [config(KIMI), config(route), { id: KIMI.model, provider: '' }] },
    events: [policy(route)],
  });
  await h.invoke();
  assert.deepEqual(pick(h.requests[0]), route);
});

test('missing provider, blank provider, non-string ID and non-array catalog are ignored', async () => {
  for (const models of [[null, { id: KIMI.model }, { id: KIMI.model, provider: '   ' },
    { id: 1, provider: KIMI.provider }], { [KIMI.model]: KIMI.provider }]) {
    const h = host(plugin, { config: { models } });
    const result = await h.invoke();
    assert.equal(result.fallback, true);
    assert.deepEqual(pick(h.requests[0]), DEFAULT);
  }
});

test('invalid optional strengths can break injected prompt rendering', () => {
  assert.throws(() => host(plugin, { config: { models: [{ ...config(KIMI), strengths: 'bad shape' }] } }), TypeError);
});

test('model-like config fields do not create an alias to the provider model', async () => {
  const alias = { ...KIMI, model: 'folder-alias' };
  const h = host(plugin, { config: { models: [{ ...config(alias), model: KIMI.model }] }, events: [policy(alias)] });
  await h.invoke(task(alias));
  assert.deepEqual(pick(h.requests[0]), alias);
});

test('unknown model typo dispatches to chosen allowed fallback; renderer hides its flag', async () => {
  const h = host(plugin, { config: { models: [config(KIMI)], defaultModel: KIMI.model } });
  const misspelled = { ...task(), model: KIMI.model.toUpperCase() };
  const result = await h.invoke(misspelled);
  assert.equal(result.fallback, true);
  assert.equal(result.fallbackFrom, misspelled.model);
  assert.equal(result.model, KIMI.model);
  assert.equal(result.route, KIMI.provider + '/' + KIMI.model);
  assert.deepEqual(h.tool.output.render(misspelled, result), [{ type: 'text', text: 'synthetic result' }]);
  assert.equal(h.requests.length, 1);
});

test('invalid default uses first catalog entry, and fallback still requires policy', async () => {
  const config_ = { models: [config(KIMI)], defaultModel: 'missing-default' };
  const h = host(plugin, { config: config_ });
  assert.equal((await h.invoke({ ...task(), model: 'missing-id' })).model, DEFAULT.model);
  const denied = host(plugin, { config: config_, events: [policy(KIMI)] });
  await assert.rejects(denied.invoke({ ...task(), model: 'missing-id' }), /不在本会话/);
  assert.equal(denied.requests.length, 0);
});

test('known providers and models must exactly match latest policy', async () => {
  const h = host(plugin, { events: [policy(KIMI), policy({ ...KIMI, provider: 'wrong-provider' })] });
  await assert.rejects(h.invoke(), /不在本会话/);
  const typo = host(plugin, { events: [policy({ ...KIMI, model: KIMI.model + '-typo' })] });
  await assert.rejects(typo.invoke(), /不在本会话/);
  assert.equal(h.requests.length + typo.requests.length, 0);
  const correct = host(plugin, { events: [policy(GLM), policy(KIMI)] });
  assert.equal((await correct.invoke()).fallback, false);
});

test('malformed latest policy denies; previous policy and parent are not used', async () => {
  for (const data of [{ allowedModels: [{}] }, { allowedModels: 'bad' }, null]) {
    const h = host(plugin, { events: [policy(KIMI), { ...policy(), data }], parent: KIMI });
    await assert.rejects(h.invoke(), /不在本会话/);
    assert.equal(h.requests.length, 0);
  }
});

test('session absent denies and malformed null event list errors before dispatch', async () => {
  for (const options of [{ noSession: true }, { noServices: ['sessions'] }, { events: null }]) {
    const h = host(plugin, options);
    await assert.rejects(h.invoke());
    assert.equal(h.requests.length, 0);
  }
});

test('no policy uses request header route; absent header cannot authorize', async () => {
  const h = host(plugin, { noEvents: true, parent: DEFAULT, liveParent: KIMI });
  await assert.rejects(h.invoke(), /没有记录/);
  await h.invoke(task(DEFAULT));
  assert.deepEqual(pick(h.requests[0]), DEFAULT);
  const noParent = host(plugin, { events: [], parent: null });
  await assert.rejects(noParent.invoke(), /没有记录/);
  assert.equal(noParent.requests.length, 0);
});

test('provider not mounted denies even when policy allows exact model', async () => {
  const h = host(plugin, { providers: [{ id: 'different-provider' }] });
  await assert.rejects(h.invoke(), /未配置/);
  assert.equal(h.requests.length, 0);
});

test('provider discovery is optional; existing provider does not verify model registry', async () => {
  const h = host(plugin, { providers: [{ id: KIMI.provider, models: ['other-model'] }] });
  await h.invoke();
  assert.deepEqual(pick(h.requests[0]), KIMI);
  const noLLM = host(plugin, { noServices: ['llm'] });
  await noLLM.invoke();
  assert.equal(noLLM.requests.length, 1);
});

test('missing dispatch service or startup failure never auto-retries', async () => {
  const missing = host(plugin, { noServices: ['subagents'] });
  await assert.rejects(missing.invoke(), /unavailable/);
  const broken = host(plugin, { startError: new Error('synthetic start error') });
  await assert.rejects(broken.invoke(), /could not start.*synthetic start error/);
  assert.equal(broken.requests.length, 1);
  assert.equal(broken.disposed, 0);
});

test('empty or non-text output and diagnostic handling', async () => {
  const empty = host(plugin, { result: async () => ({ output: [{ type: 'image' }] }) });
  assert.equal((await empty.invoke()).output, '');
  assert.equal(empty.tool.output.render(task(), { output: '' })[0].text, '(the delegated task returned no text)');
  const diag = host(plugin, { result: async () => ({
    output: [{ type: 'text', text: ' A ' }, {type: 'other'}, { type: 'text', text: 'B' }],
    diagnostic: 'synthetic note', stopReason: { kind: 'error' },
  }) });
  const result = await diag.invoke();
  assert.equal(result.output, 'A \nB\n\n[diagnostic] synthetic note');
  assert.equal(result.stopReason, '[object Object]');
});

test('structured provider identity and usage are not propagated', async () => {
  const h = host(plugin, { result: async () => ({
    model: 'provider-reported-model', route: 'other-provider/model', usage: { inputTokens: 13 },
    provider: 'other-provider', metadata: { requestId: 'synthetic-receipt' },
    stopReason: 'completed', output: [{ type: 'text', text: 'answer' }],
  }) });
  const result = await h.invoke();
  assert.equal(result.model, KIMI.model);
  assert.equal(result.route, KIMI.provider + '/' + KIMI.model);
  for (const key of ['usage', 'metadata', 'provider', 'requestId']) assert.ok(!(key in result));
  assert.equal(h.disposed, 1);
});

test('result rejection calls dispose; synchronous dispose can mask the original error', async () => {
  const rejected = host(plugin, { result: async () => { throw new Error('synthetic result failure'); } });
  await assert.rejects(rejected.invoke(), /synthetic result failure/);
  assert.equal(rejected.disposed, 1);
  const cleanup = host(plugin, {
    result: async () => { throw new Error('synthetic result failure'); },
    dispose: () => { throw new Error('synthetic dispose failure'); },
  });
  await assert.rejects(cleanup.invoke(), /synthetic dispose failure/);
  assert.equal(cleanup.disposed, 1);
});

test('signal reaches mock child; simulated cancellation and timeout settle exactly once', async () => {
  for (const reason of ['synthetic cancelled', 'synthetic timeout']) {
    const controller = new AbortController();
    const h = host(plugin, { result: ({ signal }) => new Promise((_, reject) => {
      signal.addEventListener('abort', () => reject(signal.reason), { once: true });
    }) });
    const promise = h.invoke(task(), controller.signal);
    await tick();
    controller.abort(new Error(reason));
    await assert.rejects(promise, new RegExp(reason));
    assert.equal(h.requests.length, 1);
    assert.equal(h.disposed, 1);
    assert.equal(h.tool.timeoutMs, 1_800_000);
  }
});

test('async disposal is not awaited', async () => {
  let finish;
  let completed = false;
  const disposal = new Promise((resolve) => { finish = resolve; }).then(() => { completed = true; });
  const h = host(plugin, { dispose: () => disposal });
  await h.invoke();
  assert.equal(completed, false);
  finish();
  await disposal;
});

test('sequential repeats are not deduplicated and direct parallel calls are not locked', async () => {
  const serial = host(plugin);
  await serial.invoke();
  await serial.invoke();
  assert.equal(serial.requests.length, 2);
  assert.equal(serial.tool.isConcurrencySafe(), false);
  const releases = [];
  const parallel = host(plugin, { result: () => new Promise((resolve) => releases.push(resolve)) });
  const one = parallel.invoke();
  const two = parallel.invoke();
  await tick();
  try {
    assert.equal(parallel.requests.length, 2);
  } finally {
    for (const release of releases) release({ output: [] });
    await Promise.all([one, two]);
  }
});

test('actual node-semver parses the declared prerelease and stable range', (testContext) => {
  const expected = {
    '0.2.0-rc.1': true, '0.2.1-rc.1': true, '0.2.2-rc.5': true,
    '0.2.0': true, '0.2.1': true, '0.2.2': true, '0.2.3': true, '1.0.0': true,
    '0.1.99': false, '0.2.3-alpha.3': false,
  };
  const actual = Object.fromEntries(Object.keys(expected).map((v) => [v, semver.satisfies(v, manifest.engines.dsh)]));
  assert.deepEqual(actual, expected);
  testContext.diagnostic('MODEL_ROUTER_SEMVER ' + JSON.stringify({
    library: require(resolve(semverModule, 'package.json')).version,
    range: manifest.engines.dsh, includePrerelease: false, actual,
  }));
});
