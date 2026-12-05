"""Hash and locate selected rc.5 packaged interfaces without starting DSH."""
import hashlib
import json
import struct
import sys

ENTRIES = {
    "cordis/lib/index.js": ('Reflect.apply(callback, thisArg, [...args, next])', 'on(name, listener, options)'),
    "dsh-app-boot/lib/index.js": ('patch: id is required for non-insert patches', 'function loadLayeredEnv('),
    "dsh/lib/bin-CwxESKe-.js": ('add <pkg>, remove <pkg>, why <pkg>', '--dump-config'),
    "dsh/lib/profile-boot-QhDEDXsF.js": ('provideCmdline(hostCtx,', 'appReady.commit()'),
    "dsh-cmdline/lib/index.js": ('ctx.provide("appReady", host.ready)',),
    "dsh-web-app/lib/startup.js": ('--no-open', '--host <host>'),
    "dsh-session-query/lib/index.js": ('observeSession(sessionId, options = {})', 'source: "live"',
                                       'get events()', 'projectionMode = "all"', '[Symbol.dispose]:'),
    "dsh-session-query-sqlite/lib/index.js": ('class extends SessionQueryEngine',),
    "dsh-tool-subagent/lib/model-selection-settings.js": (
        'ctx.on("agent/created"', 'target.append("subagent/model-selection-policy"',
    ),
    "dsh-tool-subagent/lib/index.js": ('...request,', 'ctx.subagents.startActivation({'),
    "dsh-subagent/lib/index.js": ('async startActivation(spec)', 'spec.parent.id'),
    "dsh-subagent/lib/typert.host.js": ('startActivation(spec: SubagentActivationSpec)',
                                      'export interface SubagentStartRequest', 'export interface SubagentResult'),
    "dsh-tools/lib/index.js": ('register(definition, options = {})', 'get(name, scope, toolSet)'),
    "dsh-llm/lib/index.js": ('adapter.listModels(provider)', 'await registration.adapter.prepareCall(provider, model, signal)',
                             'return this.streamWithRegistration(options, {', '"llm/stream", options'),
    "dsh-agent-loop/lib/index.js": ('this.loopCtx.llm.stream(request)', '"agent/request-error"', 'this.loopCtx.tools.execute('),
}


def main(path):
    report = {}
    with open(path, "rb") as archive:
        first, header, serialized, size = struct.unpack("<IIII", archive.read(16))
        if first != 4 or size > serialized or header > 64 * 1024 * 1024:
            raise ValueError("Invalid ASAR header")
        manifest = json.loads(archive.read(size))
        for package, anchors in ENTRIES.items():
            node = manifest
            for component in ("dsh/node_modules/@deepseek-ai/" + package).split("/"):
                node = node["files"][component]
            archive.seek(8 + header + int(node["offset"]))
            data = archive.read(node["size"])
            if len(data) != node["size"]:
                raise ValueError("Truncated entry")
            source = data.decode("utf-8")
            report[package] = {
                "sha256": hashlib.sha256(data).hexdigest(),
                "anchors": {anchor: source.count("\n", 0, source.index(anchor)) + 1 for anchor in anchors},
            }
    print(json.dumps({"host_started_by_probe": False, "files": report}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
