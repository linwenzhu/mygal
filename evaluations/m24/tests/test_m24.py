"""M24 orchestration and pinned-input regression tests. No model or GUI calls."""
import csv
import json
from pathlib import Path
from types import SimpleNamespace
import sys

import pytest
import yaml

HOME = Path(__file__).resolve().parents[1]
REPO = HOME.parents[1]
sys.path.insert(0, str(HOME / "tools"))

from m24 import (Compiler, candidate_conditions, evaluate, inspect_yaml, lock_scores, player)
from freeze import (REFERENCE, SOURCE, digest, git_blob, input_lock, model_files, prepare, runtime_export, script_graph)
from replay import bbox


@pytest.fixture(scope="module")
def modes():
    return {mode: model_files(REPO, mode) for mode in ("read", "native")}


@pytest.fixture(scope="module")
def control(tmp_path_factory):
    work = tmp_path_factory.mktemp("m24-pinned")
    root = runtime_export(REPO, work / "runtime")
    original = git_blob(REPO, "dsh", REFERENCE)
    return root, original


def test_frozen_model_workspace(tmp_path, modes):
    lockfile = HOME / "evidence/input-bundles.json"
    expected = json.loads(lockfile.read_bytes())
    for mode, entries in modes.items():
        lock = input_lock(entries, mode)
        assert lock == expected[mode]
        assert prepare(REPO, tmp_path / mode, mode) == lock["sha256"]
        assert json.loads((tmp_path / mode / "input-lock.json").read_bytes()) == lock
        assert set(entries) == {name for name in lock["files"]}
        assert not any("/v2/" in path or "SC002" in path or path.endswith((".png", ".wav", ".rpy"))
                       for path in entries)
        graph = script_graph(entries[SOURCE])
        assert len(graph["lines"]) == 47
        assert [len(route["line_ids"]) for route in graph["routes"]] == [35, 36]
        assert [route["segments"][-1] for route in graph["routes"]] == ["sc001_end"] * 2
        registry = json.loads(entries["assets/registry.json"])
        assert len(registry) == 10
        assert registry["SFX_TEST_RAIN"]["duration"] == 2.5
        assert registry["SPR_TEST_A_CASUAL_SMILE"]["size"] == [500, 760]
        assert "整身 RGB 差异" in registry["SPR_TEST_A_CASUAL_SMILE"]["description"]
    assert modes["native"]["task.md"].startswith(b"/mygal-storyboard-v2\n")
    assert modes["read"]["skill-source/mygal-storyboard-v2/SKILL.md"] in modes["read"]["task.md"]
    assert modes["read"][SOURCE] == modes["native"][SOURCE]


def test_reference_compiles_from_exact_dsh_blob(tmp_path, control):
    root, original = control
    raw = tmp_path / "scene.yaml"
    raw.write_bytes(original)
    assert len(inspect_yaml(original)["shots"]) == 7
    compiler = Compiler(root, raw, root / SOURCE)
    assert digest(compiler.render().encode()) == "cf10a56321bcd3faf40bd95861decb9cd57e4fbddfe79848eb9eb9890bfdaa87"
    assert compiler.routes == 2


def invalid_asset(board):
    board["shots"][0]["events"][0]["asset_id"] = "BG_NOT_REGISTERED"


def overlap_at_center(board):
    for event in board["shots"][0]["events"][1:3]:
        event["position"] = "center"


def drop_route(board):
    board["shots"] = [shot for shot in board["shots"] if shot["segment"] != "sc001_return"]


@pytest.mark.parametrize(("change", "message"), [
    (invalid_asset, "BG_NOT_REGISTERED"),
    (overlap_at_center, "two center actors"),
    (drop_route, "missing, repeated or reordered storyboard segments"),
])
def test_preserves_structurally_failed_draft(tmp_path, control, change, message):
    root, original = control
    board = yaml.safe_load(original)
    change(board)
    raw = yaml.safe_dump(board, allow_unicode=True, sort_keys=False).encode()
    stored = tmp_path / "original.yaml"
    stored.write_bytes(raw)
    report, project = evaluate(root, root / SOURCE, stored, tmp_path, None, script_graph((root / SOURCE).read_bytes()))
    assert report["status"] == "blocked"
    assert report["raw_sha256"] == digest(raw)
    assert report["issues"][0]["responsibility"] == "model"
    assert message in report["issues"][0]["detail"]
    assert project is None
    assert stored.read_bytes() == raw
    assert json.loads((tmp_path / "report.json").read_bytes()) == report


@pytest.mark.parametrize(("raw", "message"), [
    (b"schema_version: 2\nschema_version: 1", "unique"),
    (b"schema_version: 1", "original V2"),
    (b"schema_version: &version 2", "aliases"),
])
def test_yaml_preflight(raw, message):
    with pytest.raises(ValueError, match=message):
        inspect_yaml(raw)


def test_private_provenance_keeps_condition_differences(modes):
    lock = input_lock(modes["read"], "read")
    raw = b"test"
    rows = {"candidate-1.yaml": {"raw_sha256": digest(raw), "input_sha256": lock["sha256"],
            "prompt_sha256": lock["files"]["task.md"], "skill_mode": "read", "skill_evidence": "read proof",
            "preview_sha256": {}, "deviations": []}}
    snapshots = [("candidate-1.yaml", raw)]
    assert candidate_conditions(REPO, rows, snapshots)["candidate-1.yaml"]["matches_locked_input"]
    del rows["candidate-1.yaml"]["matches_locked_input"]
    rows["candidate-1.yaml"]["input_sha256"] = "f" * 64
    assert not candidate_conditions(REPO, rows, snapshots)["candidate-1.yaml"]["matches_locked_input"]
    with pytest.raises(ValueError, match="exactly"):
        candidate_conditions(REPO, {}, snapshots)


def test_author_packet_and_lock(tmp_path, modes):
    project = tmp_path / "opaque-original-filename"
    (project / "game").mkdir(parents=True)
    (project / "game/test.rpy").write_bytes(b"label start:\n    return\n")
    (project / "game/test.rpyc").touch()
    author = tmp_path / "author"
    player(author, Path("/fixture sdk/renpy.sh"), {"A": project, "C": project},
           {"A": "playable", "B": "blocked", "C": "playable"}, script_graph(modes["read"][SOURCE]))
    assert {p.name for p in author.iterdir()} == {"A", "C", "开始试玩.md", "试玩-A.command", "试玩-C.command", "scores.csv"}
    assert all("opaque-original" not in p.read_text(encoding="utf-8-sig") for p in author.iterdir() if p.is_file())
    assert "/A/saves" in (author / "试玩-A.command").read_text()
    assert "/C/saves" in (author / "试玩-C.command").read_text()
    assert not (author / "A/project/game/test.rpyc").exists()
    with (author / "scores.csv").open(encoding="utf-8-sig") as stream:
        assert [row["candidate"] for row in csv.DictReader(stream)] == ["A", "C"]
    filled = tmp_path / "filled.csv"
    filled.write_text("candidate,score_0_to_100,notes\nA,101,\nC,80,\n")
    with pytest.raises(ValueError, match="0–100"):
        lock_scores(author, filled, tmp_path / "invalid-lock.json")
    filled.write_text("candidate,score_0_to_100,notes\nA,92.5,节奏合适\nC,80,\n")
    lock_scores(author, filled, tmp_path / "rating.json")
    assert json.loads((tmp_path / "rating.json").read_bytes())["scores"]["A"]["score"] == "92.5"


def test_projected_runtime_bbox_uses_alpha_bounds_and_zoom():
    pose = dict(x=.2, y=1, zoom=.88, xoffset=0, yoffset=0)
    assert bbox(pose, SimpleNamespace(size=(500, 760), bbox=(10, 20, 490, 755))) == [304.8, 428.8, 727.2, 1075.6]
