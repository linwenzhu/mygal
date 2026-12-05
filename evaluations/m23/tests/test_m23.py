import csv
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from m23 import (MODES, ROOT, SEED, SKILLS, TASKS, init, check_pack, check_plan, freeze, make_plan, mock_run, native_proof,
                 packet, reveal_scores, settle)
from assessment import TOTAL_SCORE_FIELDS, score_import
from common import EvalError, data, file_hash, new_private_dir, write_new
from ledger import prepare


class M23Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name).resolve()
        cls.mygal = ROOT.parents[1]
        cls.oh_story = Path(sys.argv[1]).resolve() if __name__ == "__main__" else cls.mygal.parent / "upstream-oh-story"
        cls.packs = {}
        for mode in MODES:
            p, v = cls.root / (mode + "-pack"), cls.root / (mode + "-vault")
            freeze(p, v, cls.mygal, cls.oh_story, mode)
            cls.packs[mode] = p

    def stage(self, mode="native", models=None, plan_mode="mock"):
        local = Path(tempfile.mkdtemp(dir=self.root))
        self.p = self.packs[mode]
        self.w = new_private_dir(local / "work")
        self.v = new_private_dir(local / "vault")
        self.a = new_private_dir(local / "artifacts")
        self.author = local / "author"
        self.plan = make_plan(self.p, models or ROOT / "fixtures/mock-models.json", plan_mode)
        self.db = init(local / "ledger", self.plan, self.p)
        self.addCleanup(self.db.db.close)
        return local

    def adjust_models(self, local, edit):
        models = data(ROOT / "fixtures/mock-models.json")
        edit(models["models"])
        file = local / "models-adjusted.json"
        write_new(file, models)
        return file

    def test_locked_two_questions_and_separate_skill_modes(self):
        native, native_sha = check_pack(self.packs["native"])
        fallback, read_sha = check_pack(self.packs["read"])
        self.assertNotEqual(native_sha, read_sha)
        self.assertEqual(set(native["tasks"]), set(TASKS))
        self.assertEqual([native["tasks"][t]["skills"] for t in TASKS], [list(SKILLS)] * 2)
        for task in TASKS:
            self.assertEqual(native["tasks"][task]["files"]["inputs/case.json"],
                             fallback["tasks"][task]["files"]["inputs/case.json"])
            self.assertIn("/mygal-avg /story-short-write", (self.packs["native"] / task / "task.md").read_text())
            self.assertFalse((self.packs["read"] / task / ".agents").exists())

    def test_six_jobs_fixed_single_submission_and_resume(self):
        self.stage()
        self.assertEqual(len(self.plan["jobs"]), 6)
        self.assertEqual(self.plan["retries"], 0)
        self.assertEqual(self.plan["schedule_seed"], SEED)
        self.assertEqual(self.plan, make_plan(self.p, ROOT / "fixtures/mock-models.json", "mock"))
        with self.assertRaisesRegex(EvalError, "order differs"):
            check_plan({**self.plan, "jobs": self.plan["jobs"][::-1]}, self.p)
        result = mock_run(self.db, self.p, self.w, self.a)
        self.assertEqual(set(result.values()), {"ok"})
        self.assertEqual(mock_run(self.db, self.p, self.w, self.a), result)
        self.assertTrue(all(len(self.db.attempts(j["id"])) == 1 for j in self.plan["jobs"]))

    def test_more_than_three_or_duplicate_routes_refused(self):
        local = self.stage()
        duplicate = self.adjust_models(local, lambda rows: rows.append({**rows[0], "id": "sample-four"}))
        with self.assertRaisesRegex(EvalError, "at most three"):
            make_plan(self.p, duplicate, "mock")

    def test_pending_actual_unknown_prices_stay_blocked(self):
        self.stage(models=ROOT / "fixtures/candidates.json", plan_mode="manual-dsh")
        self.assertEqual(self.db.meta("budget")["total"], 0)
        self.assertTrue(all(j["reservation"] is None and len(j["blocked"]) == 2 for j in self.plan["jobs"]))
        with self.assertRaisesRegex(EvalError, "not verified"):
            prepare(self.db, self.p, self.w, self.plan["jobs"][0]["id"])
        self.assertFalse(list(self.w.iterdir()))

    def test_known_official_shaped_pricing_still_requires_new_author_approval(self):
        local = self.stage()
        def edit(rows):
            for row in rows:
                row.update(status="verified", endpoint_type="native", capability_source="https://caps.example.invalid")
                row["pricing"]["source"] = "https://rates.example.invalid"
        profiles = self.adjust_models(local, edit)
        self.stage(models=profiles, plan_mode="manual-dsh")
        self.assertTrue(all(row["reservation"] for row in self.plan["jobs"]))
        with self.assertRaisesRegex(EvalError, "no approved currency"):
            prepare(self.db, self.p, self.w, self.plan["jobs"][0]["id"])
        self.assertEqual(self.db.meta("budget")["total"], 0)

    def test_insufficient_mock_budget_stops_pre_reservation(self):
        local = self.stage()
        def edit(rows):
            for row in rows:
                row["pricing"]["rates"] = dict.fromkeys(row["pricing"]["rates"], "200")
        profiles = self.adjust_models(local, edit)
        self.stage(models=profiles)
        with self.assertRaisesRegex(EvalError, "budget exhausted"):
            mock_run(self.db, self.p, self.w, self.a)
        self.assertFalse(list(self.w.iterdir()))

    def test_duplicate_attempt_and_unknown_resume_keep_hold(self):
        self.stage()
        result = mock_run(self.db, self.p, self.w, self.a, "timeout")
        first = self.plan["jobs"][0]["id"]
        self.assertEqual(result, {first: "unknown"})
        with self.assertRaisesRegex(EvalError, "active or terminal"):
            prepare(self.db, self.p, self.w, first)
        self.assertEqual(mock_run(self.db, self.p, self.w, self.a), result)
        self.assertGreater(self.db.allocation()["used"], 0)
        self.assertEqual(self.db.allocation()["unknown"], 1)

    def test_delegation_is_classed_contaminated_and_first_bytes_stay_private(self):
        self.stage()
        states = mock_run(self.db, self.p, self.w, self.a, "delegated")
        first = self.db.attempts(self.plan["jobs"][0]["id"])[0]
        self.assertEqual(states[first["job"]], "contaminated")
        self.assertTrue((self.a / first["id"] / "original.txt").is_file())
        self.assertEqual(packet(self.db, self.p, self.author, self.v / "map.json", self.v / "exclusions.json"), 5)

    def test_identity_and_short_drafts_are_screened_without_editing_bytes(self):
        for fault, cause in (("self-report", "identity_or_disclosure"), ("short", "quality_failure_length")):
            with self.subTest(fault=fault):
                self.stage()
                mock_run(self.db, self.p, self.w, self.a, fault)
                muted = self.db.attempts(self.plan["jobs"][0]["id"])[0]
                self.assertEqual(packet(self.db, self.p, self.author, self.v / "map.json", self.v / "exclusions.json"), 5)
                excluded = data(self.v / "exclusions.json")["exclusions"]
                self.assertEqual(excluded[0]["reason"], cause)
                self.assertEqual(excluded[0]["sha256"], file_hash(self.a / muted["id"] / "original.txt"))
                self.assertNotIn(muted["output_hash"], [file_hash(x) for x in self.author.glob("B-*.json")])

    def test_anonymous_raw_bytes_scores_lock_and_separate_reveal(self):
        self.stage("read")
        mock_run(self.db, self.p, self.w, self.a)
        mapping = self.v / "map.json"
        self.assertEqual(packet(self.db, self.p, self.author, mapping, self.v / "exclusions.json"), 6)
        with (self.author / "scores.csv").open(newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(tuple(reader.fieldnames), TOTAL_SCORE_FIELDS)
            entries = list(reader)
        self.assertNotIn(mapping.name, {p.name for p in self.author.iterdir()})
        for row in entries:
            cid = row["candidate_id"]
            raw = self.author / (cid + ".json")
            self.assertEqual(file_hash(raw), data(mapping)["candidates"][cid]["hash"])
            row["score_0_to_100"] = "75"
        returned = self.v / "author.csv"
        with returned.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, TOTAL_SCORE_FIELDS)
            writer.writeheader()
            writer.writerows(entries)
        scores, lock = self.v / "score.json", self.v / "lock.json"
        score_import(mapping, returned, scores, total_only=True)
        write_new(lock, {"scores_sha256": file_hash(scores), "map_sha256": file_hash(mapping)})
        self.assertTrue(reveal_scores(self.db, mapping, scores, lock)["sort_by_mean"])
        scores.write_text("{}")
        with self.assertRaisesRegex(EvalError, "immutable import lock"):
            reveal_scores(self.db, mapping, scores, lock)

    def test_proof_requires_full_native_instruction_body(self):
        self.stage()
        work = self.p / TASKS[0]
        ev = []
        for i, name in enumerate(SKILLS):
            body = (work / ".agents/skills" / name / "SKILL.md").read_text().split("\n---\n", 1)[1].strip()
            ev.append({"seq": i, "type": "user/message", "data": {"source": {"kind": "skill-invocation",
                       "form": "instructions", "name": name},
                       "content": [{"type": "text", "text": f"\n<skill_instructions>\n{body}\n</skill_instructions>\n"}]}})
        file = self.v / "events.json"
        write_new(file, ev)
        self.assertEqual(set(native_proof(work, file)), set(SKILLS))
        ev[0]["data"]["content"][0]["text"] = "/mygal-avg"
        bad = self.v / "bad-events.json"
        write_new(bad, ev)
        with self.assertRaisesRegex(EvalError, "instruction body differs"):
            native_proof(work, bad)

    def test_manual_reimport_cannot_change_original(self):
        self.stage()
        mock_run(self.db, self.p, self.w, self.a)
        row = self.db.attempts(self.plan["jobs"][0]["id"])[0]
        vault = self.a / row["id"]
        saved = data(next(vault.glob("*.json")))
        ticket = {"attempt": row["id"], "workspace": row["workspace"], "context": saved["receipt"]["context"]}
        raw = vault / "original.txt"
        self.assertEqual(settle(self.db, ticket, raw, saved["receipt"], saved["m23"], self.a), "ok")
        altered = vault / "altered.txt"
        write_new(altered, raw.read_bytes() + b"\n")
        forged = {**saved["receipt"], "output_sha256": file_hash(altered)}
        with self.assertRaisesRegex(EvalError, "already frozen"):
            settle(self.db, ticket, altered, forged, saved["m23"], self.a)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("pass the pinned Oh Story Git checkout")
    unittest.main(argv=[sys.argv[0]], verbosity=2)
