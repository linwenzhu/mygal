"""Static proof from selected rc.5 app.asar code, with no app or profile access."""
import hashlib
import json
import struct
import sys

FILES = {
    "dsh-desktop-host/lib/cli.js": ("manageDesktopProfile: true",),
    "dsh-plugin-manager/lib/types/tools.js": ("case 'install_bundle':", "case 'set_bundle':", "case 'remove_bundle':"),
    "dsh-agent/lib/index.js": ('function agentEvents(', '"agent/created"'),
    "dsh-agent-loop/lib/index.js": ('"agent/inbox/claimed"', 'this.inbox.claim(target, position.turn)',
        'await this.loopCtx.tools.resolve(', 'this.session.append("user/message", message',
        'this.dispatch.waterfall("agent/request"', 'action?.kind !== "retry"'),
    "dsh-api-session-controller/lib/index.js": ('const principal = principalOf(this.ctx.invocation)',
        'kind: request.content.length === 0 ? "retry" : "user"', 'rpcId: request.requestId'),
    "dsh-typert-protocol/lib/index.js": ('principal?.kind === "owner" ? void 0 : principal',),
    "dsh-session-query/lib/index.js": ('source: "live"', 'observeSession(sessionId, options = {})'),
    "dsh-tool-subagent/lib/model-selection-settings.js": ('target.append("subagent/model-selection-policy"',),
    "dsh-tools/lib/index.js": ('register(definition, options = {})', 'async resolve(context)',
        'new Set(allow)', 'this.guards.effect('),
    "dsh-subagent/lib/index.js": ('async startActivation(spec)', 'spec.parent.id',
        'const handle = create === void 0', 'const messageId = await this.locks.run'),
    "dsh-subagent-spawn-in-process/lib/index.js": ('inheritsParentContext = false', 'prepareContinuable()'),
    "dsh-llm/lib/index.js": ('adapter.listModels(provider)', '"llm/stream", options'),
}

with open(sys.argv[1], "rb") as archive:
    first, header, serialized, length = struct.unpack("<IIII", archive.read(16))
    if first != 4 or length > serialized or header > 64 * 1024 * 1024:
        raise ValueError("Invalid ASAR header")
    manifest = json.loads(archive.read(length))
    findings = {}
    for path, anchors in FILES.items():
        entry = manifest
        for part in ("dsh/node_modules/@deepseek-ai/" + path).split("/"):
            entry = entry["files"][part]
        archive.seek(8 + header + int(entry["offset"]))
        data = archive.read(entry["size"])
        if len(data) != entry["size"]:
            raise ValueError("Truncated ASAR entry")
        source = data.decode()
        findings[path] = {"sha256": hashlib.sha256(data).hexdigest(),
                          "anchors": {anchor: source.count("\n", 0, source.index(anchor)) + 1 for anchor in anchors}}
print(json.dumps({"host_version": "0.2.2-rc.5", "files": findings}, indent=2))
