"""Freeze one SC001 task and build isolated anonymous Ren'Py playtests."""
import argparse
import csv
import json
from pathlib import Path
import re
import secrets
import shlex
import shutil
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
M21 = ROOT.parent / "m21"
sys.path.insert(0, str(M21 / "tools"))

from compiler import Compiler
import m21
from freeze import (LOCK, REFERENCE, SOURCE, check_sdk, check_tools, digest, git_blob,
                    immutable_file, input_lock, jail, json_bytes, model_files,
                    prepare, put, require, runtime_export, script_graph)
from replay import run

TOKEN = re.compile(r"(?i)(?:api[_ -]?key\s*[:=]|Bearer\s+[^\s]+|(?:sk|ghp)[-_][a-z0-9_-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")


class StrictYaml(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key, value in node.value:
            text = self.construct_object(key, deep=deep)
            require(isinstance(text, str) and text not in result, "all YAML mapping keys must be unique strings")
            result[text] = self.construct_object(value, deep=deep)
        return result


def inspect_yaml(raw):
    text = raw.decode("utf-8")
    require(not TOKEN.search(text), "draft contains a possible credential")
    disallowed = (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken, yaml.tokens.DirectiveToken)
    require(not any(isinstance(item, disallowed) for item in yaml.scan(text)), "YAML aliases, tags and directives are unsupported")
    board = yaml.load(text, Loader=StrictYaml)
    require(isinstance(board, dict) and type(board.get("schema_version")) is int and board["schema_version"] == 2,
            "only the original V2 YAML is eligible")
    require(board.get("scene_id") == "SC001" and board.get("route_id") == "ROUTE_COMMON"
            and board.get("source_script") == SOURCE, "draft changed the frozen scene, source or route")
    return board


def private_target(path):
    path = path.absolute()
    require(not any((parent / ".git").exists() for parent in path.parents), "put M24 runtime and review artifacts outside Git worktrees")
    return path


def failure(layer, detail, *, severity="blocker"):
    return {"severity": severity, "responsibility": layer, "detail": detail}


def evaluate(runtime, source, original, private, sdk, graph, *, expected_count=48):
    raw = immutable_file(original)
    report = {"raw_sha256": digest(raw), "status": "blocked", "issues": []}
    try:
        inspect_yaml(raw)
        comp = Compiler(runtime, original, source)
        compiled = comp.render()
        require(comp.routes == 2, "the two frozen routes are not reachable")
    except (ValueError, yaml.YAMLError, KeyError, TypeError, RecursionError) as exc:
        report["issues"].append(failure("model", str(exc)))
        put(private / "report.json", json_bytes(report))
        return report, None
    report["routes_compiled"] = comp.routes
    report["rpy_sha256"] = digest(compiled.encode())
    report["diagnostics"] = comp.diagnostics.copy()
    report["issues"] += [failure("m21_deterministic_conversion", "normalized a repeated authored event", severity="minor")
                         for _ in comp.diagnostics]
    out = private / "build"
    try:
        counts = m21.build(out, [comp], blind=False, native=False)
        require(counts == [expected_count], "strict frozen dialogue/option count differs")
        report["strict_text_and_options"] = counts[0]
        native = run(sdk, M21 / "tools", out / "project", private, comp, graph)
    except (ValueError, OSError, RuntimeError) as exc:
        report["issues"].append(failure("shared_tool_or_environment", str(exc)))
        put(private / "report.json", json_bytes(report))
        return report, None
    report["native"] = {k: v for k, v in native.items() if k not in ("frames", "stage_boxes", "midpoint_boxes")}
    report["native"]["frame_count"] = len(native.get("frames", {}))
    require(native["sdk_version"] == LOCK["sdk"]["version"], "SDK version differs")
    stable_faults = [node for node in native.get("stage_boxes", []) if node["issues"]]
    native_ok = (native["native_runner_exit"] == 0 and native.get("path_exact") and native.get("settled_checks")
                 and native.get("strict_checkpoint_coverage") and native.get("all_line_frames") and not stable_faults)
    if stable_faults:
        report["issues"].append(failure("render_or_design_review", "runtime settled bbox flagged; see native-summary.json",
                                        severity="major"))
    if not native_ok:
        report["issues"].append(failure("shared_tool_or_environment_or_unverified", "native proof incomplete; inspect runner and route logs"))
    elif native["midpoint_missing"]:
        report["issues"].append(failure("coverage", "some motion/transition midpoints were not captured", severity="minor"))
    if any(row["issues"] for row in native.get("midpoint_boxes", [])):
        report["issues"].append(failure("render_or_design_review", "midpoint pose needs human review; intentional crop remains a judgment",
                                        severity="minor"))
    report["status"] = "playable" if native_ok else "native_partial"
    report["human_review"] = {
        "expressions_match_intent": "pending", "motion_and_cuts": "pending", "dialogue_ui_occlusion": "pending",
        "audio_listening": "unknown", "shared_art_repaint": "open", "author_score": "pending",
    }
    put(private / "report.json", json_bytes(report))
    return report, out / "project" if native_ok else None


def player(author, sdk, projects, status, graph):
    author.mkdir(mode=0o700)
    routes = [path["choice"][0]["text"] for path in graph["routes"]]
    lines = ["# 闭馆前 · 匿名试玩", "",
             "打开对应的 .command 文件，再点「开始游戏」。体验完一条，回到标题后重新开始选择另一条。"
             "按 Esc 可以进菜单，退出后可打开下一版本。存档按版本独立。", "",
             f"- 第一条路线：{routes[0]}", f"- 第二条路线：{routes[1]}", ""]
    with (author / "scores.csv").open("x", encoding="utf-8-sig", newline="") as sheet:
        table = csv.writer(sheet)
        table.writerow(("candidate", "score_0_to_100", "notes"))
        for label in sorted(status):
            if label not in projects:
                lines.append(f"- {label} · 本轮无法试玩，跳过评分。")
                continue
            root = author / label
            root.mkdir()
            (root / "saves").mkdir(mode=0o700)
            shutil.copytree(projects[label] / "game", root / "project/game",
                            ignore=shutil.ignore_patterns("*.rpyc", "*.rpyc.tmp", "cache", "saves"))
            start = author / f"试玩-{label}.command"
            put(start, ("""#!/bin/sh
set -eu
here=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd -P)
export RENPY_PATH_TO_SAVES="$here/""" + label + """/saves"
exec """ + shlex.quote(str(sdk)) + ' "$here/' + label + '/project" run\n').encode())
            start.chmod(0o700)
            lines.append(f"- {label} · 运行「试玩-{label}.command」。")
            table.writerow((label, "", ""))
    lines += ["", "每个可玩版本填一次 0–100 总分，有想说明的地方可以写备注。"]
    put(author / "开始试玩.md", ("\n".join(lines) + "\n").encode())


def candidate_conditions(repo, rows, snapshots):
    require(isinstance(rows, dict) and rows.keys() == {name for name, raw in snapshots},
            "conditions must cover exactly the supplied draft filenames")
    contents = {mode: model_files(repo, mode) for mode in ("native", "read")}
    locks = {mode: input_lock(files, mode) for mode, files in contents.items()}
    fields = {"raw_sha256", "input_sha256", "prompt_sha256", "skill_mode", "skill_evidence",
              "preview_sha256", "deviations"}
    registry = json.loads(contents["read"]["assets/registry.json"])
    for name, raw in snapshots:
        item = rows[name]
        require(isinstance(item, dict) and item.keys() == fields and item["raw_sha256"] == digest(raw),
                f"condition record and raw SHA do not agree for {name}")
        mode = item["skill_mode"]
        require(mode in ("native", "read", "unverified"), "invalid Skill mode")
        for field in ("input_sha256", "prompt_sha256"):
            value = item[field]
            require(isinstance(value, str) and (not value or re.fullmatch("[a-f0-9]{64}", value)),
                    f"{field} must be a SHA256 or empty if unverified")
        evidence = item["skill_evidence"]
        require(isinstance(evidence, str) and len(evidence) <= 1000 and not TOKEN.search(evidence),
                "record a local evidence reference without credentials")
        previews, deviations = item["preview_sha256"], item["deviations"]
        require(isinstance(previews, dict) and all(key in registry and value == registry[key]["sha256"]
                for key, value in previews.items()), "unexpected preview asset IDs or bytes")
        require(isinstance(deviations, list) and all(isinstance(value, str) and 0 < len(value) <= 1000
                and not TOKEN.search(value) for value in deviations), "invalid deviation descriptions")
        lock = locks.get(mode)
        item["matches_locked_input"] = bool(lock and evidence and item["input_sha256"] == lock["sha256"]
                                            and item["prompt_sha256"] == lock["files"]["task.md"])
    return rows


def compare(repo, candidates, sdk, output, *, conditions=None, reference=False):
    check_tools(repo)
    check_sdk(sdk)
    require(1 <= len(candidates) <= 3 or reference and not candidates, "provide one to three first drafts")
    if not reference:
        snapshots = [(path.name, immutable_file(path)) for path in candidates]
        require(len({name for name, _ in snapshots}) == len(snapshots), "use distinct first-draft filenames for private mapping")
        require(conditions is not None, "provide the private conditions record")
        records = candidate_conditions(repo, json.loads(immutable_file(conditions)), snapshots)
    else:
        snapshots = [("m21-reference-local-control", git_blob(repo, "dsh", REFERENCE))]
        records = {}
    secrets.SystemRandom().shuffle(snapshots)
    output = jail(private_target(output), new=True)
    private = jail(output / "private", new=True)
    runtime = runtime_export(repo, private / "runtime")
    source = runtime / SOURCE
    graph = script_graph(source.read_bytes())
    mapping, statuses, projects, assigned = {}, {}, {}, {}
    for label, (filename, original) in zip("ABC", snapshots, strict=False):
        group = jail(private / label, new=True)
        frozen = group / "original.yaml"
        put(frozen, original)
        mapping[label] = {"filename": filename, "raw_sha256": digest(original)}
        if filename in records:
            assigned[label] = records[filename]
        report, project = evaluate(runtime, source, frozen, group, sdk, graph)
        statuses[label] = report["status"]
        if project:
            projects[label] = project
    put(private / "anonymous-map.json", json_bytes(mapping))
    if assigned:
        matched = (all(row["matches_locked_input"] and not row["deviations"] for row in assigned.values())
                   and len({row["skill_mode"] for row in assigned.values()}) == 1
                   and len({tuple(sorted(row["preview_sha256"].items())) for row in assigned.values()}) == 1)
        put(private / "input-conditions.json", json_bytes({"by_slot": assigned, "conditions_match": matched}))
    player(output / ("local-reference" if reference else "author"), sdk, projects, statuses, graph)
    summary = {"sdk": LOCK["sdk"]["version"], "reference_control": reference, "by_slot": statuses,
               "playable": len(projects), "real_model_requests": 0}
    put(private / "batch-summary.json", json_bytes(summary))
    return summary


def lock_scores(author, filled, output):
    jail(private_target(output).parent)
    require(not output.resolve().is_relative_to(author.resolve()), "score lock must stay outside the author packet")
    fields = ("candidate", "score_0_to_100", "notes")
    with (author / "scores.csv").open(encoding="utf-8-sig", newline="") as form:
        expected = {row["candidate"] for row in csv.DictReader(form)}
    require(expected and expected <= {"A", "B", "C"}, "author packet has no valid playable candidates")
    values = {}
    with filled.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        require(tuple(reader.fieldnames or ()) == fields, "score sheet columns changed")
        for row in reader:
            slot = row["candidate"]
            score, notes = row["score_0_to_100"], row["notes"]
            require(None not in row and slot in expected and slot not in values, "unknown or repeated anonymous ID")
            require(score and re.fullmatch(r"(?:100(?:\.0{1,2})?|\d{1,2}(?:\.\d{1,2})?)", score), "fill numeric 0–100 only")
            require(notes is not None and len(notes) <= 4000, "unsafe score notes")
            values[slot] = {"score": score, "notes": notes}
    require(set(values) == expected, "author scores incomplete")
    put(output, json_bytes({"sheet_sha256": digest(filled.read_bytes()), "packet_template_sha256":
                            digest((author / "scores.csv").read_bytes()), "scores": values}))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    repo = ROOT.parents[1]
    prep = commands.add_parser("prepare")
    prep.add_argument("--out", type=Path, required=True)
    prep.add_argument("--skill-mode", choices=("native", "read"), required=True)
    for name in ("selftest", "compare"):
        sub = commands.add_parser(name)
        sub.add_argument("--sdk", type=Path, required=True)
        sub.add_argument("--out", type=Path, required=True)
        if name == "compare":
            sub.add_argument("--candidate", type=Path, required=True, action="append")
            sub.add_argument("--conditions", type=Path, required=True)
    scores = commands.add_parser("lock-scores")
    for prop in ("author", "filled", "out"):
        scores.add_argument("--" + prop, type=Path, required=True)
    args = p.parse_args()
    if args.command == "prepare":
        print(prepare(repo, private_target(args.out), args.skill_mode))
    elif args.command == "lock-scores":
        lock_scores(args.author, args.filled, args.out)
    else:
        result = compare(repo, getattr(args, "candidate", []), args.sdk.resolve(), args.out,
                         conditions=getattr(args, "conditions", None), reference=args.command == "selftest")
        print(json.dumps(result, indent=2))
        if result["playable"] != len(result["by_slot"]):
            return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f"M24: {error}")
