"""Mechanical answer checks and an author-facing blind scoring round."""

import csv
import io
import json
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import unicodedata

from common import (EvalError, ROOT, canonical, data, digest, file_hash, inspect_text, loads,
                    locked_path, new_private_dir, opaque, plain_text, private_dir, require, write_new)
from models import readable

SCORE_FIELDS = ("candidate_id", "scene_id", "score_0_to_100", "severe_error", "notes")
TOTAL_SCORE_FIELDS = tuple(field for field in SCORE_FIELDS if field != "severe_error")
REVIEW_CATS = {"knowledge", "time", "place", "causality", "branch", "voice"}
VISUAL_CATS = {"overlap", "identity", "offscreen"}
IDENTITY = r"(?i)\b(deepseek|kimi|moonshot|glm|chatgpt|openai|claude|anthropic|qwen|doubao|codex|dsh)\b"


def han_count(blocks):
    # Same core ideograph blocks as M19, with supplementary unified Han.
    return sum("IDEOGRAPH" in unicodedata.name(char, "") and
               unicodedata.name(char, "").startswith("CJK ") for text in blocks for char in text)


def text(value):
    require(isinstance(value, str) and bool(value.strip()), "expected nonempty text")
    return value


def records(data_, key, minimum=0):
    rows = data_.get(key)
    require(isinstance(rows, list) and minimum <= len(rows) <= 200 and all(isinstance(row, dict) for row in rows),
            f"invalid {key} shape")
    return rows


def review_scores(candidate, expected, kind, allowed_locations):
    rows = records(candidate, "issues")
    categories = VISUAL_CATS if kind == "visual" else REVIEW_CATS
    submitted = []
    for issue in rows:
        require(set(issue) == {"location", "category", "evidence", "fix", "severe"}, "invalid review fields")
        require(isinstance(issue["location"], str) and isinstance(issue["category"], str)
                and issue["category"] in categories and type(issue["severe"]) is bool,
                "invalid review location, category or severity")
        text(issue["evidence"])
        text(issue["fix"])
        submitted.append((issue["location"], issue["category"]))
    known = {(i["location"], i["category"]): i["severe"] for i in expected["issues"]}
    hits = set(submitted) & known.keys()
    missed = known.keys() - hits
    fp = len(submitted) - len(hits)
    return {"tp": len(hits), "fp": fp, "fn": len(missed),
            "precision": len(hits) / len(submitted) if submitted else None,
            "recall": len(hits) / len(known) if known else None,
            "missed_severe": sum(known[x] for x in missed),
            "unknown_locations": sum(i[0] not in allowed_locations for i in submitted),
            "unmatched_review_for_human": sorted({loc for loc, cat in submitted if (loc, cat) not in known})}


def writing(candidate, expected, kind):
    options = expected["choice"]
    if kind == "outline":
        beats = records(candidate, "beats", 3)
        names = {opaque(row.get("id"), "beat") for row in beats}
        body = [text(row.get("text")) for row in beats]
        require(len(names) == len(beats), "duplicate beat ID")
        foreshadow = records(candidate, "foreshadow", 1)
        for pair in foreshadow:
            text(pair.get("plant"))
            text(pair.get("payoff"))
        ends = records(candidate, "endings", 2)
        require(sorted(row.get("option_id", "") for row in ends) == sorted(o["id"] for o in options),
                "outline must cover both fixed branches")
        body += [text(row.get("text")) for row in ends]
        flags = sum(bool(re.search(r"医院手术|世界末日|外星战舰", part)) for part in body)
        expected_facts = [{"id": f"F{i:02d}", "text": value} for i, value in enumerate(expected["fixed"], 1)]
        return {"beats": len(beats), "foreshadow": len(foreshadow), "branches": len(ends),
                "fixed_constraints_exact": candidate.get("constraints") == expected_facts,
                "scope_literal_flags": flags}
    segments = records(candidate, "segments", 1)
    require([s.get("id") for s in segments] == expected["segments"], "script changed frozen segments")
    require(candidate.get("choices") == options, "script changed frozen choice text/order/target")
    body = [opt["text"] for opt in options]
    ids = set()
    for s in segments:
        for line in records(s, "lines", 1):
            identifier = opaque(line.get("id"), "line")
            require(identifier not in ids, "duplicate line ID")
            ids.add(identifier)
            require(line.get("speaker") in {*expected["cast"], "NARRATION"}, "unregistered speaker")
            body.append(text(line.get("text")))
    han = han_count(body)
    return {"body_han": han, "body_characters": sum(map(len, body)), "line_count": len(ids), "length_pass": 650 <= han <= 850}


def m21_check(raw, package, tool, runtime):
    if not tool or not runtime:
        return {"structure": "not_run", "visual": "not_run"}
    pin = data(ROOT / "locks/skills-lock.json")["m21"]
    # A caller selects only the pinned M21 executable and fixed runtime.
    require(file_hash(tool) == pin["compiler_entry_sha256"], "M21 CLI differs from fixed handoff")
    require(subprocess.check_output(["git", "-C", runtime, "rev-parse", "HEAD"], text=True).strip()
            == pin["runtime_commit"], "M21 runtime differs from fixed source")
    require(subprocess.check_output(["git", "-C", tool.parent, "rev-parse", "HEAD"], text=True).strip()
            == pin["commit"], "M21 checkout differs from fixed handoff")
    require(not subprocess.check_output(["git", "-C", tool.parent, "status", "--porcelain", "--untracked-files=no"],
                                        text=True).strip(), "M21 checkout contains modified tracked tools")
    runtime_python = runtime / ".venv/bin/python"
    if not runtime_python.is_file():
        runtime_python = runtime / ".venv/Scripts/python.exe"
    require(runtime_python.is_file(), "initialize the pinned M21 runtime dependencies with uv sync --locked")
    with tempfile.TemporaryDirectory() as part:
        board = Path(part) / "scene.yaml"
        board.write_bytes(raw)
        result = subprocess.run([runtime_python, tool, "check", "--runtime", runtime, "--board", board,
                                 "--source", package / "T05/inputs/source.json"],
                                capture_output=True, timeout=30, check=False)
    return {"structure": "pass" if result.returncode == 0 else "fail", "visual": "not_run"}


def assess(attempt, job, expected, package, m21=None, runtime=None):
    raw = attempt["output"]
    if not raw or attempt["state"] != "ok":
        return {"mechanical": "not_run"}
    kind, tid = job["task"]["kind"], job["task"]["id"]
    if kind == "storyboard":
        return m21_check(raw, package, m21, runtime)
    try:
        item = loads(raw)
        require(isinstance(item, dict), "output root must be an object")
        if kind in {"outline", "script"}:
            result = writing(item, expected, kind)
        elif kind in {"review", "visual"}:
            public = data(package / tid / "inputs/case.json")
            valid = {row["location"] for row in public["rows"]} if kind == "review" else {
                Path(name).stem for name in public["frames"]
            }
            result = review_scores(item, expected, kind, valid)
        elif kind == "probe":
            result = {"code_exact": item.get("code") == expected["code"],
                      "chinese_answer": han_count([text(item.get("answer"))]) > 0}
        elif kind == "continuity":
            verdicts = item.get("verdicts")
            require(isinstance(verdicts, dict) and all(type(v) is bool for v in verdicts.values()),
                    "invalid claim verdicts")
            truth = expected["verdicts"]
            result = {"correct": sum(verdicts.get(k) is v for k, v in truth.items()),
                      "total": len(truth), "invented_ids": len(verdicts.keys() - truth.keys())}
        elif kind == "tool":
            workspace = Path(attempt["workspace"])
            output = locked_path(workspace, "output.txt")
            evidence = loads(attempt["evidence"])
            current_sha = file_hash(output) if output.is_file() else None
            result = {"output_match": current_sha == digest(expected["output"].encode())
                      and current_sha == evidence.get("tool_output_sha256"),
                      "recovered": item.get("recovered") is expected["recovered"],
                      "tool_success_count": evidence["report"].get("tool_success_count")}
        else:
            require(False, "unsupported metric family")
        return {"mechanical": "parsed", **result}
    except (OSError, TypeError, ValueError):
        return {"mechanical": "invalid_output"}


def metrics(ledger, expected, package, tool=None, runtime=None):
    result = []
    for job in ledger.meta("plan")["jobs"]:
        attempts = ledger.attempts(job["id"])
        for row in attempts:
            evidence = loads(row["evidence"])
            report = evidence.get("report", {})
            estimated = row["estimated"]
            actual = evidence.get("reported_cost") if row["actual"] is None else row["actual"]
            result.append({
                "task": job["task"]["id"], "phase": job["task"]["phase"], "model_profile": job["model"]["id"],
                "provider": row["provider"], "started_at": row["opened"], "context_sha256": evidence["digest"],
                "request_count_reconciled": ledger.db.execute("select count(*) from requests where attempt=?",
                                                               (row["id"],)).fetchone()[0],
                "attempt": row["seq"], "status": row["state"], "backend": report.get("backend"),
                "requested_model": report.get("requested_model"), "returned_model": report.get("returned_model"),
                "harness_version": report.get("harness_version"), "effort": report.get("effort"),
                "currency": job["currency"], "reserved": readable(row["reservation"]),
                "actual_cost": readable(actual), "estimated_cost": readable(estimated),
                "elapsed_ms": report.get("duration_ms"), "human_minutes": report.get("human_minutes"),
                "failure_class": report.get("failure_class") or (
                    evidence["interruptions"][-1]["reason"] if evidence.get("interruptions") else None),
                "warnings": evidence.get("warnings"), "tools": report.get("tools"),
                "skill_loads": report.get("skill_loads"), "output_sha256": row["output_hash"],
                **{f"{field}_tokens": evidence.get("usage", {}).get(field)
                   for field in ("input", "output", "cache_read", "cache_write", "reasoning")},
                **assess(row, job, expected[job["task"]["id"]], package, tool, runtime),
            })
    return result


def safe_export(ledger):
    # Aggregate-only public output. Raw prose, usage request IDs, score notes,
    # paths, session IDs, and objective answer identifiers stay local.
    import collections
    rows = collections.Counter()
    for job in ledger.meta("plan")["jobs"]:
        for attempt in ledger.attempts(job["id"]):
            rows[(job["task"]["phase"], job["task"]["id"], attempt["state"])] += 1
    return {"schema": 1, "mode": ledger.meta("plan")["mode"],
            "rows": [{"phase": phase, "task": task, "status": status, "attempt_count": count}
                     for (phase, task, status), count in sorted(rows.items())]}


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fields)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def identity_check(raw, model):
    value = raw.decode("utf-8")
    inspect_text(value)
    names = [model["provider"], model["request_model"], model["id"], *model.get("accepted_return_models", [])]
    for name in names:
        if len(name) >= 4:
            require(not re.search(r"(?i)(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", value),
                    "candidate contains an identity marker; adjudicate locally")
    require(not re.search(IDENTITY, value), "candidate contains an identity marker; adjudicate locally")


def comparison_plans(ledger, comparisons):
    master = ledger.meta("plan")
    values = {}
    for item in (ledger, *comparisons):
        plan = item.meta("plan")
        require(plan["mode"] == master["mode"] and plan["fixture_sha256"] == master["fixture_sha256"],
                "comparisons require the same frozen tasks and execution mode")
        key = digest(canonical(plan))
        require(key not in values, "comparison ledger with duplicate plan")
        values[key] = item
    return master, values


def readable_candidate(raw, kind):
    value = loads(raw)
    # Keep prose and direct quotation verbatim. Markdown's fenced text keeps
    # accidental external links or HTML in a manuscript inert.
    blocks = []
    if kind == "script" and isinstance(value, dict):
        for segment in records(value, "segments"):
            blocks.append("【" + text(segment.get("id")) + "】")
            blocks.extend(f"{row.get('speaker', '')}  {text(row.get('text'))}" for row in records(segment, "lines"))
            blocks.append("")
        blocks.append("【选项】")
        blocks.extend(text(row.get("text")) for row in records(value, "choices"))
    elif kind == "outline" and isinstance(value, dict):
        for label, key, fields in (
            ("节拍", "beats", ("text",)), ("伏笔", "foreshadow", ("plant", "payoff")),
            ("分支", "endings", ("option_id", "text"))
        ):
            blocks.append(f"【{label}】")
            blocks.extend(" · ".join(text(r.get(field)) for field in fields) for r in records(value, key))
            blocks.append("")
    else:
        blocks.append(raw.decode())
    body = "\n".join(blocks)
    fence = "`" * max(3, max((len(run) + 1 for run in re.findall(r"`+", body)), default=3))
    return f"{fence}text\n{body}\n{fence}\n".encode()


def blind(ledger, bundle, output, mapping, *, tasks=None, comparisons=(),
          total_only=False, screen=None, exclusions=None):
    output, mapping = Path(output), Path(mapping)
    require(not (mapping.resolve().is_relative_to(output.resolve()) or
                 output.resolve().is_relative_to(mapping.resolve())), "map and review package must be separate")
    private_dir(mapping.parent)
    plan, ledgers = comparison_plans(ledger, comparisons)
    jobs = [(key, j) for key, source in ledgers.items() for j in source.meta("plan")["jobs"]
            if j["task"]["blind"] and (tasks is None or j["task"]["id"] in tasks)]
    require(jobs, "no blind-scored tasks selected")
    records_by_task = {}
    for key, job in jobs:
        records_by_task.setdefault(job["task"]["id"], []).append((key, job))
    profiles = [job["model"] for source in ledgers.values() for job in source.meta("plan")["jobs"]]
    packets = {}
    for task, selected in sorted(records_by_task.items()):
        eligible = []
        seen_profiles = set()
        for key, job in selected:
            profile = job["model"]["id"]
            require(profile not in seen_profiles, "comparison repeats a model profile on the same task")
            seen_profiles.add(profile)
            attempts = ledgers[key].attempts(job["id"])
            if job["blocked"]:
                continue
            require(attempts and attempts[-1]["state"] in {"ok", "quality_failure", "refusal", "permanent",
                                                            "mismatch", "contaminated", "disclosure"},
                    "comparison has an unresolved job; close it before blinding")
            result = attempts[-1]
            if result["state"] == "ok":
                raw = result["output"]
                reason = None
                try:
                    for profile in profiles:
                        identity_check(raw, profile)
                except EvalError:
                    if exclusions is None:
                        raise
                    reason = "identity_or_disclosure"
                if reason is None and screen is not None:
                    reason = screen(task, raw)
                if reason is not None:
                    if exclusions is not None:
                        exclusions.append({"task": task, "job": job["id"], "sha256": result["output_hash"],
                                           "reason": reason})
                    continue
                eligible.append((key, job, result, raw))
        require(len(eligible) >= 2, "blind comparison requires two eligible outputs for each selected task")
        secrets.SystemRandom().shuffle(eligible)
        packets[task] = eligible

    require(not mapping.exists() and not mapping.is_symlink(), "mapping already exists")
    new_private_dir(output)
    private = {"fixture_sha256": plan["fixture_sha256"], "candidates": {}}
    author = ["# MyGal M23 匿名评分" if total_only else "# MyGal M22 匿名评分", "", "按题阅读统一材料和每份原稿。填写 0–100 总分，可选备注。" if total_only
              else "按题阅读统一材料和每份原稿。只填总分、严重问题及可选备注。", ""]
    sheet = []
    for task, entries in packets.items():
        author.extend([f"## {task}", "", f"统一输入见 {task}-input.json。", ""])
        # Public fixture hash is checked before the caller reaches this routine.
        write_new(output / f"{task}-input.json", (bundle / task / "inputs/case.json").read_bytes())
        for key, job, item, raw in entries:
            cid = "B-" + secrets.token_hex(8).upper()
            require(cid not in private["candidates"], "anonymous ID collision; regenerate")
            private["candidates"][cid] = {
                "task": task, "plan_sha256": key, "job": job["id"], "attempt": item["id"], "hash": item["output_hash"],
            }
            write_new(output / f"{cid}.json", raw)
            try:
                view = readable_candidate(raw, job["task"]["kind"])
            except (ValueError, TypeError):
                author.append(f"- [{cid}]({cid}.json)")
            else:
                write_new(output / f"{cid}.md", view)
                author.append(f"- [{cid}]({cid}.md)")
            row = {"candidate_id": cid, "scene_id": task, "score_0_to_100": "", "notes": ""}
            if not total_only:
                row["severe_error"] = ""
            sheet.append(row)
        author.append("")
    write_new(output / "README.md", ("\n".join(author) + "\n").encode())
    write_new(output / "scores.csv", csv_bytes(sheet, TOTAL_SCORE_FIELDS if total_only else SCORE_FIELDS))
    write_new(mapping, private)
    return len(sheet)


def score_import(mapping, sheet, output, *, total_only=False):
    private_dir(mapping.parent)
    actual = data(mapping)
    returned = {}
    with sheet.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == (TOTAL_SCORE_FIELDS if total_only else SCORE_FIELDS), "score columns differ from template")
        for row in reader:
            cid = row["candidate_id"]
            require(None not in row and cid in actual["candidates"] and cid not in returned,
                    "unknown, duplicate or malformed candidate score row")
            require(row["scene_id"] == actual["candidates"][cid]["task"], "candidate moved to another task")
            value = row["score_0_to_100"]
            require(value and re.fullmatch(r"(?:100(?:\.0{1,2})?|\d{1,2}(?:\.\d{1,2})?)", value),
                    "fill every score with a number from 0 to 100")
            notes = row["notes"]
            require(isinstance(notes, str) and len(notes) <= 4000, "invalid author notes")
            inspect_text(notes)
            require(not notes.lstrip().startswith(("=", "+", "-", "@")), "spreadsheet formula not allowed in notes")
            returned[cid] = {"score": value, "notes": notes}
            if not total_only:
                severe = row["severe_error"]
                require(severe in {"yes", "no", "有", "无"}, "fill serious problem as 有/无 or yes/no")
                returned[cid]["severe_error"] = severe
    require(set(returned) == set(actual["candidates"]), "scores incomplete")
    write_new(output, {"mapping_sha256": file_hash(mapping), "scores": returned})


def reveal(ledger, mapping, scores, *, comparisons=()):
    private_dir(mapping.parent)
    actual, scored = data(mapping), data(scores)
    require(scored["mapping_sha256"] == file_hash(mapping)
            and set(scored["scores"]) == set(actual["candidates"]), "score record is not complete for this map")
    master, ledgers = comparison_plans(ledger, comparisons)
    require(actual["fixture_sha256"] == master["fixture_sha256"], "mapping from a different ledger")
    rows = []
    for cid, origin in actual["candidates"].items():
        require(origin["plan_sha256"] in ledgers, "missing a sealed comparison ledger")
        source = ledgers[origin["plan_sha256"]]
        attempt = source.get_attempt(origin["attempt"])
        require(attempt["output_hash"] == origin["hash"] and attempt["job"] == origin["job"], "candidate digest differs")
        job = source.job(origin["job"])
        rows.append({"candidate_id": cid, "scene_id": origin["task"], "model": job["model"]["id"], **scored["scores"][cid]})
    return rows


def totals(rows):
    """Private per-model series. An unknown contribution keeps the total unknown."""
    from collections import defaultdict, Counter
    from decimal import Decimal
    groups = defaultdict(list)
    for row in rows:
        groups[(row["model_profile"], row["currency"])].append(row)
    values = []
    for (model, currency), attempts in sorted(groups.items(), key=lambda item: (item[0][0], item[0][1] or "")):
        fields = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens",
                  "actual_cost", "estimated_cost", "elapsed_ms", "human_minutes")
        series = {"model_profile": model, "currency": currency, "attempts": len(attempts),
                  "outcomes": dict(Counter(r["status"] for r in attempts))}
        for field in fields:
            observations = [r.get(field) for r in attempts]
            known = [x for x in observations if x is not None]
            if field.endswith("_cost"):
                subtotal = format(sum(map(Decimal, known), Decimal(0)), "f")
            else:
                subtotal = sum(known)
            series[field] = {"known_subtotal": subtotal, "unknown_attempts": len(observations) - len(known),
                             "total": subtotal if len(known) == len(observations) else None}
        values.append(series)
    return values
