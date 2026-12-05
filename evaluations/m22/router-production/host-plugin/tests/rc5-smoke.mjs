import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';
import { basename } from 'node:path';

const TOOL = 'mygal_model_delegate';
const parent = { provider: 'deepseek-official', model: 'deepseek-flash' };
const kimi = { provider: 'kimi-custom', model: 'kimi-k3.1-pro' };
const glm = { provider: 'glm-custom', model: 'glm-5.3' };
const routes = [parent, kimi, glm];
const text = (s) => ({ type: 'text', text: s });
const finish = { type: 'finish', reason: { kind: 'stop' } };
export const inject = ['tools', 'llm', 'sessions', 'sessionQuery', 'agentLoop', 'appReady', 'appExit'];

export function apply(ctx, { enabled }) {
  const calls = [];
  const wrote = new Map();
  const discovered = [];
  const cwd = process.cwd() + '/workspace';
  const tools = ctx.get('tools');
  const llm = ctx.get('llm');
  let activated = 0;
  let cancelling;
  const onChild = ({ agent }) => {
    if (agent.session.header.origin === 'subagent') activated++;
  };
  ctx.on('agent/created', onChild);
  ctx.effect(() => tools.register({
    name: 'local_ordinary_fixture',
    description: 'A fixture ordinary tool',
    parameters: { type: 'object', properties: {}, additionalProperties: false },
    output: { schema: { type: 'null' }, render: () => [] },
    execute: () => { throw new Error('Child gained an ordinary tool'); },
  }));
  ctx.effect(() => llm.registerAdapter(routes.map((r) => r.provider), {
    providerInfo: (id) => ({ id, name: id }),
    providerRetryPolicy: () => undefined,
    listModels: async (provider) => {
      discovered.push(provider);
      return routes.filter((r) => r.provider === provider).map((r) => ({ provider, id: r.model, name: r.model }));
    },
    prepareCall: async (provider, model) => ({
      model: { provider, id: model, name: model },
      async *stream(request) {
        const exposed = (request.tools ?? []).map((tool) => tool.name);
        const body = request.messages.flatMap((message) => message.role === 'user'
          ? message.content.filter((block) => block.type === 'text').map((block) => block.text) : []);
        calls.push({ provider, model, exposed, body, maxTokens: request.maxTokens });
        if (provider !== parent.provider && body.includes('Cancel this child now')) {
          await new Promise((resolve, reject) => {
            request.signal.addEventListener('abort', () => reject(request.signal.reason), { once: true });
            cancelling?.();
          });
        }
        if (exposed.includes(TOOL)) {
          const header = body.findLast((value) => value.startsWith('@mygal-route ')).split('\n')[0].split(' ');
          const [, provider, model] = header;
          yield { type: 'tool-call-delta', index: 0, id: 'call-' + calls.length, name: TOOL,
            argumentsDelta: JSON.stringify({ provider, model }) };
        } else {
          yield { type: 'text-delta', index: 0, text: provider === parent.provider ? 'ordinary answer' : 'child answer' };
        }
        yield finish;
      },
    }),
  }));
  ctx.provide('workingDirectory', {
    get: (session) => wrote.get(session) ?? session.header.cwd,
    set: (agent, dir) => {
      assert.equal(basename(dir), 'workspace');
      wrote.set(agent.session, dir);
      agent.session.append('working-directory/change', { cwd: dir });
      return Promise.resolve(dir);
    },
  });
  const appExit = ctx.get('appExit');
  ctx.get('appReady').onReady(() => void verify().then(() => appExit(0), (err) => {
    console.error(err);
    appExit(1);
  }));

  async function verify() {
    assert.equal(tools.get('delegate'), undefined);
    assert.equal(Boolean(tools.get(TOOL)), enabled);
    assert.equal(ctx.get('subagents').getProvider('spawn').inheritsParentContext, false);
    const agent = await ctx.get('agentLoop').create('synthetic-parent', parent, { cwd });
    agent.session.append('subagent/model-selection-policy', { allowedModels: [kimi, glm] });
    let counter = 0;
    async function send(body, source = { kind: 'user', rpcId: 'owner-' + (counter + 1) }) {
      agent.followup({ id: 'synthetic-msg-' + ++counter, role: 'user', content: [text(body)], source });
      await agent.whenIdle();
    }
    await send('ordinary fixture');
    assert.equal(calls.length, 1);
    assert.deepEqual(calls[0].exposed, ['local_ordinary_fixture']);
    assert.equal(activated, 0);
    if (!enabled) {
      await send('@mygal-route kimi-custom kimi-k3.1-pro\nunexposed');
      assert.equal(calls.length, 2);
      assert.equal(activated, 0);
      console.log('PASS rc.5 ordinary inference unchanged and delegation unavailable');
      return;
    }
    await send('@mygal-route kimi-custom wrong-model\nwrong exact ID');
    await send('@mygal-route kimi-custom kimi-k3.1-pro\nno owner RPC', { kind: 'user' });
    assert.equal(activated, 0);
    assert.equal(discovered.length, 0);
    assert.equal(calls.length, 3);
    for (const route of [kimi, glm]) {
      await send('@mygal-route ' + route.provider + ' ' + route.model + '\nSend this exact child text');
      const observation = await ctx.get('sessionQuery').observeSession(agent.id, { projectionMode: 'none' });
      try {
        const last = observation.events.findLast((event) => event.type === 'tool/result');
        assert.ok(last, 'real native execution should log tool/result');
        const result = JSON.parse(last.data.message.content[0].text);
        assert.equal(result.status, 'completed', JSON.stringify(result));
        assert.equal(result.cleanup, 'disposed');
        assert.deepEqual(result.hostChildRoute, route);
        assert.equal(result.providerReturnedIdentity, 'unknown');
        const child = calls.find((call) => call.provider === route.provider);
        assert.ok(child);
        assert.deepEqual(child.exposed, []);
        assert.ok(child.body.includes('Send this exact child text'));
        assert.ok(!child.body.some((body) => body.includes('ordinary fixture') || body.includes('@mygal-route')));
        assert.equal(child.maxTokens, 2048);
      } finally {
        observation[Symbol.dispose]();
      }
    }
    assert.deepEqual(discovered, [kimi.provider, glm.provider]);
    assert.equal(activated, 2);
    assert.equal(calls.filter((call) => call.provider === parent.provider && call.exposed.includes(TOOL)).length, 2);
    assert.equal(calls.length, 9);
    console.log('PASS rc.5 ordinary inference schema unchanged; automatic and unknown routes hidden');
    console.log('PASS rc.5 owner prompt, native tool registry, live policy, local spawn and disposal for Kimi/GLM fixtures');
    console.log('PASS rc.5 child tool list empty, bounded local loop and exact brief without parent history');

    const noPolicy = await ctx.get('agentLoop').create('synthetic-unauthorized', parent, { cwd });
    noPolicy.followup({ id: 'deny-msg', role: 'user', source: { kind: 'user', rpcId: 'owner-deny' },
      content: [text('@mygal-route kimi-custom kimi-k3.1-pro\nUnauthorized fixture')] });
    await noPolicy.whenIdle();
    const denied = await ctx.get('sessionQuery').observeSession(noPolicy.id, { projectionMode: 'none' });
    try {
      const result = denied.events.findLast((event) => event.type === 'tool/result');
      assert.equal(JSON.parse(result.data.message.content[0].text).code, 'NO_POLICY');
      assert.equal(activated, 2);
      assert.equal(discovered.length, 2);
    } finally {
      denied[Symbol.dispose]();
    }
    console.log('PASS rc.5 persisted authorization required before discovery or spawn');

    cancelling = () => agent.cancel({ kind: 'user' });
    await send('@mygal-route kimi-custom kimi-k3.1-pro\nCancel this child now');
    cancelling = undefined;
    assert.equal(activated, 3);
    assert.equal(calls.filter((call) => call.provider === kimi.provider).length, 2);
    assert.deepEqual(discovered, [kimi.provider, glm.provider, kimi.provider]);
    const activeChildren = () => ctx.get('agents').list().filter((member) => member.session.header.origin === 'subagent');
    const cutoff = Date.now() + 2500;
    while (activeChildren().length && Date.now() < cutoff) await delay(10);
    assert.equal(activeChildren().length, 0);
    console.log('PASS rc.5 owner cancellation reaches child; live child disposed and no retry');
  }
}
