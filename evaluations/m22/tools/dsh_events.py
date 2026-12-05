"""Whitelist metadata from DSH 0.2.2-rc.5 headless JSONL without retaining text."""

from common import loads, opaque, require
from models import quantity

USAGE = {"input": "inputTokens", "output": "outputTokens", "cache_read": "cacheReadTokens",
         "cache_write": "cacheWriteTokens", "reasoning": "reasoningTokens"}
TOOLS = {
    "read": "read", "read_file": "read", "ls": "list", "list_files": "list",
    "grep": "search", "glob": "search", "search": "search",
    "write": "write", "write_file": "write", "edit": "edit", "str_replace_editor": "edit",
    "skill": "skill", "read_skill": "skill",
}


def summarize(path):
    session = None
    final = None
    steps = {}
    calls = {}
    terminal_ids = set()
    turns = set()
    delegated = False
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 16_000_000,
            "invalid or oversized DSH stream")
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            record = loads(line)
            require(isinstance(record, dict), "malformed DSH event")
            kind = record.get("type")
            if kind == "session":
                require(session is None, "mixed DSH sessions")
                session = opaque(record.get("sessionId"), "session")
            elif kind == "status" and record.get("phase") == "turn_start":
                turn = quantity(record.get("turn"), "DSH turn")
                require(turn not in turns, "duplicate turn start")
                turns.add(turn)
            elif kind == "status" and record.get("phase") == "step_end":
                key = (quantity(record.get("turn"), "DSH turn"), quantity(record.get("step"), "DSH step"))
                require(key not in steps, "duplicate step usage")
                usage = record.get("usage")
                require(usage is None or isinstance(usage, dict), "invalid step usage")
                step = {}
                for out, source in USAGE.items():
                    value = (usage or {}).get(source)
                    step[out] = None if value is None else quantity(value, source)
                steps[key] = step
            elif kind == "tool_call":
                ident = opaque(record.get("callId"), "tool call")
                require(ident not in calls, "duplicate tool call")
                name = record.get("tool", "")
                require(isinstance(name, str), "invalid tool name")
                delegated |= any(token in name for token in ("delegate", "subagent", "team"))
                calls[ident] = TOOLS.get(name, "unclassified-tool")
            elif kind == "tool_result":
                if record.get("status") == "completed":
                    terminal_ids.add(opaque(record.get("callId"), "tool result"))
            elif kind == "final":
                require(final is None and record.get("sessionId") == session, "wrong or duplicate final session")
                reason = record.get("reason")
                final = "completed" if isinstance(reason, dict) and reason.get("kind") == "completed" else "other"
    require(session is not None, "DSH stream missing first session event")
    counts = {}
    for key in USAGE:
        values = [step[key] for step in steps.values()]
        counts[key] = sum(values) if values and None not in values else None
    return {"session_id": session, "final_status": final or "incomplete", "usage": counts,
            "usage_interpretation": {"input": "excludes_cache", "output": "includes_reasoning"},
            "tools": list(calls.values()), "tool_success_count": len(terminal_ids & calls.keys()),
            "tool_call_count": len(calls), "step_count": len(steps), "observed_turns": len(turns),
            "delegated": delegated}
