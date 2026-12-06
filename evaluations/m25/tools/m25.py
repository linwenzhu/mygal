"""Run M25 stages locally with immutable artifacts. Generates no model requests."""
import argparse
import json
from pathlib import Path
import secrets
import subprocess
import sys

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]
sys.path[:0] = [str(REPO / "evaluations" / module / "tools") for module in ("m24", "m21")]

from freeze import (SOURCE, checked, check_sdk, check_tools, digest, git_blob, immutable_file,
                    input_lock, jail, json_bytes, model_files, put, require, runtime_export, script_graph)
from m24 import evaluate, player, private_target, lock_scores, inspect_yaml, TOKEN
from shared_repair import repair_once, JOIN
from skill_inputs import LOCK, skill_bytes
from story_gate import contaminate, dump, lines, load, review_report, revision, revision_facts, score_review

CHAINS = ("S", "M")
PHASES = ("review", "revision", "board")
ERRORS = (ValueError, KeyError, TypeError, RecursionError, yaml.YAMLError)
TASKS = {"review": "独立审查共同初稿。返回 review.json。",
         "revision": "按随附的单份问题单执行一次修订。返回 revised.yaml。",
         "board": "将已冻结终稿转换为完整 V2 分镜。返回 scene.yaml。"}


def read_json(path):
    return json.loads(immutable_file(path))


def root_dir(path, *, new=False):
    return jail(private_target(path), new=new)


def record(path, value):
    put(path, json_bytes(value))


def open_stage(vault, chain, phase):
    path = vault / chain / phase
    receipt = read_json(path / "report.json")
    require(receipt["status"] == "accepted", f"{phase} is not accepted")
    checked(immutable_file(path / "raw"), receipt["raw_sha256"], "stored first response")
    if phase == "revision":
        checked(immutable_file(path / "frozen.yaml"), receipt["raw_sha256"], "frozen final script")
    return path


def init(path, mode, *, control_seed=None):
    check_tools(REPO)
    root = root_dir(path, new=True)
    vault = jail(root / "vault", new=True)
    jail(root / "workspaces", new=True)
    for chain in CHAINS:
        jail(vault / chain, new=True)
    source = git_blob(REPO, "runtime", SOURCE)
    variant, truth = contaminate(load(source), secrets.randbits(128) if control_seed is None else control_seed)
    put(vault / "original-baseline.yaml", source)
    put(vault / "common-draft.yaml", dump(variant))
    record(vault / "truth.json", truth)
    names = {chain: {phase: f"stage-{secrets.token_hex(8)}" for phase in PHASES} for chain in CHAINS}
    record(vault / "config.json", {"skill_mode": mode, "original_sha256": digest(source),
           "shared_sha256": digest(dump(variant)), "workspaces": names, "live_model_requests": 0})
    return root


def setup_workspace(root, chain, phase, oh):
    vault = root / "vault"
    config = read_json(vault / "config.json")
    mode = config["skill_mode"]
    model = model_files(REPO, "read")
    content, skill_prompt = skill_bytes(REPO, oh, phase, mode)
    content["characters.md"] = model["story/characters.md"]
    for name in ("facts.md", "roles.md"):
        content[name] = checked((HERE / "fixtures" / name).read_bytes(), LOCK["contract"][name], name)
    task = ("# 《闭馆前》\n\n" + TASKS[phase] + "\n\n先读 facts.md、characters.md、roles.md 与当前阶段固定参考。"
            "本工作区仅含当前任务的材料。按 roles.md 里当前阶段的格式返回内容。\n").encode()
    if phase == "board":
        revised = open_stage(vault, chain, "revision") / "frozen.yaml"
        content[SOURCE] = revised.read_bytes()
        content["SC001-routes.json"] = json_bytes(script_graph(content[SOURCE], require_frozen_ids=False))
        for key in ("storyboard/schema/capabilities.yaml", "storyboard/schema/README.md",
                    "assets/registry.json", "assets/stage.md", "stage-geometry.json"):
            content[key] = model[key]
        task += ("\n终稿位于 " + SOURCE + "。按输入的真实 ID 与分支编译。只用注册素材。\n").encode()
    else:
        content["scene.yaml"] = checked(immutable_file(vault / "common-draft.yaml"),
                                        config["shared_sha256"], "frozen common draft")
    if phase == "revision":
        report = open_stage(vault, chain, "review") / "raw"
        content["review.json"] = report.read_bytes()
        guidance = checked((HERE / "fixtures/revision-extra.md").read_bytes(),
                           LOCK["contract"]["revision-extra.md"], "revision-extra.md")
        content["revision-extra.md"] = guidance
        task += b"\n" + guidance
    content["task.md"] = (skill_prompt + task if mode == "native" else
                          task + b"\n\n" + content["roles.md"] + skill_prompt)
    workspaces = root / "workspaces"
    destination = jail(workspaces / config["workspaces"][chain][phase], new=True)
    for name, data in content.items():
        put(destination / name, data)
    record(destination / "input-lock.json", input_lock(content, mode))
    return destination


def ingest(root, chain, phase, first, usage=None):
    vault = root / "vault"
    config = read_json(vault / "config.json")
    workspace = root / "workspaces" / config["workspaces"][chain][phase]
    lock = read_json(workspace / "input-lock.json")
    require(lock["skill_mode"] == config["skill_mode"], "workspace mode changed")
    require(set(lock["files"]) == {p.relative_to(workspace).as_posix() for p in workspace.rglob("*")
                                   if p.is_file()} - {"input-lock.json"}, "workspace files changed")
    for name, expected in lock["files"].items():
        checked(immutable_file(workspace / name), expected, name)
    require(lock["sha256"] == digest(json_bytes(lock["files"])), "workspace aggregate hash changed")
    raw = immutable_file(first)
    destination = jail(vault / chain / phase, new=True)
    original = destination / "raw"
    put(original, raw)
    if usage is not None:
        put(destination / "usage.json", immutable_file(usage))
    result = {"status": "accepted", "raw_sha256": digest(raw), "input": lock["sha256"],
              "prompt": lock["files"]["task.md"], "usage": "recorded" if usage else "unknown"}
    try:
        require(not TOKEN.search(raw.decode()), "possible credential in submitted text")
        base = load(checked(immutable_file(vault / "common-draft.yaml"), config["shared_sha256"], "frozen common draft"))
        if phase == "review":
            review_report(json.loads(raw), base)
        elif phase == "revision":
            reviews = open_stage(vault, chain, "review")
            review = read_json(reviews / "raw")
            revised = load(raw)
            result.update(revision(base, revised, review))
            truth = read_json(vault / "truth.json")
            decisions = read_json(reviews / "adjudication.json") if (reviews / "adjudication.json").is_file() else {}
            result["facts"] = revision_facts(revised, review, result, truth, decisions)
            put(destination / "frozen.yaml", raw)
        else:
            inspect_yaml(raw)
    except ERRORS as error:
        result.update(status="blocked", diagnostic=str(error))
    record(destination / "report.json", result)
    return result


def adjudicate(root, chain, decisions_path):
    vault = root / "vault"
    review = open_stage(vault, chain, "review")
    decisions = read_json(decisions_path)
    result = score_review(read_json(review / "raw"), read_json(vault / "truth.json"), decisions)
    record(review / "adjudication.json", decisions)
    record(review / "metrics.json", result)
    return result


def check_fact_signoff(signoff, facts):
    require(isinstance(signoff, dict) and signoff.keys() == {"status", "evidence", "issues"}
            and signoff["status"] in ("confirmed", "partial", "blocked")
            and isinstance(signoff["evidence"], str) and signoff["evidence"].strip()
            and isinstance(signoff["issues"], list) and all(isinstance(row, dict) and
                row.keys() == {"line_id", "status", "notes"} and row["status"] in
                ("fixed", "open", "new", "unverified", "style") for row in signoff["issues"]),
            "record fact-check status, evidence and line-level issues")
    unresolved = "untouched" in facts["known_defects"].values() or any(
        issue["status"] in ("new", "open", "unverified") for issue in signoff["issues"])
    require(signoff["status"] != "confirmed" or not unresolved, "confirmed sign-off cannot contain unresolved facts")
    return signoff


def confirm_facts(root, chain, path):
    review = open_stage(root / "vault", chain, "revision")
    signoff = check_fact_signoff(read_json(path), read_json(review / "report.json")["facts"])
    record(review / "fact-check.json", signoff)
    return signoff


def result_status(report):
    if any(issue["responsibility"] == "shared_tool_or_environment" for issue in report["issues"]):
        return "native_partial"
    return report["status"]


def validate_board(root, chain, sdk, *, allow_repair=False):
    check_sdk(sdk)
    vault = root / "vault"
    revised = open_stage(vault, chain, "revision")
    board = open_stage(vault, chain, "board")
    facts = read_json(revised / "fact-check.json")
    require(facts["status"] in ("confirmed", "partial"), "revision facts blocked")
    job = jail(vault / chain / "playtest", new=True)
    runtime = runtime_export(REPO, job / "runtime")
    frozen = (revised / "frozen.yaml").read_bytes()
    source = runtime / SOURCE
    source.write_bytes(frozen)
    graph = script_graph(frozen, require_frozen_ids=False)
    count = read_json(revised / "report.json")["strict_count"]
    original = board / "raw"
    initial = jail(job / "first", new=True)
    report, _ = evaluate(runtime, source, original, initial, sdk, graph, expected_count=count)
    state = {"original": result_status(report), "playable_attempt": "first" if report["status"] == "playable" else None,
             "repair_operations": 0, "fact_review": facts["status"], "frozen_source_sha256": digest(frozen)}
    if allow_repair and report["status"] == "blocked" and any(JOIN in x["detail"] for x in report["issues"]):
        repair = jail(job / "repair", new=True)
        try:
            repaired = repair_once(runtime, source, original, repair)
        except ERRORS as error:
            state["repair_refused"] = str(error)
        else:
            state["repair_operations"] = 1
            final = jail(job / "repaired", new=True)
            report, _ = evaluate(runtime, source, repaired, final, sdk, graph, expected_count=count)
            state["repaired"] = result_status(report)
            if report["status"] == "playable":
                state["playable_attempt"] = "repaired"
    record(job / "summary.json", state)
    return state


def latest_native(job):
    reports = sorted(job.glob("retry-*/summary.json"))
    if reports:
        return reports[-1]
    return job / "summary.json"


def retry_native(root, chain, sdk):
    check_sdk(sdk)
    vault = root / "vault"
    board = open_stage(vault, chain, "board")
    revised = open_stage(vault, chain, "revision")
    job = jail(vault / chain / "playtest")
    previous = latest_native(job)
    state = read_json(previous) if previous.is_file() else {}
    attempt_status = state.get("repaired", state.get("original"))
    require(attempt_status in ("native_partial", None), "only incomplete native proof can be replayed")
    number = 1 + len(list(job.glob("retry-*")))
    retry = jail(job / f"retry-{number:04}", new=True)
    runtime = runtime_export(REPO, retry / "runtime")
    source = runtime / SOURCE
    frozen = immutable_file(revised / "frozen.yaml")
    source.write_bytes(frozen)
    graph = script_graph(frozen, require_frozen_ids=False)
    repaired = job / "repair/repaired.yaml"
    if repaired.is_file():
        repair = read_json(job / "repair/repair.json")
        checked(immutable_file(repaired), repair["repaired_sha256"], "existing deterministic repair")
        checked(frozen, repair["source_sha256"], "frozen revised script")
        receipt, original = "repaired", repaired
    else:
        receipt, original = "original", board / "raw"
    target = jail(retry / "replay", new=True)
    count = read_json(revised / "report.json")["strict_count"]
    report, _ = evaluate(runtime, source, original, target, sdk, graph, expected_count=count)
    current = state | {receipt: result_status(report), "repair_operations": int(receipt == "repaired"),
                       "replay": retry.name, "playable_attempt": f"{retry.name}/replay"
                       if report["status"] == "playable" else None}
    record(retry / "summary.json", current)
    return current


def plain_story(raw):
    scene = load(raw)
    tags = {"sc001_intro": "开场", "sc001_stay": "留下来", "sc001_return": "先归还", "sc001_end": "共同结尾"}
    cast = {"CHR_TEST_A": "林遥", "CHR_TEST_B": "周宁"}
    output = [scene["title"], ""]
    for segment in scene["segments"]:
        output += [tags[segment["label"]], ""]
        for line in segment["lines"]:
            if line["type"] == "choice":
                output.extend("　选项 " + option["text"] for option in line["options"])
            else:
                label = cast.get(line.get("character_id"))
                output.append((label + "：" if label else "") + line["text"])
        output.append("")
    return ("\n".join(output) + "\n").encode()


def packet(root, sdk):
    check_sdk(sdk)
    vault = root / "vault"
    require(not (root / "author").exists(), "author packet already exists")
    order = list(CHAINS)
    secrets.SystemRandom().shuffle(order)
    mapping, readings, projects = {}, {}, {}
    for slot, chain in zip("AB", order, strict=True):
        base = vault / chain
        stage = base / "revision/report.json"
        if stage.exists() and read_json(stage)["status"] == "accepted":
            readings[slot] = (open_stage(vault, chain, "revision") / "frozen.yaml").read_bytes()
        summary = latest_native(base / "playtest")
        if summary.is_file() and (attempt := read_json(summary)["playable_attempt"]):
            projects[slot] = base / "playtest" / attempt / "build/project"
        mapping[slot] = chain
    author = root / "author"
    graph = script_graph((vault / "common-draft.yaml").read_bytes(), require_frozen_ids=False)
    player(author, sdk, projects, {slot: "prepared" for slot in mapping}, graph)
    descriptions = ["# 《闭馆前》匿名对照", "", "可先阅读终稿，再打开同编号的试玩入口。"]
    for slot in sorted(mapping):
        if slot in readings:
            put(author / f"阅读-{slot}.txt", plain_story(readings[slot]))
            descriptions.append(f"- {slot} 可阅读。")
        else:
            descriptions.append(f"- {slot} 暂无可交付终稿。")
    descriptions += ["", "试玩和评分按「开始试玩.md」。只填写可完整体验的编号。"]
    put(author / "阅读指南.md", ("\n".join(descriptions) + "\n").encode())
    record(vault / "anonymous-map.json", mapping)
    return {"available_playtests": sorted(projects), "available_readings": sorted(readings)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "workspace", "ingest", "adjudicate", "facts", "validate", "retry-native", "packet", "lock-scores"):
        sub = modes.add_parser(name)
        sub.add_argument("--root", type=Path, required=True)
        if name not in ("init", "packet", "lock-scores"):
            sub.add_argument("--chain", choices=CHAINS, required=True)
        if name in ("workspace", "ingest"):
            sub.add_argument("--phase", choices=PHASES, required=True)
        if name in ("adjudicate", "facts", "ingest", "lock-scores"):
            sub.add_argument("--file", type=Path, required=True)
        if name in ("validate", "retry-native", "packet"):
            sub.add_argument("--sdk", type=Path, required=True)
        if name == "validate":
            sub.add_argument("--allow-repair", action="store_true")
        if name == "workspace":
            sub.add_argument("--oh", type=Path)
        if name == "init":
            sub.add_argument("--skill-mode", required=True, choices=("read", "native"))
        if name == "ingest":
            sub.add_argument("--usage", type=Path)
    args = parser.parse_args()
    if args.command == "init":
        print(init(args.root, args.skill_mode))
        return 0
    root = root_dir(args.root)
    if args.command == "lock-scores":
        lock_scores(root / "author", args.file, root / "vault/locked-scores.json")
        return 0
    if args.command == "workspace":
        print(setup_workspace(root, args.chain, args.phase, args.oh))
        return 0
    if args.command == "ingest":
        result = ingest(root, args.chain, args.phase, args.file, args.usage)
    elif args.command == "adjudicate":
        result = adjudicate(root, args.chain, args.file)
    elif args.command == "facts":
        result = confirm_facts(root, args.chain, args.file)
    elif args.command == "validate":
        result = validate_board(root, args.chain, args.sdk.resolve(), allow_repair=args.allow_repair)
    elif args.command == "retry-native":
        result = retry_native(root, args.chain, args.sdk.resolve())
    else:
        result = packet(root, args.sdk.resolve())
    print(json_bytes(result).decode(), end="")
    if args.command in ("validate", "retry-native"):
        return int(not result["playable_attempt"])
    return int(result.get("status") == "blocked")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (*ERRORS, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(f"M25: {error}")
