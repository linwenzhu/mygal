"""Reproducible synthetic end-to-end dry run. Never contacts a provider."""

import argparse
from pathlib import Path

from assessment import blind, metrics, safe_export, totals
from common import ROOT, canonical, data, digest, new_private_dir, write_new
from fixture import freeze, private_expected
from ledger import Ledger, create_plan, prepare
from mock import execute


def demo(out, m21, runtime):
    new_private_dir(out)
    package, vault, workspace = out / "bundle", out / "vault", new_private_dir(out / "workspaces")
    package_digest = freeze(package, vault, seed=7421)
    selected = [t["id"] for t in data(ROOT / "fixtures/tasks.json")["tasks"]]
    plan = create_plan(package, ROOT / "fixtures/mock-models.json", task_ids=selected)
    approval = out / "mock-approval.json"
    write_new(approval, {"plan_sha256": digest(canonical(plan)), "currency": "CNY", "total": "10",
                         "providers": {"mock-source": "5", "mock-other": "5"}, "limits": {},
                         "approval_ref": "synthetic-budget-only"})
    db = Ledger.create(out / "ledger", plan, approval)

    first = prepare(db, package, workspace, "T03__sample-a")
    assert execute(db, first, fault="transient") == "transient"
    db.db.close()
    db = Ledger(out / "ledger")
    try:
        for job in plan["jobs"]:
            if job["blocked"]:
                continue
            assert execute(db, prepare(db, package, workspace, job["id"])) == "ok"

        truth = private_expected(vault, package_digest)
        rows = metrics(db, truth, package, m21, runtime)
        assert all(r.get("code_exact") for r in rows if r["task"] == "R0-TEXT")
        assert all(r.get("output_match") for r in rows if r["task"] in {"T07", "R0-TOOLS"})
        assert all(r.get("fixed_constraints_exact") for r in rows if r["task"] in {"T01", "T01B"})
        assert all(r.get("length_pass") for r in rows if r["task"] in {"T02", "T02B"})
        if m21:
            assert all(r.get("structure") == "pass" for r in rows if r["task"] == "T05")
        assert len(rows) == 25
        candidates = blind(db, package, out / "author-packet", vault / "anonymous-map.json")
        assert candidates == 8
        write_new(vault / "metrics-private.json", rows)
        write_new(vault / "totals-private.json", totals(rows))
        report = {"mode": "mock", "real_requests": 0, "real_cost": "0",
                  "simulated_jobs_completed": sum(r["status"] == "ok" for r in rows),
                  "vision_capability_blocks": sum(bool(job["blocked"]) for job in plan["jobs"]),
                  "confirmed_transient_retries": 1, "blind_candidates": candidates,
                  "m21_structure_checks": sum(r.get("structure") == "pass" for r in rows),
                  "author_graded": False, "aggregate": safe_export(db)["rows"]}
        write_new(out / "sanitized-evidence.json", report)
        return report
    finally:
        db.db.close()


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--m21", type=Path)
    parser.add_argument("--runtime", type=Path)
    args = parser.parse_args()
    if (args.m21 is None) != (args.runtime is None):
        parser.error("use --m21 and --runtime together")
    print(json.dumps(demo(args.out, args.m21, args.runtime), ensure_ascii=False, indent=2))
