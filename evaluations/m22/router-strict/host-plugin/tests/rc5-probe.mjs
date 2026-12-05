/** Runs only under a transient Host with an in-process, credential-free adapter. */
import assert from 'node:assert/strict';

const TOOL = 'mygal_strict_delegate';
const first = { provider: 'synthetic-parent', model: 'synthetic-parent-model' };
const second = { provider: 'synthetic-child', model: 'synthetic-child-model' };
const policyEvent = 'subagent/model-selection-policy';
export const inject = ['tools', 'llm', 'sessions', 'sessionQuery', 'appReady', 'appExit'];

export function apply(ctx, { enabled }) {
  let spawn = 0;
  let dispatched = 0;
  let prepared = 0;
  const agents = new Map();
  const local = { prepareContinuable() {} };
  ctx.provide('agents', agents);
  ctx.provide('subagents', {
    getProvider: (id) => id === 'spawn' ? local : undefined,
    startActivation() { spawn++; throw new Error('Unexpected activation'); },
  });

  const mockAdapter = {
    providerInfo: (id) => ({ id, name: id }),
    providerRetryPolicy: () => undefined,
    prepareCall: async (provider, model) => {
      prepared++;
      return {
        model: { provider, id: model, name: model },
        async *stream() { dispatched++; },
      };
    },
  };
  const llm = ctx.get('llm');
  ctx.effect(() => llm.registerAdapter([first.provider, second.provider], mockAdapter), 'in-memory adapter');

  const appExit = ctx.get('appExit');
  ctx.get('appReady').onReady(() => void verify().then(() => appExit(0), (error) => {
    console.error(error);
    appExit(1);
  }));

  function session(id, routes) {
    const live = ctx.get('sessions').create(id);
    if (routes) live.append(policyEvent, { allowedModels: routes });
    const agent = { id, session: live, model: { current: () => first } };
    agents.set(id, agent);
    return { agent, signal: new AbortController().signal };
  }

  async function verify() {
    const tools = ctx.get('tools');
    const tool = tools.get(TOOL);
    const request = (choice) => ({ ...choice, messages: [], signal: new AbortController().signal });
    const code = (error) => error?.code === 'PAID_HOST_BLOCKED';
    if (enabled !== true) {
      assert.equal(tool, undefined);
      for await (const _ of llm.stream(request(first))) { /* empty fixture stream */ }
      assert.equal(dispatched, 1);
      console.log('PASS rc.5 unregistered; synthetic stream restored');
      return;
    }
    assert.ok(tool);
    assert.equal(tools.get('delegate'), undefined);
    assert.equal(tool.isConcurrencySafe(), false);
    const denied = await tool.execute(second, session('synthetic-without-policy'));
    assert.equal(denied.code, 'NO_POLICY');
    const ok = session('synthetic-authorized', [second]);
    const unknown = await tool.execute({ ...second, model: 'wrong' }, ok);
    assert.equal(unknown.code, 'UNKNOWN_ROUTE');
    const blocked = await tool.execute(second, ok);
    assert.equal(blocked.code, 'PAID_HOST_BLOCKED');
    assert.deepEqual(blocked.selected, second);
    assert.equal(blocked.parentId, ok.agent.id);
    assert.equal(blocked.providerReturnedIdentity, 'unknown');
    assert.equal(blocked.providerRequestId, 'unknown');
    assert.equal(JSON.parse(tool.output.render(second, blocked)[0].text).fallback, false);
    ok.agent.session.append(policyEvent, { allowedModels: [first] });
    assert.equal((await tool.execute(second, ok)).code, 'INVALID_POLICY');
    assert.equal(spawn, 0);
    assert.equal(prepared, 0);
    assert.equal(dispatched, 0);
    console.log('PASS rc.5 tool registered; live policy authorized and changed; zero spawn or discovery');

    // The host waterfall sees first, continuation, prepared and child streams.
    for (const choice of [first, first, second]) assert.throws(() => llm.stream(request(choice)), code);
    for (const choice of [first, second]) {
      const ready = await llm.prepareCall(choice);
      assert.throws(() => ready.stream(request(choice)), code);
    }
    assert.equal(prepared, 2);
    assert.equal(dispatched, 0);
    console.log('PASS rc.5 stream and prepared stream denied; two local metadata preparations precede denial; zero adapter streams');
  }
}
