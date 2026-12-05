"""MyGal M22 local plan, start/settle, metrics and blind score workflow."""

import argparse
import json
from pathlib import Path
import sqlite3

from assessment import blind, csv_bytes, metrics, reveal, safe_export, score_import, totals
from common import canonical, data, digest, new_private_dir, require, write_new
from dsh_events import summarize
from fixture import bundle, freeze, private_expected
from ledger import Ledger, create_plan, prepare, validate_plan
from mock import execute
from models import model_rows, readable


def parser():
    main = argparse.ArgumentParser(description=__doc__)
    all_ = main.add_subparsers(dest="operation", required=True)

    def action(name, paths=(), lists=()):
        sub = all_.add_parser(name)
        for flag in paths:
            sub.add_argument("--" + flag, type=Path, required=True)
        for flag in lists:
            sub.add_argument("--" + flag, action="append")
        return sub

    action("models", ("models",))
    freezing = action("freeze", ("bundle", "vault"))
    freezing.add_argument("--seed", type=int, help="Test only; omit for hidden answer seed")
    freezing.add_argument("--skills-manifest", type=Path)
    action("workspace", ("out",))
    for name in ("plan", "preview"):
        p = action(name, ("bundle", "models"), ("model", "task"))
        p.add_argument("--mode", choices=("mock", "manual-dsh"), default="mock")
        p.add_argument("--schedule-seed", type=int, default=22)
        p.add_argument("--retries", type=int, default=1)
        p.add_argument("--m21-reviewed", action="store_true")
        if name == "plan":
            p.add_argument("--out", type=Path, required=True)
    p = action("init", ("db", "plan"))
    p.add_argument("--approval", type=Path)
    action("status", ("db",))
    for name in ("prepare", "simulate"):
        p = action(name, ("db", "bundle", "workspaces"))
        p.add_argument("--job", required=name == "prepare")
        if name == "simulate":
            p.add_argument("--fault", choices=("none", "transient", "timeout", "disclosure", "session", "model"),
                           default="none")
    p = action("uncertain", ("db",))
    p.add_argument("--attempt", required=True)
    p.add_argument("--reason", default="interrupted")
    p = action("settle", ("db", "workspace", "receipt"))
    p.add_argument("--attempt", required=True)
    action("dsh-summary", ("events", "out"))
    p = action("metrics", ("db", "bundle", "vault", "out"))
    p.add_argument("--m21", type=Path)
    p.add_argument("--runtime", type=Path)
    p.add_argument("--totals", type=Path)
    action("export-safe", ("db", "out"))
    action("blind", ("db", "bundle", "out", "map"), ("task", "compare-db"))
    action("score-import", ("map", "sheet", "out"))
    action("reveal", ("db", "map", "scores", "out"), ("compare-db",))
    return main


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def verify_bundle(ledger, package):
    actual = digest(canonical(bundle(package)))
    require(actual == ledger.meta("plan")["fixture_sha256"], "bundle differs from locked plan")
    return actual


def run():
    args = parser().parse_args()
    op = args.operation
    if op == "models":
        emit({"profiles": [{k: v for k, v in row.items() if k != "pricing"}
                           for row in model_rows(data(args.models)).values()]})
        return
    if op == "freeze":
        emit({"fixture_sha256": freeze(args.bundle, args.vault, seed=args.seed, skills_manifest=args.skills_manifest)})
        return
    if op == "workspace":
        emit({"workspace_root": str(new_private_dir(args.out))})
        return
    if op in {"plan", "preview"}:
        plan = create_plan(args.bundle, args.models, model_ids=args.model, task_ids=args.task, mode=args.mode,
                           seed=args.schedule_seed, retries=args.retries, m21_reviewed=args.m21_reviewed)
        print_plan(plan)
        if op == "plan":
            write_new(args.out, plan)
        return
    if op == "score-import":
        score_import(args.map, args.sheet, args.out)
        return
    if op == "dsh-summary":
        write_new(args.out, summarize(args.events))
        return
    if op == "init":
        plan = data(args.plan)
        validate_plan(plan)
        Ledger.create(args.db, plan, args.approval)
        return

    db = Ledger(args.db)
    if op == "status":
        emit(status(db))
    elif op in {"prepare", "simulate"}:
        if op == "prepare":
            require(db.meta("plan")["mode"] == "manual-dsh", "use simulate for a mock-only ledger")
            emit(prepare(db, args.bundle, args.workspaces, args.job))
        else:
            require(db.meta("plan")["mode"] == "mock", "offline stub requires a mock-only ledger")
            simulate(db, args)
    elif op == "uncertain":
        db.mark_unknown(args.attempt, args.reason)
    elif op == "settle":
        emit({"status": db.settle(args.attempt, data(args.receipt), args.workspace)})
    elif op == "export-safe":
        write_new(args.out, safe_export(db))
    elif op == "metrics":
        fixture = verify_bundle(db, args.bundle)
        truth = private_expected(args.vault, fixture)
        output = metrics(db, truth, args.bundle, args.m21, args.runtime)
        fields = sorted(set().union(*(row.keys() for row in output)))
        csv = [{k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                for k, v in row.items()} for row in output]
        write_new(args.out, csv_bytes(csv, fields))
        if args.totals:
            write_new(args.totals, totals(output))
    elif op == "blind":
        verify_bundle(db, args.bundle)
        others = [Ledger(Path(path), readonly=True) for path in args.compare_db or []]
        emit({"candidates": blind(db, args.bundle, args.out, args.map, tasks=args.task, comparisons=others)})
    elif op == "reveal":
        others = [Ledger(Path(path), readonly=True) for path in args.compare_db or []]
        write_new(args.out, reveal(db, args.map, args.scores, comparisons=others))


def print_plan(plan):
    estimate = {}
    for j in plan["jobs"]:
        if j["reservation"] is not None and not j["blocked"]:
            cur = j["currency"]
            estimate[cur] = estimate.get(cur, 0) + j["reservation"] * (1 + plan["retries"])
    per_provider = {}
    for j in plan["jobs"]:
        if j["blocked"]:
            continue
        provider = j["model"]["provider"]
        key = (provider, j["currency"])
        counts = per_provider.setdefault(key, {"reserve": 0, "requests": 0})
        counts["reserve"] += (j["reservation"] or 0) * (1 + plan["retries"])
        counts["requests"] += j["task"]["requests"] * (1 + plan["retries"])
    emit({"plan_sha256": digest(canonical(plan)), "mode": plan["mode"], "retries": plan["retries"],
          "worst_positive_reservations": {k: readable(v) for k, v in estimate.items()},
          "providers": [{"provider": k[0], "currency": k[1], "reserved": readable(v["reserve"]),
                         "request_cap_including_retry": v["requests"]} for k, v in per_provider.items()],
          "jobs": [{"id": j["id"], "provider": j["model"]["provider"], "currency": j["currency"],
                    "reserve": readable(j["reservation"]), "blocked": j["blocked"]} for j in plan["jobs"]]})


def status(db):
    plan = db.meta("plan")
    all_ = db.allocation()
    return {"mode": plan["mode"], "charged": readable(all_["charged"]), "charge_or_hold": readable(all_["used"]),
            "unknown_attempts": all_["unknown"], "jobs": [
                {"id": j["id"], "blocked": j["blocked"], "attempts": [
                    {"id": a["id"], "status": a["state"], "seq": a["seq"]} for a in db.attempts(j["id"])
                ]} for j in plan["jobs"]
            ]}


def simulate(db, args):
    plan = db.meta("plan")
    verify_bundle(db, args.bundle)
    require(args.job is None or args.job in {j["id"] for j in plan["jobs"]}, "unknown job selection")
    result = []
    for job in plan["jobs"]:
        jid = job["id"]
        if args.job is not None and jid != args.job:
            continue
        attempts = db.attempts(jid)
        if attempts and (attempts[-1]["state"] not in {"transient", "no_request"}
                         or len(attempts) >= 1 + plan["retries"]):
            continue
        if job["blocked"]:
            result.append({"job": jid, "blocked": job["blocked"]})
            continue
        try:
            ticket = prepare(db, args.bundle, args.workspaces, jid)
        except ValueError as exc:
            result.append({"job": jid, "blocked": str(exc)})
            continue
        state = execute(db, ticket, fault=args.fault)
        result.append({"job": jid, "status": state})
    emit(result)


if __name__ == "__main__":
    try:
        run()
    except (ValueError, KeyError, OSError, TypeError, sqlite3.IntegrityError) as exc:
        raise SystemExit(f"M22: {exc}") from None
