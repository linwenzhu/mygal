"""Local, append-only approval of exact proposed text changes in a blocked M25 revision."""
import argparse
from datetime import datetime, timedelta, timezone
from difflib import unified_diff
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sys

from m25 import (CHAINS, ERRORS, HERE, REPO, TOKEN, check_fact_signoff, checked, digest, git_blob,
                 immutable_file, jail, json_bytes, load, plain_story, put, read_json, record,
                 require, revision, revision_facts, review_report, root_dir, script_graph)
from skill_inputs import LOCK
from story_gate import PROTECTED, lid, lines

PENDING = "pending_extra_approval"
R1_FILES = ("common-draft.yaml", "candidate.yaml", "review.json", "old-revision.json",
            "old-review-metrics.json", "truth.json", "adjudication.json", "facts.md", "characters.md")
KINDS = {"knowledge", "time", "cause", "route_fact", "ownership", "continuity"}
VALID_ID = r"[A-Za-z][A-Za-z0-9_-]{0,39}"


def strict_json(raw):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate JSON key")
        return result
    return json.loads(raw, object_pairs_hook=unique)


def fields(value, keys, description):
    require(isinstance(value, dict) and value.keys() == set(keys.split()), f"invalid {description}")


def nonempty(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 2000 and not TOKEN.search(value)


def actors(value):
    fields(value, "writer reviewer author", "independent roles")
    require(all(nonempty(ids) for ids in value.values()), "record stable local identity aliases")
    writer, reviewer, author = (value[key].strip().casefold() for key in ("writer", "reviewer", "author"))
    require(writer not in (reviewer, author), "writer cannot review or approve their own request")
    return value


def snapshot(archive, chain):
    old = archive / chain / "revision"
    review = archive / chain / "review"
    for folder in (archive, old, review):
        jail(folder)
    initial = immutable_file(archive / "common-draft.yaml")
    candidate = immutable_file(old / "raw")
    review_bytes = immutable_file(review / "raw")
    config = read_json(archive / "config.json")
    prior_bytes = immutable_file(old / "report.json")
    prior = strict_json(prior_bytes)
    require(prior["status"] == "blocked", "only a stored blocked revision can use this approval workflow")
    checked(initial, config["shared_sha256"], "frozen initial draft")
    checked(candidate, prior["raw_sha256"], "blocked candidate")
    receipt = read_json(review / "report.json")
    require(receipt["status"] == "accepted", "original review must be accepted")
    checked(review_bytes, receipt["raw_sha256"], "original review")
    data = {"common-draft.yaml": initial, "candidate.yaml": candidate,
            "review.json": review_bytes, "old-revision.json": prior_bytes}
    for name, path in (("old-review-metrics.json", review / "metrics.json"),
                       ("adjudication.json", review / "adjudication.json"),
                       ("truth.json", archive / "truth.json")):
        if path.exists():
            data[name] = immutable_file(path)
    data["facts.md"] = checked((HERE / "fixtures/facts.md").read_bytes(), LOCK["contract"]["facts.md"], "facts.md")
    data["characters.md"] = git_blob(REPO, "dsh", "evaluations/m21/inputs/characters.md")
    return data


def inspect(data):
    require(not TOKEN.search(data["candidate.yaml"].decode()), "possible credential in submitted text")
    base, proposed = (load(data[key]) for key in ("common-draft.yaml", "candidate.yaml"))
    review = review_report(strict_json(data["review.json"]), base)
    reported = {row["line_id"] for row in review}
    old, new = lines(base), lines(proposed)
    protected = {lid(num) for num in PROTECTED}
    delta = {}
    for key in old.keys() & new.keys():
        if old[key] == new[key] or old[key].get("text") == new[key].get("text"):
            continue
        if key in reported or old[key]["type"] not in ("narration", "dialogue"):
            continue
        delta[key] = {"before": old[key]["text"], "after": new[key].get("text"),
                      "eligible_text": key not in protected}
    provisional = {key: (row["before"], row["after"]) for key, row in delta.items() if row["eligible_text"]}
    try:
        revision(base, proposed, review)
    except ValueError as exc:
        strict_error = str(exc)
    else:
        strict_error = None
    try:
        revision(base, proposed, review, extra_text=provisional)
    except ValueError as exc:
        hard_error = str(exc)
    else:
        hard_error = None
    return {"base_sha256": digest(data["common-draft.yaml"]), "candidate_sha256": digest(data["candidate.yaml"]),
            "review_sha256": digest(data["review.json"]),
            "historical_rejection": strict_json(data["old-revision.json"])["diagnostic"],
            "default_diagnostic": strict_error, "hard_diagnostic": hard_error, "extra_text": delta}


def request_list(value, data, plan):
    require(isinstance(value, list) and 0 < len(value) <= 30, "supply 1–30 extra requests")
    base = load(data["common-draft.yaml"])
    old = lines(base)
    route_sets = [set(row["line_ids"]) for row in script_graph(data["common-draft.yaml"])["routes"]]
    seen_ids, seen_lines = set(), set()
    for request in value:
        fields(request, "id origin base_sha256 candidate_sha256 line_id before after kind evidence reason impact", "request")
        key, rid = request["line_id"], request["id"]
        require(isinstance(rid, str) and re.fullmatch(VALID_ID, rid) and rid not in seen_ids, "duplicate or invalid request ID")
        require(isinstance(key, str) and key not in seen_lines, "conflicting requests for the same line")
        seen_ids.add(rid)
        seen_lines.add(key)
        require(request["origin"] in ("model_proposed", "operator_backfill"), "invalid request origin")
        require(all(request[name] == plan[name] for name in ("base_sha256", "candidate_sha256")), "request draft hash mismatch")
        change = plan["extra_text"].get(key)
        require(change and change["eligible_text"] and all(isinstance(request[k], str) and request[k].strip()
                for k in ("before", "after")) and
                (request["before"], request["after"]) == (change["before"], change["after"]),
                "request does not match an eligible exact unreviewed text change")
        require(request["kind"] in KINDS and all(nonempty(request[name]) for name in ("reason", "impact")),
                "only reasoned objective corrections may be requested")
        evidence = request["evidence"]
        require(isinstance(evidence, list) and 0 < len(evidence) <= 12, "supply exact story or fact citations")
        for cite in evidence:
            fields(cite, "source line_id quote", "citation")
            where, line_id, quote = cite["source"], cite["line_id"], cite["quote"]
            require(nonempty(quote), "missing evidence quote")
            if where == "script":
                require(isinstance(line_id, str) and line_id != key and line_id in old and
                        all(key not in route or line_id in route for route in route_sets),
                        "citation does not apply to every affected route")
                row = old[line_id]
                require(quote in row.get("text", ""), "citation does not match frozen script")
            else:
                require(where in ("facts.md", "characters.md") and line_id is None
                        and any(quote in line for line in data[where].decode().splitlines()),
                        "citation does not match approved common facts or cast")
    return value


def utc(value):
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def clock():
    return datetime.now(timezone.utc)


def seal(key, payload):
    return {"payload": payload, "mac": hmac.digest(key, json_bytes(payload), "sha256").hex()}


def unseal(key, signed):
    require(isinstance(signed, dict) and signed.keys() == {"payload", "mac"}
            and isinstance(signed["mac"], str) and signed["mac"].isascii()
            and hmac.compare_digest(seal(key, signed["payload"])["mac"], signed["mac"]), "invalid local approval seal")
    return signed["payload"]


def write_key(path, key):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(key)


def prepare(case, data, requests, roles):
    plan = inspect(data)
    require(plan["default_diagnostic"] is not None, "candidate already passes the default gate")
    request_list(requests, data, plan)
    actors(roles)
    case = root_dir(case, new=True)
    jail(case / "approvals", new=True)
    jail(case / "checks", new=True)
    key = secrets.token_bytes(32)
    write_key(case / "local-seal.key", key)
    for name, raw in data.items():
        put(case / name, raw)
    snapshot_hashes = {name: digest(raw) for name, raw in data.items()}
    now = clock()
    manifest = {"case_id": secrets.token_hex(16), "roles": roles, "inputs": snapshot_hashes, "requests": requests,
                "created_at": now.isoformat(), "expires_at": (now + timedelta(days=7)).isoformat()}
    record(case / "requests.json", seal(key, manifest))
    record(case / "delta.json", plan)
    diff = unified_diff(data["common-draft.yaml"].decode().splitlines(keepends=True),
                        data["candidate.yaml"].decode().splitlines(keepends=True),
                        fromfile="common-draft.yaml", tofile="candidate.yaml")
    put(case / "revision.diff", "".join(diff).encode())
    result, _, _ = outcome(case)
    record(case / "initial.json", result)
    return result


def context(case):
    case = root_dir(case)
    key = immutable_file(case / "local-seal.key", limit=32)
    manifest = unseal(key, strict_json(immutable_file(case / "requests.json")))
    data = {name: checked(immutable_file(case / name), sha, name) for name, sha in manifest["inputs"].items()}
    require(set(data) <= set(R1_FILES), "unknown input snapshot")
    plan = inspect(data)
    request_list(manifest["requests"], data, plan)
    return key, manifest, data, plan


def bind(manifest, request):
    return {"case_id": manifest["case_id"], "request_id": request["id"], "line_id": request["line_id"],
            "request_sha256": digest(json_bytes(request)), "before_sha256": digest(request["before"].encode()),
            "after_sha256": digest(request["after"].encode()), "base_sha256": request["base_sha256"],
            "candidate_sha256": request["candidate_sha256"]}


def decide(case, decision):
    fields(decision, "decision request_id request_sha256 reviewer author review_notes author_confirmation", "human decision")
    key, manifest, _, _ = context(case)
    req = next((row for row in manifest["requests"] if row["id"] == decision["request_id"]), None)
    require(req is not None, "unknown request ID")
    binding = bind(manifest, req)
    require(decision["request_sha256"] == binding["request_sha256"], "decision must identify the exact request SHA")
    require(clock() < utc(manifest["expires_at"]), "request expired")
    require(all(decision[role] == manifest["roles"][role] for role in ("reviewer", "author")),
            "decision must come from the registered independent reviewer and author")
    require(decision["decision"] in ("approve", "reject") and
            all(nonempty(decision[name]) for name in ("review_notes", "author_confirmation")),
            "record independent evidence and the author's explicit decision")
    approvals = jail(case / "approvals")
    receipt = decision | binding | {"decided_at": clock().isoformat(), "expires_at": manifest["expires_at"]}
    record(approvals / f"{req['id']}.json", seal(key, receipt))
    return {"request_id": req["id"], "decision": decision["decision"]}


def outcome(case):
    key, manifest, data, plan = context(case)
    directory = jail(case / "approvals")
    requests = {row["id"]: row for row in manifest["requests"]}
    require({path.name for path in directory.iterdir()} <= {f"{rid}.json" for rid in requests},
            "unexpected decision record")
    now = clock()
    expiration = utc(manifest["expires_at"])
    approved, states, receipts = {}, {}, {}
    for rid, request in requests.items():
        path = directory / f"{rid}.json"
        if not path.exists():
            states[rid] = "expired" if now >= expiration else "pending"
            continue
        decision_raw = immutable_file(path)
        decision = unseal(key, strict_json(decision_raw))
        require(all(decision[k] == v for k, v in bind(manifest, request).items())
                and decision["decision"] in ("approve", "reject")
                and all(decision[role] == manifest["roles"][role] for role in ("reviewer", "author"))
                and utc(manifest["created_at"]) <= utc(decision["decided_at"]) <= now
                and utc(decision["expires_at"]) == expiration, "approval does not match the current request")
        receipts[rid] = digest(decision_raw)
        states[rid] = "expired" if now >= expiration else decision["decision"]
        if states[rid] == "approve":
            approved[request["line_id"]] = (request["before"], request["after"])
    needed = {line for line, entry in plan["extra_text"].items() if entry["eligible_text"]}
    remaining = sorted(needed - approved.keys())
    hard = plan["hard_diagnostic"]
    if hard or any(value in ("reject", "expired") for value in states.values()):
        status = "blocked"
    elif remaining:
        status = PENDING
    else:
        status = "pending_fact_review"
    report = {name: plan[name] for name in ("base_sha256", "candidate_sha256", "review_sha256",
                                            "historical_rejection", "default_diagnostic", "hard_diagnostic")}
    report.update(status=status, case_id=manifest["case_id"], decisions=states,
                  approved_line_ids=sorted(approved), approvals_expire_at=manifest["expires_at"],
                  request_sha256={rid: digest(json_bytes(request)) for rid, request in requests.items()},
                  decision_sha256=receipts, remaining_lines=remaining,
                  historical_metrics_sha256=manifest["inputs"].get("old-review-metrics.json"))
    return report, data, approved


def revalidate(case):
    report, data, approved = outcome(case)
    if report["status"] == "pending_fact_review":
        base, proposed = (load(data[key]) for key in ("common-draft.yaml", "candidate.yaml"))
        review = review_report(strict_json(data["review.json"]), base)
        report.update(revision(base, proposed, review, extra_text=approved))
        decisions = strict_json(data["adjudication.json"]) if "adjudication.json" in data else {}
        truth = strict_json(data["truth.json"]) if "truth.json" in data else {"known": {}}
        report["facts"] = revision_facts(proposed, review, report, truth, decisions)
    check = jail(jail(case / "checks") / secrets.token_hex(10), new=True)
    record(check / "report.json", report)
    return report, data


def finalize(case, signoff):
    report, snapshots = revalidate(case)
    require(report["status"] == "pending_fact_review", "revision has not cleared approval and structure")
    fields(signoff, "candidate_sha256 status evidence issues", "fact check")
    require(report["candidate_sha256"] == signoff["candidate_sha256"], "fact check candidate SHA mismatch")
    facts = {k: v for k, v in signoff.items() if k != "candidate_sha256"}
    check_fact_signoff(facts, report["facts"])
    require(facts["status"] == "confirmed", "R1 requires confirmed factual review before freezing")
    issues = facts["issues"]
    require(all(nonempty(item["notes"]) and isinstance(item["line_id"], str) for item in issues),
            "fact checks need line IDs and review notes")
    require(len({item["line_id"] for item in issues}) == len(issues)
            and set(report["approved_line_ids"]) <= {item["line_id"] for item in issues if item["status"] == "fixed"},
            "confirm every approved correction at its line")
    require(clock() < utc(report["approvals_expire_at"]), "approval expired before freezing")
    final = jail(case / "final", new=True)
    raw = checked(snapshots["candidate.yaml"], report["candidate_sha256"], "final reviewed candidate")
    put(final / "raw", raw)
    put(final / "frozen.yaml", raw)
    put(final / "reading.txt", plain_story(raw))
    record(final / "fact-check.json", signoff)
    record(final / "report.json", report | {"status": "accepted", "semantic_review": "confirmed", "raw_sha256": digest(raw)})
    return {"status": "accepted", "candidate_sha256": digest(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "prepare", "decide", "revalidate", "finalize"):
        sub = cmds.add_parser(name)
        if name in ("inspect", "prepare"):
            sub.add_argument("--archive", type=Path, required=True)
            sub.add_argument("--chain", choices=CHAINS, required=True)
        if name != "inspect":
            sub.add_argument("--case", type=Path, required=True)
        if name == "prepare":
            sub.add_argument("--requests", type=Path, required=True)
            sub.add_argument("--roles", type=Path, required=True)
        if name in ("decide", "finalize"):
            sub.add_argument("--file", type=Path, required=True)
    args = parser.parse_args()
    if args.command in ("inspect", "prepare"):
        data = snapshot(args.archive, args.chain)
    if args.command == "inspect":
        result = inspect(data)
    elif args.command == "prepare":
        result = prepare(args.case, data, strict_json(immutable_file(args.requests)), strict_json(immutable_file(args.roles)))
    else:
        case = root_dir(args.case)
        if args.command == "decide":
            result = decide(case, strict_json(immutable_file(args.file)))
        elif args.command == "revalidate":
            result, _ = revalidate(case)
        else:
            result = finalize(case, strict_json(immutable_file(args.file)))
    print(json_bytes(result).decode(), end="")
    return {"blocked": 1, PENDING: 2, "pending_fact_review": 3}.get(result.get("status"), 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (*ERRORS, OSError) as exc:
        sys.exit(f"M25-R1: {exc}")
