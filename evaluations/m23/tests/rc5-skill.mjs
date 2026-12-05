import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

export const inject = ['agentLoop', 'llm', 'sessionQuery', 'skills', 'tools', 'appReady', 'appExit'];
const expected = ['mygal-avg', 'story-short-write'];
const cwd = process.cwd() + '/fixture';

export function apply(ctx) {
  let streams = 0;
  ctx.provide('workingDirectory', { ensure: async () => cwd, get: () => cwd });
  ctx.effect(() => ctx.get('llm').registerAdapter(['m23-fixture'], {
    providerInfo: () => ({ id: 'm23-fixture', name: 'M23 fixture' }),
    providerRetryPolicy: () => undefined,
    prepareCall: async (provider, model) => ({
      model: { provider, id: model, name: model },
      async *stream() {
        streams++;
        yield { type: 'text-delta', index: 0, text: 'LOCAL FIXTURE ONLY' };
        yield { type: 'finish', reason: { kind: 'stop' } };
      },
    }),
  }));
  const exit = ctx.get('appExit');
  ctx.get('appReady').onReady(() => void verify().then(() => exit(0), (error) => {
    console.error(error);
    exit(1);
  }));

  async function verify() {
    const runtime = ctx.get('skills');
    assert.deepEqual((await runtime.list({ cwd })).map(({ name }) => name).sort(), expected);
    assert.equal(streams, 0);
    console.log('PASS rc.5 discovers both frozen workspace Skills without inference');
    const agent = await ctx.get('agentLoop').create('m23-synthetic-session',
      { provider: 'm23-fixture', model: 'local-only' }, { cwd });
    agent.followup({
      id: 'm23-native-prompt', role: 'user',
      source: { kind: 'user', rpcId: 'm23-native-demo' },
      content: [{ type: 'text', text: readFileSync(cwd + '/task.md', 'utf8') }],
    });
    await agent.whenIdle();
    const lease = await ctx.get('sessionQuery').observeSession(agent.id, { projectionMode: 'none' });
    try {
      const instructions = lease.events.filter(({ type, data }) =>
        type === 'user/message' && data.source?.kind === 'skill-invocation' && data.source.form === 'instructions');
      assert.deepEqual(instructions.map(({ data }) => data.source.name), expected);
      assert.ok(instructions[0].data.content[0].text.includes('MyGal AVG 写作'));
      assert.ok(instructions[1].data.content[0].text.includes('story-short-write：网络短篇小说写作'));
      assert.equal(lease.events.filter(({ type }) => type === 'tool/call').length, 0);
      assert.equal(streams, 1);
    } finally {
      lease[Symbol.dispose]();
    }
    console.log('PASS same message loads two full Skill instructions before one in-memory stream; zero tool calls');
  }
}
