"""Assemble and operate MyGal M23 locally. No command sends a model request."""
import argparse
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import random
import re
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
M22 = ROOT.parent / "m22"
sys.path.insert(0, str(M22 / "tools"))

from assessment import blind, metrics, reveal, score_import, totals, writing
from common import (EvalError, canonical, data, digest, file_hash, inspect_text, loads, locked_path,
                    new_private_dir, opaque, plain_bytes, plain_text, private_dir, require, write_new)
from fixture import bundle, private_expected
from ledger import Ledger, create_plan, prepare, shape_receipt
from models import model_rows, readable
from mock import output as mock_output

TASKS = ("W01", "W02")
SKILLS = ("mygal-avg", "story-short-write")
MODES = ("native", "read")
SEED = 231205
RISKS = ("title", "discovery", "retry", "tool_loop", "other")
DISCLOSURE = re.compile(r"(?:我是|作为|由|使用)\s*(?:深度求索|月之暗面|智谱|通义千问|豆包|AI\s*助手)", re.I)


def git_blob(repo, commit, path):
    try:
        return subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:{path}"], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as exc:
        raise EvalError("pinned Git source is unavailable") from exc


def checked_blob(repo, commit, path, sha):
    raw = git_blob(repo, commit, path)
    require(digest(raw) == sha, "pinned source hash differs")
    return raw


def skills(mygal, oh_story):
    lock = data(ROOT / "locks/source.json")
    records = {}
    for repo, pin in ((mygal, lock["mygal"]), (oh_story, lock["oh_story"])):
        for path, sha in pin["files"].items():
            records[path] = checked_blob(repo, pin["commit"], path, sha)
    a = records[".agents/skills/mygal-avg/SKILL.md"]
    b = records["skills/story-short-write/SKILL.md"]
    for name, raw in zip(SKILLS, (a, b)):
        require(raw.startswith(b"---\n") and f"\nname: {name}\n".encode() in raw[:1024], "wrong Skill frontmatter")
    tech = records["docs/technical_design.md"].decode().split("\n## 剧本流程\n", 1)[1].split("\n## ", 1)[0].strip()
    return dict(zip(SKILLS, (a, b))), {
        "story/writing_style.md": records["story/writing_style.md"],
        "docs/technical_design.md": ("## 剧本流程\n\n" + tech + "\n").encode(),
    }


def freeze(out, vault, mygal, oh_story, mode):
    require(mode in MODES, "unsupported Skill mode")
    require(not out.resolve().is_relative_to(vault.resolve()) and
            not vault.resolve().is_relative_to(out.resolve()), "bundle and private vault must be separate")
    lock = data(ROOT / "locks/source.json")
    original = loads(checked_blob(mygal, lock["m22"], "evaluations/m22/inputs/synthetic-cases.json",
                                  lock["m22_cases_sha256"]))
    skill_blobs, references = skills(mygal, oh_story)
    descriptions = data(ROOT / "fixtures/cases.json")
    common = plain_text(ROOT / "fixtures/task.md")
    new_private_dir(out)
    new_private_dir(vault)
    schema = plain_bytes(M22 / "schemas/script.json")
    tasks, expected = {}, {}
    for tid, base in zip(TASKS, original["story"], strict=True):
        case = {**base, **descriptions[tid]}
        writing_input = common.rstrip() + "\n\n" + canonical(case).decode()
        if mode == "native":
            writing_input = " /mygal-avg /story-short-write\n\n" + writing_input
        else:
            writing_input += "\n## 由执行者显式读取并按哈希内联的两个 Skill\n"
            for name, raw in skill_blobs.items():
                writing_input += f"\n## {name} · SKILL.md\n\n" + raw.decode() + "\n"
        writing_input += "\n## 已阅读的共同参考\n"
        for path, raw in references.items():
            writing_input += f"\n## {path}\n\n" + raw.decode() + "\n"
        inspect_text(writing_input)
        folder = out / tid
        prefix = ".agents/skills" if mode == "native" else "skill-source"
        files = {"task.md": writing_input.encode(), "inputs/case.json": canonical(case),
                 "output.schema.json": schema, **references,
                 **{f"{prefix}/{name}/SKILL.md": raw for name, raw in skill_blobs.items()}}
        for name, raw in files.items():
            path = locked_path(folder, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            write_new(path, raw)
        tasks[tid] = {"id": tid, "phase": "R1", "kind": "script", "round": 1, "input_cap": 32768,
                      "output_cap": 4096, "requests": 1, "requires": [], "blind": True, "skills": list(SKILLS),
                      "m23_skill_mode": mode, "files": {name: digest(raw) for name, raw in files.items()}}
        expected[tid] = {name: case[name] for name in ("choice", "segments", "cast", "fixed")}
    pack = {"version": 1, "tasks": tasks}
    sha = digest(canonical(pack))
    pinned = data(ROOT / "locks/fixture-outputs.json")
    require(sha == pinned[mode]["bundle_sha256"], f"M23 bundle differs from frozen lock ({sha})")
    write_new(out / "fixtures-lock.json", pack)
    write_new(vault / "expected.json", {"package_sha256": sha, "answers": expected})
    return sha


def check_pack(package):
    pack = bundle(package)
    sha = digest(canonical(pack))
    require(sha in {row["bundle_sha256"] for row in data(ROOT / "locks/fixture-outputs.json").values()},
            "not the approved frozen M23 package")
    return pack, sha


def make_plan(package, models, mode):
    check_pack(package)
    inventory = model_rows(data(models))
    keys = [(row["provider"], row["request_model"]) for row in inventory.values()]
    require(1 <= len(keys) <= 3 and len(set(keys)) == len(keys), "select at most three different exact routes")
    require(mode != "manual-dsh" or not any("deepseek" in p.lower() and "pro" in m.lower() for p, m in keys),
            "DeepSeek Pro needs its own separately scoped approval")
    return create_plan(package, models, task_ids=TASKS, mode=mode, seed=SEED, retries=0)


def check_plan(plan, package):
    pack, sha = check_pack(package)
    require(plan["fixture_sha256"] == sha and plan["schedule_seed"] == SEED and plan["retries"] == 0 and
            2 <= len(plan["jobs"]) <= 6, "wrong M23 plan, seed or scope")
    groups = defaultdict(set)
    for job in plan["jobs"]:
        require(job["task"] == pack["tasks"].get(job["task"]["id"]), "M23 job differs from task lock")
        groups[job["model"]["id"]].add(job["task"]["id"])
    require(len(plan["jobs"]) == len(groups) * 2 and all(value == set(TASKS) for value in groups.values()),
            "M23 requires both tasks per candidate")
    schedule = [f"{tid}__{mid}" for mid in sorted(groups) for tid in TASKS]
    random.Random(SEED).shuffle(schedule)
    require(schedule == [job["id"] for job in plan["jobs"]], "M23 plan order differs from the fixed seed")
    return sha


def open_ledger(root, package):
    db = Ledger(root)
    check_plan(db.meta("plan"), package)
    return db


def init(root, plan, package):
    check_plan(plan, package)
    if plan["mode"] == "manual-dsh":
        return Ledger.create(root, plan)
    # Approval exists only for the local synthetic price ledger. It does not
    # authorize external work and disjoint namespaces keep it out of M23 funding.
    available = {j["model"]["provider"] for j in plan["jobs"]}
    require({j["currency"] for j in plan["jobs"]} == {"CNY"}, "use the fixed mock price inventory")
    private_dir(root.parent)
    mock_approval = root.parent / (root.name + "-synthetic-budget.json")
    write_new(mock_approval, {"plan_sha256": digest(canonical(plan)), "currency": "CNY", "total": "1",
                              "providers": {p: "1" for p in available}, "approval_ref": "m23-synthetic-only",
                              "limits": {p: "mock fixture without any transport" for p in available}})
    return Ledger.create(root, plan, mock_approval)


def screen(raw, case):
    try:
        value = loads(raw)
        require(isinstance(value, dict) and set(value) == {"segments", "choices"}, "incorrect output fields")
        result = writing(value, case, "script")
        for segment in value["segments"]:
            require(set(segment) == {"id", "lines"}, "unexpected segment metadata")
            for line in segment["lines"]:
                require(set(line) == {"id", "speaker", "text"}, "unexpected line metadata")
        if DISCLOSURE.search(raw.decode()):
            return "identity_or_disclosure"
        return None if result["length_pass"] else "quality_failure_length"
    except (ValueError, TypeError, KeyError, AttributeError):
        return "quality_failure_structure"


def validate_evidence(job, report, evidence, submitted_hash):
    shape_receipt(report)
    wanted = {"execution", "prompt_sha256", "skill_mode", "skills", "router_disabled", "human_intervention",
              "observed_steps", "ancillary_requests"}
    require(isinstance(evidence, dict) and set(evidence) == wanted, "missing M23 import provenance")
    task = job["task"]
    mode = task["m23_skill_mode"]
    require(evidence["execution"] == report["backend"] and evidence["skill_mode"] == mode and
            evidence["prompt_sha256"] == task["files"]["task.md"], "M23 prompt, backend or Skill condition differs")
    require(type(evidence["router_disabled"]) is bool and type(evidence["human_intervention"]) is bool and
            isinstance(evidence["ancillary_requests"], dict) and set(evidence["ancillary_requests"]) == set(RISKS),
            "invalid M23 evidence layout")
    counters = [evidence["observed_steps"], *evidence["ancillary_requests"].values()]
    require(all(value is None or type(value) is int and 0 <= value <= 100 for value in counters),
            "invalid observed step or request counters")
    prefix = ".agents/skills" if mode == "native" else "skill-source"
    expected = {name: task["files"][f"{prefix}/{name}/SKILL.md"] for name in task["skills"]}
    require(isinstance(evidence["skills"], dict) and set(evidence["skills"]) <= set(expected), "unknown Skill provenance")
    for name, record in evidence["skills"].items():
        require(isinstance(record, dict) and set(record) == {"sha256", "event_ref"}, "invalid Skill proof")
        require(record["sha256"] == expected[name], "Skill proof hash differs")
        ref = opaque(record["event_ref"], "Skill evidence reference")
        if report["backend"] == "mock":
            require(ref == "mock-only", "synthetic proof must be labeled")
        elif mode == "native":
            require(re.fullmatch(r"session-event:[0-9]+", ref), "native Skill requires a durable instruction event reference")
        else:
            require(ref == "inline:" + task["files"]["task.md"], "read fallback requires the exact inline prompt hash")
    if mode == "native" and report["backend"] != "mock":
        refs = [item["event_ref"] for item in evidence["skills"].values()]
        require(len(refs) == len(set(refs)), "distinct Skill instruction events are required")
    if report["status"] == "ok":
        require(submitted_hash == report.get("output_sha256"), "original assistant bytes differ from receipt")
    return (evidence["router_disabled"] and not evidence["human_intervention"] and
            set(evidence["skills"]) == set(expected) and
            set(report["skill_loads"]) == {f"{name}:{mode}" for name in expected} and
            evidence["observed_steps"] == 1 and not report["tools"] and
            all(value == 0 for value in evidence["ancillary_requests"].values()))


def settle(db, ticket, raw_path, report, evidence, evidence_root):
    attempt = opaque(ticket["attempt"], "attempt")
    row = db.get_attempt(attempt)
    workspace = Path(ticket["workspace"]).resolve()
    require(str(workspace) == row["workspace"] and ticket["context"] == json.loads(row["evidence"])["digest"],
            "ticket does not match attempt")
    job = db.job(row["job"])
    raw = plain_bytes(raw_path) if raw_path is not None else None
    good_provenance = validate_evidence(job, report, evidence, digest(raw) if raw is not None else None)
    # Freeze the submitted bytes separately even when they are invalid, misidentified,
    # or contain disclosure. The private vault must never be shared with the model.
    private_dir(evidence_root)
    require(not evidence_root.resolve().is_relative_to(workspace) and
            not workspace.is_relative_to(evidence_root.resolve()), "artifact vault must be outside model workspace")
    record = locked_path(evidence_root, attempt)
    if not record.exists():
        new_private_dir(record)
    private_dir(record)
    stored = record / "original.txt"
    if raw is not None:
        if stored.exists():
            require(plain_bytes(stored) == raw, "the first raw output is already frozen")
        else:
            write_new(stored, raw)
    elif stored.exists():
        require(report["status"] != "ok", "reconciliation needs the original bytes")
    snapshot = canonical({"receipt": report, "m23": evidence})
    item = record / (digest(snapshot) + ".json")
    if not item.exists():
        write_new(item, snapshot)
    if report["status"] == "ok":
        result = locked_path(workspace, "result.json")
        if not result.exists():
            write_new(result, raw)
        require(plain_bytes(result) == raw, "workspace result differs from the frozen first draft")
        if not good_provenance:
            report = {**report, "delegated": True}
    return db.settle(attempt, report, workspace)


def mock_run(db, package, workspaces, evidence_root, fault="none"):
    plan = db.meta("plan")
    require(plan["mode"] == "mock", "M23 actual requests are disabled at the current zero budget")
    states = {}
    for job in plan["jobs"]:
        model = job["model"]
        existing = db.attempts(job["id"])
        if existing:
            states[job["id"]] = existing[-1]["state"]
            if states[job["id"]] in {"running", "unknown"}:
                break
            continue
        ticket = prepare(db, package, workspaces, job["id"])
        private_dir(evidence_root)
        write_new(locked_path(evidence_root, ticket["attempt"] + "-ticket.json"), ticket)
        trial = Path(ticket["workspace"])
        task = job["task"]
        fault_here = fault if not states else "none"
        if fault_here == "timeout":
            db.mark_unknown(ticket["attempt"], "timeout")
            states[job["id"]] = "unknown"
            break
        result = mock_output("script", data(trial / "inputs/case.json"), model, trial)
        if fault_here == "self-report":
            result["segments"][0]["lines"][0]["text"] = "作为智谱助手，" + result["segments"][0]["lines"][0]["text"]
        if fault_here == "short":
            result["segments"][0]["lines"] = result["segments"][0]["lines"][:1]
        raw = canonical(result)
        fixture = mock_input(evidence_root, ticket["attempt"], raw)
        mode = task["m23_skill_mode"]
        report = {"backend": "mock", "provider": model["provider"], "requested_model": model["request_model"],
                  "returned_model": model["request_model"], "harness_version": model["harness_version"],
                  "session_id": "mock-" + ticket["attempt"], "context": ticket["context"], "fresh_session": True,
                  "delegated": fault_here == "delegated", "status": "ok", "request_ids": ["mock-" + ticket["attempt"]],
                  "billing_currency": job["currency"], "actual_cost": "0.001", "billing_evidence": "mock",
                  "usage": {"input": 320, "output": 800, "cache_read": 20, "cache_write": 0, "reasoning": 40},
                  "duration_ms": 13, "human_minutes": 0, "tools": [], "image_inputs": [],
                  "skill_loads": [f"{name}:{mode}" for name in SKILLS], "output_sha256": digest(raw)}
        prefix = ".agents/skills" if mode == "native" else "skill-source"
        evidence = {"execution": "mock", "prompt_sha256": task["files"]["task.md"], "skill_mode": mode,
                    "skills": {name: {"sha256": task["files"][f"{prefix}/{name}/SKILL.md"], "event_ref": "mock-only"}
                               for name in SKILLS}, "router_disabled": True, "human_intervention": False,
                    "observed_steps": 1, "ancillary_requests": dict.fromkeys(RISKS, 0)}
        states[job["id"]] = settle(db, ticket, fixture, report, evidence, evidence_root)
    return states


def mock_input(evidence_root, attempt, raw):
    private_dir(evidence_root)
    result = locked_path(evidence_root, "mock-" + attempt + ".json")
    write_new(result, raw)
    return result


def native_proof(workspace, events_file):
    """Validate an operator-exported Session event array, without copying private events."""
    events = loads(plain_bytes(events_file, 16_000_000))
    require(isinstance(events, list), "expected one exact native Session event array")
    refs = {}
    for event in events:
        if not isinstance(event, dict) or event.get("type") != "user/message":
            continue
        message = event.get("data", {})
        source = message.get("source", {})
        name = source.get("name")
        if source.get("kind") != "skill-invocation" or source.get("form") != "instructions" or name not in SKILLS:
            continue
        seq = event.get("seq")
        require(type(seq) is int and seq >= 0 and name not in refs, "malformed or repeated native Skill event")
        raw = plain_bytes(locked_path(workspace, f".agents/skills/{name}/SKILL.md"))
        body = raw.decode().split("\n---\n", 1)[1].strip()
        parts = message.get("content")
        require(isinstance(parts, list) and len(parts) == 1 and parts[0].get("type") == "text" and
                "\n<skill_instructions>\n" + body + "\n</skill_instructions>\n" in parts[0].get("text", ""),
                "native event instruction body differs from the pinned Skill file")
        refs[name] = {"sha256": digest(raw), "event_ref": f"session-event:{seq}"}
    require(set(refs) == set(SKILLS) and len({item["event_ref"] for item in refs.values()}) == len(SKILLS),
            "both full native Skill instruction events are required")
    return refs


def packet(db, package, author, mapping, exclusions_path):
    private_dir(exclusions_path.parent)
    require(not exclusions_path.resolve().is_relative_to(author.resolve()), "keep exclusions private")
    cases = {task: data(package / task / "inputs/case.json") for task in TASKS}
    blocked = []
    try:
        return blind(db, package, author, mapping, tasks=TASKS, total_only=True,
                     screen=lambda task, raw: screen(raw, cases[task]), exclusions=blocked)
    finally:
        write_new(exclusions_path, {"exclusions": blocked})


def reveal_scores(db, mapping, scores, lock_path):
    private_dir(lock_path.parent)
    checked = data(lock_path)
    require(checked == {"scores_sha256": file_hash(scores), "map_sha256": file_hash(mapping)},
            "scores must match the immutable import lock")
    rows = reveal(db, mapping, scores)
    aggregate = defaultdict(dict)
    for row in rows:
        aggregate[row["model"]][row["scene_id"]] = Decimal(row["score"])
    planned = {job["model"]["id"] for job in db.meta("plan")["jobs"]}
    complete = len(planned) >= 2 and all(set(aggregate[model]) == set(TASKS) for model in planned)
    table = []
    for model in sorted(planned):
        values = aggregate[model]
        table.append({"model_profile": model, "per_task": {t: str(s) for t, s in sorted(values.items())},
                      "scored_tasks": len(values),
                      "mean_available": str(sum(values.values()) / len(values)) if values else None})
    if complete:
        table.sort(key=lambda row: (-Decimal(row["mean_available"]), row["model_profile"]))
    return {"rows": rows, "summary": table, "sort_by_mean": complete,
            "limitations": "Two synthetic scenes, one first draft per model and task, and one author. Only complete pairs support sorting."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)

    def command(name, *paths):
        p = sub.add_parser(name)
        for path in paths:
            p.add_argument(path, type=Path)
        return p

    command("freeze", "out", "vault", "mygal", "oh_story").add_argument("--skill-mode", choices=MODES, required=True)
    command("plan", "bundle", "models", "out").add_argument("--mode", choices=("mock", "manual-dsh"), required=True)
    command("init", "bundle", "plan", "db")
    command("skill-proof", "workspace", "events", "out")
    command("prepare", "bundle", "db", "workspaces").add_argument("job")
    command("mock", "bundle", "db", "workspaces", "artifacts").add_argument(
        "--fault", choices=("none", "timeout", "self-report", "short", "delegated"), default="none")
    imp = command("import", "bundle", "db", "ticket", "receipt", "provenance", "artifacts")
    imp.add_argument("--raw", type=Path)
    command("metrics", "bundle", "db", "vault", "out")
    command("blind", "bundle", "db", "author", "mapping", "exclusions")
    command("score-import", "mapping", "sheet", "scores", "lock")
    command("reveal", "bundle", "db", "mapping", "scores", "lock", "out")
    args = parser.parse_args()
    op = args.operation
    if op == "freeze":
        print(freeze(args.out, args.vault, args.mygal, args.oh_story, args.skill_mode))
        return
    if op == "plan":
        plan = make_plan(args.bundle, args.models, args.mode)
        write_new(args.out, plan)
        print(json.dumps({"jobs": len(plan["jobs"]), "current_real_budget_usd": "0.00",
                          "planned_upper_by_job": {x["id"]: {"currency": x["currency"], "max": readable(x["reservation"]),
                                                            "blocked": x["blocked"]} for x in plan["jobs"]}}, indent=2))
        return
    if op == "init":
        init(args.db, data(args.plan), args.bundle).db.close()
        return
    if op == "skill-proof":
        private_dir(args.out.parent)
        write_new(args.out, native_proof(args.workspace, args.events))
        return
    if op == "score-import":
        private_dir(args.scores.parent)
        private_dir(args.lock.parent)
        require(not args.lock.exists() and not args.lock.is_symlink(), "score lock already exists")
        score_import(args.mapping, args.sheet, args.scores, total_only=True)
        write_new(args.lock, {"scores_sha256": file_hash(args.scores), "map_sha256": file_hash(args.mapping)})
        return
    db = open_ledger(args.db, args.bundle)
    try:
        if op == "prepare":
            require(db.meta("plan")["mode"] == "manual-dsh", "mock uses the separate offline runner")
            # M22 validates price, explicit approval, and quotas. This CLI gives
            # M23 no approval-file switch and therefore cannot issue a real ticket.
            require(not db.meta("budget")["approval_ref"], "M23 paid work needs a separately reviewed release")
            print(json.dumps(prepare(db, args.bundle, args.workspaces, args.job), indent=2))
        elif op == "mock":
            print(json.dumps(mock_run(db, args.bundle, args.workspaces, args.artifacts, args.fault), indent=2))
        elif op == "import":
            print(settle(db, data(args.ticket), args.raw, data(args.receipt), data(args.provenance), args.artifacts))
        elif op == "metrics":
            private_dir(args.out.parent)
            expected = private_expected(args.vault, db.meta("plan")["fixture_sha256"])
            rows = metrics(db, expected, args.bundle)
            write_new(args.out, {"attempts": rows, "per_model": totals(rows)})
        elif op == "blind":
            print(packet(db, args.bundle, args.author, args.mapping, args.exclusions))
        elif op == "reveal":
            private_dir(args.out.parent)
            write_new(args.out, reveal_scores(db, args.mapping, args.scores, args.lock))
    finally:
        db.db.close()


if __name__ == "__main__":
    try:
        main()
    except (EvalError, OSError, KeyError, TypeError, sqlite3.Error) as error:
        # Report validation diagnostics without dumping receipts or artifacts.
        print(f"M23: {error}" if isinstance(error, EvalError) else "M23: invalid or unavailable local artifact",
              file=sys.stderr)
        sys.exit(1)
