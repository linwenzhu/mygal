from copy import deepcopy
from datetime import timedelta
from pathlib import Path
import sys

import pytest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "tools"))

import m25_r1 as r1
from freeze import SOURCE, digest, git_blob, json_bytes
from story_gate import dump, lines, load, revision

ROLES = {"writer": "Synthetic Writer", "reviewer": "Synthetic Reviewer", "author": "Synthetic Author"}
TARGET = "SC001_L013"


@pytest.fixture
def demo():
    good = load(git_blob(r1.REPO, "runtime", SOURCE))
    before = deepcopy(good)
    lines(before)[TARGET]["text"] = "可以留下听半分钟。"
    review = [dict(id="review1", line_id="SC001_L014", kind="style", severity="minor",
                   quote=lines(before)["SC001_L014"]["text"], conflict="停顿", suggestion="原句可留")]
    return before, good, review


def data_for(before, good, review):
    return {"common-draft.yaml": dump(before), "candidate.yaml": dump(good), "review.json": json_bytes(review),
            "old-revision.json": json_bytes({"status": "blocked",
                "diagnostic": f"unauthorized plot or prose change at {TARGET}"}),
            "old-review-metrics.json": json_bytes({"tp": 3, "fp": 0, "fn": 1, "recall": .75}),
            "facts.md": (r1.HERE / "fixtures/facts.md").read_bytes()}


def request_for(data, line_id=TARGET):
    a, b = (load(data[k]) for k in ("common-draft.yaml", "candidate.yaml"))
    return dict(id="Extra-1", origin="operator_backfill",
                base_sha256=digest(data["common-draft.yaml"]), candidate_sha256=digest(data["candidate.yaml"]),
                line_id=line_id, before=lines(a)[line_id]["text"], after=lines(b)[line_id]["text"], kind="time",
                evidence=[dict(source="facts.md", line_id=None, quote="周宁只同意试听十秒")],
                reason="统一试听时长", impact="开场单行用词")


def receipt(result, *, decision="approve", rid="Extra-1"):
    return dict(decision=decision, request_id=rid, request_sha256=result["request_sha256"][rid],
                reviewer=ROLES["reviewer"], author=ROLES["author"],
                review_notes="合成控制。核对冻结事实与两条路线。",
                author_confirmation="合成确认，非实际作者审批。")


def start(tmp_path, demo, *, reqs=None):
    data = data_for(*demo)
    folder = tmp_path / "r1"
    return folder, data, r1.prepare(folder, data, reqs or [request_for(data)], ROLES)


def test_default_then_precise_approval_and_fact_review(tmp_path, demo):
    before, good, review = demo
    with pytest.raises(ValueError, match=TARGET):
        revision(before, good, review)
    case, data, pending = start(tmp_path, demo)
    assert pending["status"] == r1.PENDING and pending["remaining_lines"] == [TARGET]
    assert not (case / "final").exists()
    r1.decide(case, receipt(pending))
    report, _ = r1.revalidate(case)
    assert report["status"] == "pending_fact_review" and report["strict_count"] == 48
    assert report["route_line_counts"] == [35, 36]
    assert report["approved_line_ids"] == [TARGET]
    assert not (case / "final").exists()
    signoff = dict(candidate_sha256=report["candidate_sha256"], status="confirmed", evidence="合成逐路复核",
                   issues=[dict(line_id=TARGET, notes="十秒与共同事实一致", status="fixed")])
    assert r1.finalize(case, signoff)["status"] == "accepted"
    assert (case / "final/frozen.yaml").read_bytes() == data["candidate.yaml"]
    for name in ("review.json", "old-review-metrics.json", "old-revision.json"):
        assert (case / name).read_bytes() == data[name]


@pytest.mark.parametrize("field, bad, message", [
    ("base_sha256", "bad", "draft hash mismatch"), ("candidate_sha256", "bad", "draft hash mismatch"),
    ("after", "different", "exact unreviewed"), ("before", "different", "exact unreviewed"),
    ("line_id", "SC001_L012", "exact unreviewed"), ("kind", "style", "objective"),
    ("kind", "core_setting", "objective"), ("origin", "approved", "origin"),
    ("evidence", [{"source": "truth.json", "line_id": None, "quote": "封存"}], "approved common facts"),
    ("evidence", [{"source": "facts.md", "line_id": None, "quote": "二十秒"}], "approved common facts"),
    ("evidence", [{"source": "script", "line_id": "SC001_L022", "quote": "听着那阵雨"}], "every affected route"),
    ("evidence", [{"source": "script", "line_id": "SC001_L014", "quote": "胡乱引用"}], "frozen script"),
])
def test_invalid_request_never_creates_case(tmp_path, demo, field, bad, message):
    data = data_for(*demo)
    request = request_for(data) | {field: bad}
    with pytest.raises(ValueError, match=message):
        r1.prepare(tmp_path / "blocked", data, [request], ROLES)
    assert not (tmp_path / "blocked").exists()


@pytest.mark.parametrize(("mutation", "diagnostic"), [
    ("protect", "SC001_L023"), ("speaker", "speaker"), ("choice", "choice contract"),
    ("route", "route labels"), ("metadata", "protected story metadata"),
    ("remove", "unauthorized removal"), ("reorder", "existing line order"),
    ("adjacency", "adjacent review finding")
])
def test_request_cannot_override_other_hard_rules(tmp_path, demo, mutation, diagnostic):
    base, good, review = demo
    if mutation == "protect":
        lines(good)["SC001_L023"]["text"] += "随后两人改变去向。"
    elif mutation == "speaker":
        lines(good)[TARGET]["character_id"] = "CHR_TEST_A"
    elif mutation == "choice":
        lines(good)["SC001_L016"]["options"][0]["target"] = "sc001_return"
    elif mutation == "route":
        good["segments"][1]["next"] = "sc001_return"
    elif mutation == "metadata":
        good["title"] = "擅改名称"
    elif mutation == "remove":
        source = good["segments"][0]["lines"]
        source.pop(next(i for i, row in enumerate(source) if row["line_id"] == "SC001_L012"))
    elif mutation == "reorder":
        source = good["segments"][0]["lines"]
        source[10], source[11] = source[11], source[10]
    else:
        source = good["segments"][0]["lines"]
        i = next(i for i, row in enumerate(source) if row["line_id"] == TARGET)
        source.insert(i, {"line_id": "SC001_R001", "type": "narration", "text": "无邻接权限。"})
    case, _, pending = start(tmp_path, demo)
    assert pending["status"] == "blocked" and diagnostic in pending["hard_diagnostic"]
    r1.decide(case, receipt(pending))
    assert r1.revalidate(case)[0]["status"] == "blocked"
    assert not (case / "final").exists()


def test_missing_second_extra_is_pending(tmp_path, demo):
    _, good, _ = demo
    lines(good)["SC001_L012"]["text"] += " 未提交这一处。"
    case, _, pending = start(tmp_path, demo)
    r1.decide(case, receipt(pending))
    result, _ = r1.revalidate(case)
    assert result["status"] == r1.PENDING and result["remaining_lines"] == ["SC001_L012"]


def test_self_approval_wrong_binding_duplicate_conflict_and_rejection(tmp_path, demo):
    data = data_for(*demo)
    request = request_for(data)
    with pytest.raises(ValueError, match="cannot review or approve"):
        r1.prepare(tmp_path / "self", data, [request], ROLES | {"author": " synthetic writer "})
    with pytest.raises(ValueError, match="duplicate"):
        r1.prepare(tmp_path / "dup", data, [request, request], ROLES)
    with pytest.raises(ValueError, match="conflicting"):
        r1.prepare(tmp_path / "conflict", data, [request, request | {"id": "Extra-2"}], ROLES)
    case, _, pending = start(tmp_path, demo)
    decision = receipt(pending, decision="reject")
    with pytest.raises(ValueError, match="registered"):
        r1.decide(case, decision | {"author": ROLES["writer"]})
    with pytest.raises(ValueError, match="exact request SHA"):
        r1.decide(case, decision | {"request_sha256": "different"})
    with pytest.raises(ValueError, match="explicit"):
        r1.decide(case, decision | {"author_confirmation": ""})
    r1.decide(case, decision)
    with pytest.raises(FileExistsError):
        r1.decide(case, decision | {"decision": "approve"})
    assert r1.revalidate(case)[0]["status"] == "blocked"


def test_expired_and_tampered_candidates_and_receipts(tmp_path, demo, monkeypatch):
    case, data, pending = start(tmp_path, demo)
    r1.decide(case, receipt(pending))
    approval = case / "approvals/Extra-1.json"
    saved = approval.read_bytes()
    approval.write_text('{"payload":{"decision":"approve"},"mac":"fabricated"}')
    with pytest.raises(ValueError, match="invalid local approval seal"):
        r1.revalidate(case)
    approval.write_bytes(saved)
    (case / "candidate.yaml").write_bytes(data["candidate.yaml"] + b"\n")
    with pytest.raises(ValueError, match="locked content differs"):
        r1.revalidate(case)
    (case / "candidate.yaml").write_bytes(data["candidate.yaml"])
    future = r1.clock() + timedelta(days=8)
    monkeypatch.setattr(r1, "clock", lambda: future)
    result, _ = r1.revalidate(case)
    assert result["decisions"] == {"Extra-1": "expired"} and result["status"] == "blocked"


def test_approval_cannot_be_reused_in_another_case(tmp_path, demo):
    case, data, pending = start(tmp_path, demo)
    r1.decide(case, receipt(pending))
    other = tmp_path / "second"
    r1.prepare(other, data, [request_for(data)], ROLES)
    raw = (case / "approvals/Extra-1.json").read_bytes()
    (other / "approvals/Extra-1.json").write_bytes(raw)
    with pytest.raises(ValueError, match="invalid local approval seal"):
        r1.revalidate(other)


def test_fact_hold_candidate_mismatch_and_unresolved_critical_issue(tmp_path, demo):
    case, _, pending = start(tmp_path, demo)
    r1.decide(case, receipt(pending))
    note = dict(candidate_sha256=pending["candidate_sha256"], status="partial", evidence="合成核对", issues=[])
    with pytest.raises(ValueError, match="confirmed factual"):
        r1.finalize(case, note)
    with pytest.raises(ValueError, match="SHA mismatch"):
        r1.finalize(case, note | {"candidate_sha256": "wrong"})
    with pytest.raises(ValueError, match="confirm every"):
        r1.finalize(case, note | {"status": "confirmed"})
    with pytest.raises(ValueError, match="unresolved"):
        r1.finalize(case, note | {"status": "confirmed",
                                  "issues": [{"line_id": TARGET, "status": "open", "notes": "等待"}]})
    assert not (case / "final").exists()


def test_freeze_reuses_verified_bytes_even_if_file_changes_after_validation(tmp_path, demo, monkeypatch):
    case, data, pending = start(tmp_path, demo)
    r1.decide(case, receipt(pending))
    check = r1.check_fact_signoff

    def replace_candidate_after_check(signoff, facts):
        (case / "candidate.yaml").write_bytes(b"unapproved replacement")
        return check(signoff, facts)

    monkeypatch.setattr(r1, "check_fact_signoff", replace_candidate_after_check)
    note = dict(candidate_sha256=pending["candidate_sha256"], status="confirmed", evidence="复核",
                issues=[dict(line_id=TARGET, status="fixed", notes="与两路线共同事实一致")])
    assert r1.finalize(case, note)["status"] == "accepted"
    assert (case / "final/frozen.yaml").read_bytes() == data["candidate.yaml"]
    with pytest.raises(ValueError, match="locked content differs"):
        r1.revalidate(case)


def test_eligible_line_may_cite_common_frozen_dialogue(tmp_path, demo):
    before, _, _ = demo
    data = data_for(*demo)
    request = request_for(data) | {"evidence": [{"source": "script", "line_id": "SC001_L014",
                                                "quote": lines(before)["SC001_L014"]["text"]}]}
    result = r1.prepare(tmp_path / "common-citation", data, [request], ROLES)
    assert result["status"] == r1.PENDING
