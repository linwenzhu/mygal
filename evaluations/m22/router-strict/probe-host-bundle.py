"""Read selected packaged DSH code for versioned interface evidence. No Host process."""
import hashlib
import json
import struct
import sys

PACKAGES = {
    "dsh-agent/lib/index.js": (),
    "dsh-agent-loop/lib/index.js": (
        "this.loopCtx.llm.stream(request)",
        '"agent/request-error"',
        "this.loopCtx.tools.execute(",
    ),
    "dsh-llm/lib/index.js": (
        "listProviders()",
        "async listModels(provider)",
        "adapter.listModels(provider)",
        '"llm/stream", options',
    ),
    "dsh-session/lib/index.js": ("inheritedEventCount;",),
    "dsh-subagent/lib/index.js": (
        "async startActivation(spec)",
        "spec.parent.id",
        "provider.prepareContinuable",
    ),
    "dsh-subagent/lib/typert.host.js": (
        "startActivation(spec: SubagentActivationSpec)",
    ),
    "dsh-subagent-spawn-in-process/lib/index.js": ("prepareContinuable()",),
    "dsh-tool-subagent/lib/index.js": (
        'key: "subagentModelSelectionPolicy"',
        ".stateOf(session)",
        "ctx.subagents.startActivation({",
        "...request,",
    ),
}


def read_files(path):
    with open(path, "rb") as archive:
        first_size, header_size, header_data_size, json_size = struct.unpack("<IIII", archive.read(16))
        if first_size != 4 or json_size > header_data_size or header_size > 64 * 1024 * 1024:
            raise ValueError("Unexpected ASAR header")
        manifest = json.loads(archive.read(json_size))
        for name, anchors in PACKAGES.items():
            entry = manifest
            for component in ("dsh/node_modules/@deepseek-ai/" + name).split("/"):
                entry = entry["files"][component]
            archive.seek(8 + header_size + int(entry["offset"]))
            data = archive.read(entry["size"])
            if len(data) != entry["size"]:
                raise ValueError("Truncated ASAR entry")
            code = data.decode()
            yield name, {
                "sha256": hashlib.sha256(data).hexdigest(),
                "anchors": {anchor: code.count("\n", 0, code.index(anchor)) + 1 if anchor in code else None
                            for anchor in anchors},
            }


if __name__ == "__main__":
    files = dict(read_files(sys.argv[1]))
    print(json.dumps({"kind": "static-package-inspection", "host_started": False, "files": files}, indent=2))
    if any(line is None for file in files.values() for line in file["anchors"].values()):
        sys.exit(1)
