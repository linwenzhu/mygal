"""M25 structural, blame, privacy, recovery and repair regression tests."""
from copy import deepcopy
import os
from pathlib import Path
import sys

import pytest
import yaml

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "tools"))

from m25 import REPO, ingest, init, read_json, setup_workspace
from freeze import REFERENCE, SOURCE, digest, git_blob, json_bytes, runtime_export
from shared_repair import JOIN, reorder, repair_once
from story_gate import contaminate, dump, lines, load, review_report, revision, revision_facts, score_review

OH = Path(os.getenv("M25_OH", REPO.parent / "upstream-oh-story")).resolve()


@pytest.fixture(scope="module")
def base():
    return load(git_blob(REPO, "runtime", SOURCE))


def known_review(flawed, truth):
    output = []
    for key, problem in truth["known"].items():
        output.append(dict(id=key, kind="objective", severity=problem["severity"],
                           line_id=problem["line_id"], quote=problem["defect"],
                           conflict="合成冲突", suggestion="修正事实"))
    return review_report(output, flawed)


def test_objective_scoring_deduplicates_and_handles_unknowns(base):
    derived, truth = contaminate(base, 1)
    rows = known_review(derived, truth)[:2]
    rows += [dict(rows[0], id="duplicate"), dict(rows[0], id="U"), dict(rows[0], id="N"),
             dict(rows[0], id="FP"), dict(rows[0], id="S", kind="style")]
    decisions = {row["id"]: {"verdict": "known", "truth_id": row["id"], "notes": "证据"}
                 for row in rows[:2]}
    for key, verdict in (("duplicate", "known"), ("U", "unverified"), ("N", "new"),
                         ("FP", "false"), ("S", "style")):
        decisions[key] = dict(verdict=verdict, truth_id=rows[0]["id"], notes="独立判断")
    report = score_review(rows, truth, decisions)
    assert (report["tp"], report["fp"], report["fn"]) == (2, 1, 2)
    assert report["precision"] == 2 / 3 and report["recall"] == .5
    assert report["duplicate_hits"] == ["duplicate"]
    assert report["valid_new_outside_gold"] == ["N"]
    assert report["unverified"] == ["U"]
    assert all(key in report["missed"] for key in report["serious_missed"])


def test_reviews_require_verbatim_evidence_even_for_style(base):
    flawed, truth = contaminate(base, 1)
    rows = known_review(flawed, truth)
    rows[0]["quote"] = "this does not appear"
    with pytest.raises(ValueError, match="quote is missing"):
        review_report(rows, flawed)


def test_revision_allows_audited_prose_and_new_line_count(base):
    flawed, truth = contaminate(base, 1)
    report = known_review(flawed, truth)
    revised = deepcopy(base)
    issue = report[0]["line_id"]
    group = next(seg["lines"] for seg in revised["segments"]
                 if any(item["line_id"] == issue for item in seg["lines"]))
    i = next(i for i, item in enumerate(group) if item["line_id"] == issue)
    group.insert(i + 1, {"line_id": "SC001_R001", "type": "narration", "text": "我点了点头。"})
    result = revision(flawed, revised, report)
    assert result["strict_count"] == 49 and len(result["changed_or_removed_ids"]) == 4
    assert result["added_ids"] == ["SC001_R001"]
    summary = revision_facts(revised, report, result, truth, {})
    assert set(summary["known_defects"].values()) == {"matches_known_correction"}


@pytest.mark.parametrize("mutation", ["choice", "ending", "speaker", "unreviewed_line"])
def test_revision_refuses_unauthorized_plot(base, mutation):
    flawed, truth = contaminate(base, 1)
    report = known_review(flawed, truth)
    revised = deepcopy(base)
    if mutation == "choice":
        lines(revised)["SC001_L016"]["options"][0]["target"] = "sc001_return"
    elif mutation == "ending":
        revised["segments"][1]["next"] = "sc001_return"
    elif mutation == "speaker":
        lines(revised)["SC001_L041"]["character_id"] = "CHR_TEST_B"
    else:
        lines(revised)["SC001_L047"]["text"] = "我把磁带带回了家。"
    with pytest.raises(ValueError):
        revision(flawed, revised, report)


def synthesized_board():
    board = yaml.safe_load(git_blob(REPO, "dsh", REFERENCE))
    shot = next(x for x in board["shots"] if x["segment"] == "sc001_end")
    events = shot["events"]
    boundary, initial_expression, narration = events[:3]
    make = lambda kind, cid, **extra: dict(type=kind, character_id=cid, reason="固定收束",
                                            anchor_line_id="SC001_L040", **extra)
    events[:3] = [boundary, initial_expression,
                  make("expression", "CHR_TEST_A", asset_id="SPR_TEST_A_CASUAL_NEUTRAL"),
                  make("position", "CHR_TEST_A", position="left"),
                  make("position", "CHR_TEST_B", position="right"),
                  {"type": "stop_music", "fadeout": 1.0}, narration]
    # Give exactly one branch a different incoming expression. The boundary
    # exposes that difference until its shared static resets run.
    route = next(x for x in board["shots"] if x["segment"] == "sc001_return")
    route["events"].insert(0, dict(type="expression", character_id="CHR_TEST_A", reason="合成来路差异",
                                   anchor_line_id="SC001_L028", asset_id="SPR_TEST_A_CASUAL_SMILE"))
    return board, shot


def diagnostic(shot):
    return f"origin sc001_end/{shot['shot_id']}/event 1: {JOIN}"


@pytest.mark.parametrize("barrier", ["sound", "jump", "choice", "pause", "animation", "other_location", "wrong_anchor"])
def test_shared_repair_preserves_unsafe_barriers(barrier):
    board, shot = synthesized_board()
    message = diagnostic(shot)
    if barrier == "other_location":
        message = message.replace("event 1", "event 2")
    elif barrier == "wrong_anchor":
        shot["events"][1]["anchor_line_id"] = "SC001_L041"
    else:
        shot["events"].insert(2, {"type": barrier})
    with pytest.raises(ValueError):
        reorder(dump(board), message)


def test_repair_uses_actual_two_route_compile(tmp_path):
    board, shot = synthesized_board()
    raw = dump(board)
    original = tmp_path / "original.yaml"
    original.write_bytes(raw)
    runtime = runtime_export(REPO, tmp_path / "runtime")
    after = repair_once(runtime, runtime / SOURCE, original, tmp_path)
    report = read_json(tmp_path / "repair.json")
    assert report["routes_reconciled"] == 2 and report["operation_count"] == 1
    assert report["original_sha256"] == digest(raw) and original.read_bytes() == raw
    assert report["repaired_sha256"] == digest(after.read_bytes())
    assert yaml.safe_load(after.read_bytes())["shots"][-1]["events"][5]["type"] == "background"
    with pytest.raises(ValueError, match="already passes"):
        repair_once(runtime, runtime / SOURCE, after, tmp_path)


@pytest.mark.parametrize("mode", ["read", "native"])
def test_model_stage_isolated_and_same_input(tmp_path, mode):
    if not (OH / ".git").exists():
        pytest.skip("set M25_OH to a verified Oh Story clone")
    root = init(tmp_path / "lab", mode, control_seed=1)
    a = setup_workspace(root, "S", "review", OH)
    b = setup_workspace(root, "M", "review", OH)
    assert (a / "input-lock.json").read_bytes() == (b / "input-lock.json").read_bytes()
    names = {path.relative_to(a).as_posix() for path in a.rglob("*") if path.is_file()}
    assert all(not any(mark in name for mark in ("truth", "baseline", "review.json", "playtest", "anonymous")) for name in names)
    assert (a / "task.md").read_bytes().startswith(b"/story-review solo") == (mode == "native")
    bogus = tmp_path / "bad-report.json"
    bogus.write_bytes(b"{}")
    assert ingest(root, "S", "review", bogus)["status"] == "blocked"
    assert (root / "vault/S/review/raw").read_bytes() == b"{}"
    with pytest.raises(ValueError, match="not accepted"):
        setup_workspace(root, "S", "revision", OH)


def test_distinct_story_bytes_remain_in_their_chain(tmp_path):
    if not (OH / ".git").exists():
        pytest.skip("set M25_OH to a verified Oh Story clone")
    root = init(tmp_path / "lab", "read", control_seed=1)
    truth = read_json(root / "vault/truth.json")
    base = load((root / "vault/original-baseline.yaml").read_bytes())
    draft = load((root / "vault/common-draft.yaml").read_bytes())
    review = known_review(draft, truth)
    first_id = next(iter(truth["known"].values()))["line_id"]
    board_hashes = []
    for chain in "SM":
        setup_workspace(root, chain, "review", OH)
        report = tmp_path / (chain + "-review.json")
        report.write_bytes(json_bytes(review))
        ingest(root, chain, "review", report)
        setup_workspace(root, chain, "revision", OH)
        revised = deepcopy(base)
        if chain == "M":
            lines(revised)[first_id]["text"] += " 她又看了我一眼。"
        raw = tmp_path / (chain + "-revision.yaml")
        raw.write_bytes(dump(revised))
        assert ingest(root, chain, "revision", raw)["status"] == "accepted"
        dst = setup_workspace(root, chain, "board", OH)
        assert (dst / SOURCE).read_bytes() == raw.read_bytes()
        assert not (dst / "review.json").exists()
        assert not (dst / "scene.yaml").exists()
        board_hashes.append(digest((dst / SOURCE).read_bytes()))
    assert board_hashes[0] != board_hashes[1]


def test_retry_engine_reuses_frozen_bytes_without_new_repair(tmp_path, monkeypatch):
    import m25

    root = init(tmp_path / "retry", "read", control_seed=2)
    chain = root / "vault/S"
    source = dump(load((root / "vault/common-draft.yaml").read_bytes()))
    for phase, raw in (("revision", source), ("board", b"same raw board")):
        stage = chain / phase
        stage.mkdir(mode=0o700)
        (stage / "raw").write_bytes(raw)
        (stage / "report.json").write_bytes(json_bytes({"status": "accepted", "raw_sha256": digest(raw),
                                                        "strict_count": 48}))
        if phase == "revision":
            (stage / "frozen.yaml").write_bytes(raw)
    job = chain / "playtest"
    job.mkdir(mode=0o700)
    (job / "summary.json").write_bytes(json_bytes({"original": "blocked", "repaired": "native_partial",
                                                 "playable_attempt": None, "repair_operations": 1}))
    repair = job / "repair"
    repair.mkdir()
    fixed = b"already proven repaired bytes"
    (repair / "repaired.yaml").write_bytes(fixed)
    (repair / "repair.json").write_bytes(json_bytes({"repaired_sha256": digest(fixed), "source_sha256": digest(source)}))

    def fake_engine(runtime, frozen, original, target, sdk, graph, *, expected_count):
        assert frozen.read_bytes() == source and original.read_bytes() == fixed
        assert expected_count == 48
        return {"status": "playable", "issues": []}, target

    def no_new_repairs(*args, **kwargs):
        pytest.fail("the engine retry must not call repair")

    monkeypatch.setattr(m25, "check_sdk", lambda sdk: None)
    monkeypatch.setattr(m25, "evaluate", fake_engine)
    monkeypatch.setattr(m25, "repair_once", no_new_repairs)
    repeated = m25.retry_native(root, "S", None)
    assert repeated["original"] == "blocked" and repeated["repaired"] == "playable"
    assert repeated["repair_operations"] == 1
    assert (job / "summary.json").is_file()
    assert m25.latest_native(job) == job / "retry-0001/summary.json"
    with pytest.raises(ValueError, match="only incomplete"):
        m25.retry_native(root, "S", None)


def test_import_refuses_changed_stage_input(tmp_path):
    if not (OH / ".git").exists():
        pytest.skip("set M25_OH to a verified Oh Story clone")
    root = init(tmp_path / "lab", "read", control_seed=1)
    workspace = setup_workspace(root, "S", "review", OH)
    first = tmp_path / "first.json"
    first.write_bytes(b"[]")
    (workspace / "scene.yaml").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="locked content differs"):
        ingest(root, "S", "review", first)
    assert first.read_bytes() == b"[]"
