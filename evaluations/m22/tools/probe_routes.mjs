/** Exercise the pinned upstream APIs with synthetic in-memory host services. */
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const upstream = resolve(process.argv[2] ?? ".");
const locks = JSON.parse(readFileSync(new URL("../locks/routers-lock.json", import.meta.url)));
function pinned(name) {
  const directory = resolve(upstream, name);
  const actual = execFileSync("git", ["-C", directory, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  assert.equal(actual, locks[name].commit);
  const modified = execFileSync("git", ["-C", directory, "status", "--porcelain", "--untracked-files=no"],
    { encoding: "utf8" });
  assert.equal(modified, "");
  return directory;
}

const serial = await import(pathToFileURL(resolve(pinned("dsh-model-router"), "index.js")).href);
let delegate;
let events = [{ type: "subagent/model-selection-policy", data: { allowedModels: [
  { provider: "synthetic", model: "test-model" },
] } }];
let activations = 0;
const api = {
  tools: { register(tool) { delegate = tool; } },
  systemPrompt: { section() {} },
  effect(fn) { fn(); },
  get(name) {
    return {
      sessions: { get: () => ({ ownEvents: () => events, requestHeader: () => ({ config: {
        provider: "synthetic", model: "parent",
      } }) }) },
      llm: { listProviders: async () => [{ id: "synthetic" }] },
      subagents: { async startActivation(request) {
        activations += 1;
        assert.deepEqual(request.request.agentOptions, { provider: "synthetic", model: "test-model" });
        return { childId: "fake-child", result: Promise.resolve({
          output: [{ type: "text", text: "local result" }], stopReason: "completed",
        }), dispose() {} };
      } },
    }[name];
  },
};
serial.apply(api, { models: [{ id: "test-model", provider: "synthetic" }], defaultModel: "test-model" });
const payload = { model: "test-model", title: "control", brief: "only local test", reason: "mock" };
const execution = { agent: { id: "fake" } };
assert.equal((await delegate.execute(payload, execution)).route, "synthetic/test-model");
assert.equal((await delegate.execute({ ...payload, model: "not-in-catalog" }, execution)).fallback, true);
events = [];
await assert.rejects(() => delegate.execute(payload, execution), /策略/);
assert.equal(activations, 2);
assert.equal(delegate.isConcurrencySafe(), false);

const advanced = pinned("dsh-team-router");
const manifest = JSON.parse(readFileSync(resolve(advanced, "package.json")));
const team = await import(pathToFileURL(resolve(advanced, "lib/core/routing-policy.js")).href);
const authorization = await import(pathToFileURL(resolve(advanced, "lib/adapter/dsh/authorization.js")).href);
assert.equal(team.createDefaultRoutingConfig().behavior.delegationMode, "passive");
assert.equal(team.parseTarget({ mode: "explicit", provider: "synthetic", model: "test-model" }).model, "test-model");
assert.equal(team.candidateSelected([{ provider: "synthetic", model: "other" }],
  { provider: "synthetic", model: "test-model" }), false);
assert.throws(() => team.parseTarget({ mode: "automatic" }), TypeError);
assert.throws(() => authorization.assertAuthorizedRoute([], { provider: "synthetic", model: "parent" },
  { provider: "synthetic", model: "test-model" }));
console.log(JSON.stringify({
  serial: "explicit dispatch, unknown-model fallback and denied route observed in mock",
  serial_concurrency_safe: delegate.isConcurrencySafe(),
  team: "passive default, explicit custom selection and unauthorized route tested as pure modules",
  team_engine: manifest.engines.dsh,
  installed_host: "0.2.2-rc.5",
  host_loaded: false,
  network_requests: 0,
}, null, 2));
