export const DEFAULT = Object.freeze({ provider: 'deepseek-account', model: 'deepseek-flash' });
export const KIMI = Object.freeze({ provider: 'synthetic-kimi-site', model: 'synthetic-kimi-model' });
export const GLM = Object.freeze({ provider: 'synthetic-glm-site', model: 'synthetic-glm-model' });
export const policy = (...allowedModels) => ({
  type: 'subagent/model-selection-policy', data: { allowedModels },
});
export const config = (route) => ({ id: route.model, provider: route.provider });
export const task = (route = KIMI) => ({
  model: route.model, title: 'control', brief: 'Summarize one synthetic sentence.', reason: 'mock route check',
});

export function host(plugin, options = {}) {
  const requests = [];
  const rendered = [];
  const events = Object.hasOwn(options, 'events') ? options.events : [policy(KIMI, GLM, DEFAULT)];
  const parent = Object.hasOwn(options, 'parent') ? options.parent : DEFAULT;
  const parentAgent = { id: 'synthetic-root', model: { current: () => options.liveParent ?? parent } };
  let tool;
  let disposed = 0;
  const services = {
    sessions: {
      get: () => options.noSession ? null : {
        ...(options.noEvents ? {} : { ownEvents: () => events }),
        requestHeader: () => ({ config: parent }),
      },
    },
    llm: {
      listProviders: async () => options.providers ?? [
        { id: KIMI.provider }, { id: GLM.provider }, { id: DEFAULT.provider },
      ],
    },
    subagents: {
      async startActivation(request) {
        requests.push(request);
        if (options.startError) throw options.startError;
        const result = options.result ? options.result(request) : Promise.resolve({
          output: [{ type: 'text', text: 'synthetic result' }], stopReason: 'completed',
        });
        return {
          childId: 'synthetic-child-' + requests.length,
          result,
          ...(options.noDispose ? {} : { dispose() {
            disposed++;
            return options.dispose?.();
          } }),
        };
      },
    },
  };
  plugin.apply({
    effect: (callback) => callback(),
    get: (key) => options.noServices?.includes(key) ? undefined : services[key],
    tools: { register: (value) => { tool = value; } },
    systemPrompt: { section: (value) => rendered.push(value) },
  }, options.config ?? { models: [config(KIMI), config(GLM)] });
  return {
    requests, rendered, tool, parentAgent,
    get disposed() { return disposed; },
    invoke: (args = task(), signal) => tool.execute(args, { agent: parentAgent, signal }),
  };
}
