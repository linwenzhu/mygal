"""Entirely offline regression for plans, private material, and accounting."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import csv
import json
from pathlib import Path
import sys
import tempfile
from threading import Barrier
import unittest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "tools"))
from common import canonical, data, digest, EvalError, file_hash, new_private_dir, write_new
from assessment import blind, metrics, reveal, review_scores, safe_export, score_import, totals
from dsh_events import summarize
from fixture import bundle, freeze, private_expected
from ledger import Ledger, create_plan, prepare
from mock import execute, output
from models import estimate, model_rows, normalized_usage, readable, reserve


class M22(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.bundle, self.vault = self.root / "bundle", self.root / "vault"
        self.fingerprint = freeze(self.bundle, self.vault, seed=77)
        self.root_work = new_private_dir(self.root / "workspaces")
        self.models = HOME / "fixtures/mock-models.json"
        self.mock = data(self.models)
        self.registered = model_rows(self.mock)
        self.truth = private_expected(self.vault, self.fingerprint)

    def ledger(self, *, tids=None, mids=None, budget="8", spec=None, mode="mock"):
        label = "run-" + str(len(list(self.root.glob("run-*"))))
        plan = create_plan(self.bundle, spec or self.models, task_ids=tids, model_ids=mids, mode=mode)
        approval = None
        if budget is not None:
            approval = self.root / (label + ".json")
            providers = {job["model"]["provider"]: budget for job in plan["jobs"]}
            write_new(approval, {"plan_sha256": digest(canonical(plan)), "currency": "CNY", "total": budget,
                                 "approval_ref": "synthetic-unit-test", "providers": providers, "limits": {}})
        result = Ledger.create(self.root / label, plan, approval)
        self.addCleanup(result.db.close)
        return result

    def ready(self, db, jid):
        return prepare(db, self.bundle, self.root_work, jid)

    def receipt(self, db, ticket, *, request="synthetic-request", state="ok", spend="0.001"):
        job = db.job(db.get_attempt(ticket["attempt"])["job"])
        workspace = Path(ticket["workspace"])
        raw = canonical(output(job["task"]["kind"], data(workspace / "inputs/case.json"), job["model"], workspace))
        write_new(workspace / "result.json", raw)
        return {"backend": "mock", "provider": ticket["provider"], "requested_model": ticket["model"],
                "returned_model": ticket["model"], "harness_version": "mock-1",
                "session_id": "session-" + ticket["attempt"], "context": ticket["context"],
                "fresh_session": True, "delegated": False, "status": state,
                "request_ids": [request], "billing_currency": "CNY",
                "actual_cost": spend, "billing_evidence": "mock" if spend is not None else None,
                "tools": [], "skill_loads": [], "output_sha256": digest(raw)}

    def test_bundle_same_seed_and_truth_isolation(self):
        other, truth = self.root / "clone", self.root / "truth2"
        self.assertEqual(self.fingerprint, freeze(other, truth, seed=77))
        self.assertEqual(data(self.vault / "expected.json"), data(truth / "expected.json"))
        with self.assertRaisesRegex(EvalError, "outside"):
            freeze(self.root / "bad", self.root / "bad/private")
        study = data(self.bundle / "T03/inputs/case.json")
        self.assertNotIn("issues", study)
        self.assertNotIn("seed", study)
        db = self.ledger(tids=["T03"])
        ticket = self.ready(db, "T03__sample-a")
        tree = list(Path(ticket["workspace"]).rglob("*"))
        self.assertFalse(any(p.name in {"expected.json", "ledger.sqlite", "fixtures-lock.json"} for p in tree))
        with self.assertRaisesRegex(EvalError, "evaluator private"):
            prepare(db, self.bundle, new_private_dir(self.vault / "bad"), "T03__sample-b")

    def test_model_addition_and_vision_gate(self):
        added = deepcopy(self.mock["models"][1])
        added.update(id="future-provider-2030", request_model="brand-new-synthetic")
        path = self.root / "models.json"
        write_new(path, {"models": [*self.mock["models"], added]})
        plan = create_plan(self.bundle, path, model_ids=[added["id"]], task_ids=["T01", "T06"])
        self.assertEqual(len(plan["jobs"]), 2)
        self.assertFalse(plan["jobs"][0]["blocked"])
        self.assertIn("capability", plan["jobs"][1]["blocked"][0])

    def test_unapproved_and_insufficient_budget(self):
        for budget, message in ((None, "no approved"), ("0.00000001", "budget exhausted")):
            with self.subTest(budget=budget):
                db = self.ledger(tids=["T01"], budget=budget)
                with self.assertRaisesRegex(EvalError, message):
                    self.ready(db, "T01__sample-a")
                self.assertFalse(db.attempts("T01__sample-a"))

    def test_missing_rate_or_cap_is_blocked(self):
        changed = deepcopy(self.mock)
        changed["models"][0]["pricing"] = None
        changed["models"][1]["max_requests"] = None
        p = self.root / "unknown.json"
        write_new(p, changed)
        plan = create_plan(self.bundle, p, task_ids=["T01"])
        self.assertTrue(all(j["reservation"] is None and j["blocked"] for j in plan["jobs"]))

    def test_approval_does_not_accept_plan_tampering(self):
        d = create_plan(self.bundle, self.models, task_ids=["T01"])
        d["jobs"][0]["reservation"] = 0
        with self.assertRaisesRegex(EvalError, "reservation changed"):
            Ledger.create(self.root / "tampered", d)

    def test_authorizes_only_declared_provider_currency(self):
        db = self.ledger(tids=["T01"])
        ticket = self.ready(db, "T01__sample-a")
        fake = self.receipt(db, ticket)
        fake["billing_currency"] = "USD"
        with self.assertRaisesRegex(EvalError, "currency"):
            db.settle(ticket["attempt"], fake, Path(ticket["workspace"]))
        self.assertEqual(db.get_attempt(ticket["attempt"])["state"], "running")

    def test_unknown_keeps_provider_hold_and_stops_retry(self):
        db = self.ledger(tids=["T01", "T02"])
        first = self.ready(db, "T01__sample-a")
        self.assertEqual(execute(db, first, fault="timeout"), "unknown")
        self.assertEqual(db.allocation()["used"], db.job("T01__sample-a")["reservation"])
        with self.assertRaisesRegex(EvalError, "unresolved"):
            self.ready(db, "T02__sample-a")
        with self.assertRaisesRegex(EvalError, "terminal"):
            self.ready(db, "T01__sample-a")
        next_ = self.ready(db, "T02__sample-b")
        self.assertEqual(execute(db, next_), "ok")

    def test_transient_only_one_retry_and_reopen(self):
        db = self.ledger(tids=["T01"])
        ticket = self.ready(db, "T01__sample-a")
        self.assertEqual(execute(db, ticket, fault="transient"), "transient")
        self.assertEqual(db.allocation()["charged"], 0)
        resumed = Ledger(db.root)
        self.addCleanup(resumed.db.close)
        second = self.ready(resumed, "T01__sample-a")
        self.assertEqual(execute(resumed, second, fault="transient"), "transient")
        with self.assertRaisesRegex(EvalError, "retry limit"):
            self.ready(resumed, "T01__sample-a")

    def test_receipt_is_idempotent_and_request_has_one_owner(self):
        db = self.ledger(tids=["T01", "T02"])
        first = self.ready(db, "T01__sample-a")
        receipt = self.receipt(db, first)
        self.assertEqual(db.settle(first["attempt"], receipt, Path(first["workspace"])), "ok")
        self.assertEqual(db.settle(first["attempt"], receipt, Path(first["workspace"])), "ok")
        another = self.ready(db, "T02__sample-a")
        duplicate = self.receipt(db, another)
        with self.assertRaisesRegex(EvalError, "already counted"):
            db.settle(another["attempt"], duplicate, Path(another["workspace"]))
        self.assertEqual(readable(db.allocation()["charged"]), "0.001")

    def test_unknown_reconciliation_may_not_drop_request_ids(self):
        db = self.ledger(tids=["T01"])
        turn = self.ready(db, "T01__sample-a")
        receipt = self.receipt(db, turn, state="timeout", spend=None)
        self.assertEqual(db.settle(turn["attempt"], receipt, Path(turn["workspace"])), "unknown")
        receipt.update(status="ok", actual_cost="0.001", billing_evidence="mock", request_ids=["different"])
        with self.assertRaisesRegex(EvalError, "include all prior"):
            db.settle(turn["attempt"], receipt, Path(turn["workspace"]))
        receipt["request_ids"] = ["synthetic-request"]
        self.assertEqual(db.settle(turn["attempt"], receipt, Path(turn["workspace"])), "ok")

    def test_realized_overrun_remains_charged_and_blocks_provider(self):
        db = self.ledger(tids=["T01", "T02"])
        ticket = self.ready(db, "T01__sample-a")
        fake = self.receipt(db, ticket, spend="0.50")
        self.assertEqual(db.settle(ticket["attempt"], fake, Path(ticket["workspace"])), "unknown")
        self.assertEqual(readable(db.allocation()["charged"]), "0.5")
        with self.assertRaisesRegex(EvalError, "unresolved"):
            self.ready(db, "T02__sample-a")

    def test_concurrent_start_does_not_double_reserve(self):
        db = self.ledger(tids=["T01", "T02"])
        barrier = Barrier(2)

        def start(job):
            other = Ledger(db.root)
            try:
                barrier.wait(timeout=5)
                return self.ready(other, job)
            except EvalError as exc:
                return str(exc)
            finally:
                other.db.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            outcomes = list(executor.map(start, ["T01__sample-a", "T02__sample-b"]))
        self.assertEqual(sum(isinstance(x, dict) for x in outcomes), 1)
        self.assertIn("another attempt", next(x for x in outcomes if isinstance(x, str)))

    def test_counts_never_charge_cache_or_reasoning_twice(self):
        rate = self.registered["sample-a"]["pricing"]
        _, buckets = normalized_usage({"input": 1000, "output": 100, "cache_read": 400,
                                       "cache_write": 100, "reasoning": 40}, rate)
        self.assertEqual(buckets, {"uncached": 500, "cache_read": 400, "cache_write": 100,
                                  "output": 60, "reasoning": 40})
        self.assertEqual(readable(estimate(buckets, rate)), "0.00086")
        _, unknown = normalized_usage({"input": 1000, "output": 100}, rate)
        self.assertIsNone(estimate(unknown, rate))
        with self.assertRaisesRegex(EvalError, "smaller than cache"):
            normalized_usage({"input": 100, "cache_read": 120, "cache_write": 0}, rate)

    def test_disclosure_session_and_wrong_model_are_quarantined(self):
        for fault, expected in (("disclosure", "disclosure"), ("session", "contaminated"), ("model", "mismatch")):
            with self.subTest(fault=fault):
                db = self.ledger(tids=["T01"])
                ticket = self.ready(db, "T01__sample-a")
                self.assertEqual(execute(db, ticket, fault=fault), expected)
                row = db.get_attempt(ticket["attempt"])
                self.assertIsNone(row["output"])
                self.assertNotIn("synthetic-test-value", row["evidence"])

    def test_shared_session_context_and_unexpected_workspace_writes(self):
        db = self.ledger(tids=["T01", "T02"])
        first = self.ready(db, "T01__sample-a")
        r1 = self.receipt(db, first)
        db.settle(first["attempt"], r1, Path(first["workspace"]))
        turn = self.ready(db, "T02__sample-a")
        r2 = self.receipt(db, turn, request="other-id")
        r2["session_id"] = r1["session_id"]
        self.assertEqual(db.settle(turn["attempt"], r2, Path(turn["workspace"])), "contaminated")
        third = self.ready(db, "T01__sample-b")
        dest = Path(third["workspace"])
        write_new(dest / "unexpected.txt", b"modified")
        self.assertEqual(execute(db, third), "contaminated")

    def test_review_rules_formula_denominators_and_duplicate_claims(self):
        truth = {"issues": [{"location": "L1", "category": "time", "severe": True}]}
        row = {"location": "L1", "category": "time", "evidence": "两处钟点", "fix": "保留十点", "severe": True}
        scores = review_scores({"issues": [row, row]}, truth, "review", {"L1"})
        self.assertEqual((scores["tp"], scores["fp"], scores["fn"]), (1, 1, 0))
        self.assertEqual(scores["precision"], .5)
        empty = review_scores({"issues": []}, truth, "review", {"L1"})
        self.assertIsNone(empty["precision"])
        self.assertEqual(empty["missed_severe"], 1)

    def test_blind_raw_bytes_scoring_and_reveal_are_separate(self):
        db = self.ledger(tids=["T01"])
        for model in ("sample-a", "sample-b"):
            self.assertEqual(execute(db, self.ready(db, f"T01__{model}")), "ok")
        author, private = self.root / "author", self.vault / "map.json"
        self.assertEqual(blind(db, self.bundle, author, private), 2)
        self.assertNotIn("sample-", (author / "README.md").read_text())
        self.assertFalse((author / "map.json").exists())
        for cid, detail in data(private)["candidates"].items():
            self.assertEqual(file_hash(author / f"{cid}.json"), detail["hash"])
        out = self.vault / "scores.json"
        with self.assertRaisesRegex(EvalError, "fill every score"):
            score_import(private, author / "scores.csv", out)
        with (author / "scores.csv").open(newline="") as f:
            reader = csv.DictReader(f)
            headers, rows = reader.fieldnames, list(reader)
        scored = self.root / "scored.csv"
        with scored.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows([{**row, "score_0_to_100": "87", "severe_error": "无"} for row in rows])
        score_import(private, scored, out)
        self.assertEqual(len(reveal(db, private, out)), 2)
        export = json.dumps(safe_export(db))
        self.assertNotIn("sample-", export)
        self.assertNotIn("87", export)

    def test_incremental_comparison_reuses_completed_original_experiment(self):
        new = self.ledger(tids=["T01"], mids=["sample-b"])
        old = self.ledger(tids=["T01"], mids=["sample-a"])
        execute(old, self.ready(old, "T01__sample-a"))
        execute(new, self.ready(new, "T01__sample-b"))
        previous = Ledger(old.root, readonly=True)
        self.addCleanup(previous.db.close)
        author = self.root / "author"
        self.assertEqual(blind(new, self.bundle, author, self.vault / "incremental-map.json",
                               comparisons=[previous]), 2)

    def test_authored_crlf_bytes_are_preserved(self):
        db = self.ledger(tids=["T01"])
        ticket = self.ready(db, "T01__sample-a")
        receipt = self.receipt(db, ticket)
        path = Path(ticket["workspace"]) / "result.json"
        raw = path.read_bytes().replace(b"\n", b"\r\n")
        path.write_bytes(raw)
        receipt["output_sha256"] = digest(raw)
        self.assertEqual(db.settle(ticket["attempt"], receipt, path.parent), "ok")
        self.assertEqual(db.get_attempt(ticket["attempt"])["output"], raw)

    def test_blind_refuses_identity_not_rewriting_content(self):
        db = self.ledger(tids=["T01"])
        first = self.ready(db, "T01__sample-a")
        workspace = Path(first["workspace"])
        fake = self.receipt(db, first)
        raw = canonical({"beats": [{"id": "a", "text": "sample-beta"}]})
        (workspace / "result.json").write_bytes(raw)
        fake["output_sha256"] = digest(raw)
        db.settle(first["attempt"], fake, workspace)
        execute(db, self.ready(db, "T01__sample-b"))
        with self.assertRaisesRegex(EvalError, "identity marker"):
            blind(db, self.bundle, self.root / "author", self.vault / "map.json")

    def test_pricing_metadata_cannot_contain_secret_urls(self):
        changed = deepcopy(self.mock)
        changed["models"][0]["endpoint"] = "https://example.invalid/" + "sk-" + "synthetic-project-123456/profile"
        with self.assertRaisesRegex(EvalError, "credential"):
            model_rows(changed)

    def test_native_summary_ignores_text_thinking_and_arguments(self):
        events = self.root / "dsh.jsonl"
        payloads = [
            {"type": "session", "sessionId": "test-session", "cwd": "/private/path"},
            {"type": "status", "phase": "turn_start", "turn": 1},
            {"type": "thinking", "text": "sk-" + "synthetic-secret-abcdef"},
            {"type": "tool_call", "callId": "t1", "tool": "read_file", "input": {"secret": "s"}},
            {"type": "tool_result", "callId": "t1", "status": "completed", "result": "sensitive"},
            {"type": "status", "phase": "step_end", "turn": 1, "step": 1,
             "usage": {"inputTokens": 120, "outputTokens": 33, "cacheReadTokens": 48}},
            {"type": "status", "phase": "step_end", "turn": 1, "step": 2,
             "usage": {"inputTokens": 22, "outputTokens": 40}},
            {"type": "final", "sessionId": "test-session", "reason": {"kind": "completed"}, "text": "private prose"},
        ]
        write_new(events, b"".join(map(canonical, payloads)))
        ans = summarize(events)
        self.assertEqual(ans["usage"]["input"], 142)
        self.assertIsNone(ans["usage"]["cache_read"])
        self.assertEqual(ans["tool_success_count"], 1)
        self.assertNotIn("secret", json.dumps(ans))
        self.assertNotIn("/private", json.dumps(ans))

    def test_r0_tool_and_unknown_totals(self):
        db = self.ledger(tids=["R0-TOOLS", "T07"])
        for tid in ("R0-TOOLS", "T07"):
            self.assertEqual(execute(db, self.ready(db, f"{tid}__sample-a")), "ok")
        rows = metrics(db, self.truth, self.bundle)
        self.assertTrue(all(row["output_match"] and row["recovered"] for row in rows))
        self.assertEqual(totals(rows)[0]["input_tokens"]["total"], 600)
        rows[0]["input_tokens"] = None
        self.assertIsNone(totals(rows)[0]["input_tokens"]["total"])

    def test_portable_skill_lock_and_provenance(self):
        folder = self.root / "copy"
        folder.mkdir()
        skill = folder / "portable-scoring"
        skill.mkdir()
        f = skill / "SKILL.md"
        f.write_text("---\nname: portable-scoring\ndescription: Synthetic check.\n---\n")
        manifest = folder / "manifest.json"
        write_new(manifest, {"T01": {"portable-scoring": {"SKILL.md": file_hash(f)}}})
        staged, private = self.root / "staged", self.root / "answer-staged"
        freeze(staged, private, seed=1, skills_manifest=manifest)
        record = bundle(staged)["tasks"]["T01"]
        self.assertEqual(record["skills"], ["portable-scoring"])
        self.assertIn(".agents/skills/portable-scoring/SKILL.md", record["files"])
        f.write_text("changed")
        with self.assertRaisesRegex(EvalError, "differs from pinned"):
            freeze(self.root / "bad-stage", self.root / "bad-truth", skills_manifest=manifest)



class ManualDSH(unittest.TestCase):
    def test_positive_approval_and_r0_prerequisites_offline(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            package, truth = root / "package", root / "truth"
            freeze(package, truth, seed=19)
            inventory = data(HOME / "fixtures/mock-models.json")
            model = inventory["models"][0]
            model.update(status="verified", endpoint_type="native", harness_version="0.2.2-rc.5",
                         capability_source="https://docs.example.invalid/capabilities")
            model["pricing"]["source"] = "https://docs.example.invalid/pricing"
            profiles = root / "profiles.json"
            write_new(profiles, {"models":[model]})
            plan = create_plan(package, profiles, task_ids=["R0-TEXT","T01"], mode="manual-dsh")
            approved, workspaces = root / "approved.json", new_private_dir(root / "workspaces")
            write_new(approved, {"plan_sha256": digest(canonical(plan)), "currency": "CNY", "total": "1",
                                 "providers": {"mock-source": "1"}, "approval_ref": "synthetic-paper-exercise",
                                 "limits": {"mock-source": "Simulated bounded provider profile"}})
            db = Ledger.create(root / "db", plan, approved)
            try:
                with self.assertRaisesRegex(EvalError, "R0-TEXT not completed"):
                    prepare(db, package, workspaces, "T01__sample-a")
                ticket = prepare(db, package, workspaces, "R0-TEXT__sample-a")
                ws = Path(ticket["workspace"])
                source = data(ws / "inputs/case.json")
                raw = canonical({"code": source["code"], "answer": "关窗前检查锁扣。"})
                write_new(ws / "result.json", raw)
                report = {
                    "backend": "dsh", "provider": ticket["provider"], "requested_model": ticket["model"],
                    "returned_model": ticket["model"], "harness_version": model["harness_version"],
                    "context": ticket["context"], "session_id": "synthetic-Dsh-session",
                    "fresh_session": True, "delegated": False, "status": "ok", "request_ids": ["synthetic-R0"],
                    "billing_currency": "CNY", "actual_cost": "0.001", "billing_evidence": "provider_statement",
                    "usage_format": "dsh_disjoint", "tools": [], "skill_loads": [], "output_sha256": digest(raw),
                    "usage": {"input": 300, "output": 90, "cache_read": 10, "cache_write": 0, "reasoning": 40}
                }
                self.assertEqual(db.settle(ticket["attempt"], report, ws), "ok")
                self.assertIn("attempt", prepare(db, package, workspaces, "T01__sample-a"))
            finally:
                db.db.close()


if __name__ == "__main__":
    unittest.main()
