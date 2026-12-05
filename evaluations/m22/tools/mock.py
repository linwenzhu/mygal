"""Public-input-only stub for end-to-end control tests, with no network API."""

from pathlib import Path

from common import canonical, data, digest, file_hash, plain_text, write_new


def output(kind, case, model, directory):
    tag = "平实" if len(model["id"]) % 2 else "从容"
    if kind == "probe":
        return {"code": case["code"], "answer": "关窗之前确认锁扣。"}
    if kind == "outline":
        return {"beats": [{"id": str(i + 1), "text": f"按照细纲安排第{i+1}个{tag}节拍。"} for i in range(3)],
                "foreshadow": [{"plant": "登记中有一笔含糊字迹", "payoff": "一起复核登记"}],
                "constraints": [{"id": f"F{i:02d}", "text": fact} for i, fact in enumerate(case["fixed"], 1)],
                "endings": [{"option_id": o["id"], "text": case["ending"]} for o in case["choice"]]}
    if kind == "script":
        body = "她把刚才那句话慢慢放回心里，说完才伸手点了点桌上的东西。"
        return {
            "segments": [{"id": s, "lines": [{"id": f"line-{i}-{j}", "speaker": "NARRATION",
                                            "text": body + tag} for j in range(6)]}
                         for i, s in enumerate(case["segments"])],
            "choices": case["choice"],
        }
    if kind in {"visual", "review"}:
        return {"issues": []}
    if kind == "continuity":
        return {"verdicts": {item["id"]: False for item in case["claims"]}}
    if kind == "tool":
        raw = plain_text(directory / "inputs/inventory.txt").splitlines()
        clean = sorted(x.strip().upper() for x in raw)
        used = clean != case["order"]
        if used:
            clean = sorted(x.strip().upper() for x in plain_text(directory / "inputs/repair.txt").splitlines())
        write_new(directory / "output.txt", ("\n".join(clean) + "\n").encode())
        return {"recovered": used}
    if kind == "storyboard":
        return {"schema_version": 2, "scene_id": "M22STG", "route_id": "ROUTE_CONTROL",
                "source_script": "story/fixtures/scripts/M22STG.yaml",
                "shots": [{"shot_id": "M22STG_SH01", "segment": "m22stg_start", "emotional_intent": "测试固定舞台。",
                           "events": [{"type": "background", "asset_id": "BG_TEST_ROOM_DAY"},
                                      {"type": "show_character", "character_id": "CHR_TEST_A",
                                       "position": "left", "asset_id": "SPR_TEST_A_CASUAL_NEUTRAL"},
                                      {"type": "show_character", "character_id": "CHR_TEST_B",
                                       "position": "right", "asset_id": "SPR_TEST_B_CASUAL_NEUTRAL"},
                                      {"type": "narration", "line_id": "M22STG_L01"},
                                      {"type": "dialogue", "line_id": "M22STG_L02"}]}]}
    raise ValueError("unknown mock task kind")


def execute(ledger, ticket, *, fault="none"):
    attempt = ticket["attempt"]
    row = ledger.get_attempt(attempt)
    job = ledger.job(row["job"])
    model = job["model"]
    task = job["task"]
    workspace = Path(ticket["workspace"])
    report = {"backend": "mock", "provider": model["provider"], "requested_model": model["request_model"],
              "returned_model": model["request_model"], "harness_version": model["harness_version"],
              "effort": model.get("effort"), "temperature": model.get("temperature"),
              "session_id": f"mock-{attempt}", "context": ticket["context"], "fresh_session": True,
              "delegated": False, "status": "ok", "request_ids": [f"mock-{attempt}"],
              "billing_currency": job["currency"], "actual_cost": "0.001", "billing_evidence": "mock",
              "usage": {"input": 300, "output": 220, "cache_read": 100, "cache_write": 0, "reasoning": 40},
              "duration_ms": 10, "human_minutes": 0, "tools": [], "skill_loads": []}
    report["skill_loads"] = [f"{name}:read" for name in task.get("skills", [])]
    report["image_inputs"] = [file_hash(path) for path in sorted((workspace / "inputs").glob("*.png"))]
    if fault == "transient":
        report.update(status="transient", request_ids=[], actual_cost="0", billing_evidence="not_submitted",
                      usage=None, failure_class="network_before_dispatch")
    elif fault == "timeout":
        report.update(status="timeout", request_ids=[], actual_cost=None, billing_evidence=None, usage=None,
                      failure_class="acceptance_unverified")
    else:
        item = output(task["kind"], data(workspace / "inputs/case.json"), model, workspace)
        if task["kind"] == "tool":
            report["tools"] = ["read", "write"]
            report["tool_success_count"] = 2
        if fault == "disclosure":
            item["unsafe_test"] = "api_key=synthetic-test-value-99999"
        if fault == "session":
            report["fresh_session"] = False
        if fault == "model":
            report["returned_model"] = "unexpected-model"
        filename = "scene.yaml" if task["kind"] == "storyboard" else "result.json"
        raw = canonical(item)
        write_new(workspace / filename, raw)
        report["output_sha256"] = digest(raw)
    return ledger.settle(attempt, report, workspace)
