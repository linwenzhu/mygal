from copy import deepcopy
from pathlib import Path
import shutil

import pytest
import yaml

from tools.check_dialogue import check_dialogue
from tools.import_assets import apply_handoff, runtime_map
from tools.project_data import DataError, project_path, read_registry, read_yaml
from tools.validate_assets import digest, validate_assets
from tools.validate_story import load_stories
from tools.validate_storyboard import validate_storyboards

ROOT = Path(__file__).resolve().parents[1]


def put_yaml(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


@pytest.fixture
def project(tmp_path):
    for folder in ("assets", "story", "storyboard", "game"):
        shutil.copytree(ROOT / folder, tmp_path / folder,
                        ignore=shutil.ignore_patterns("*.rpyc", "cache", "saves", "*.ttf"))
    return tmp_path


def test_reference_project():
    assert len(load_stories(ROOT)) == 1
    assets, _ = validate_assets(ROOT / "assets", characters=read_registry(ROOT))
    assert len(assets) == 10
    assert (ROOT / "game/generated/assets.rpy").read_bytes() == runtime_map(assets)
    assert validate_storyboards(ROOT) == 1
    assert check_dialogue(ROOT) == 48


@pytest.mark.parametrize("path", ["../outside", "/etc/passwd", r"C:\\temp\\file", "a//b"])
def test_rejects_invalid_paths(tmp_path, path):
    with pytest.raises(DataError, match="invalid relative path"):
        project_path(tmp_path, path, must_exist=False)


def test_rejects_symlink_escape(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    (tmp_path / "outside").write_text("outside")
    (root / "file").symlink_to(tmp_path / "outside")
    with pytest.raises(DataError, match="escapes"):
        project_path(root, "file")


def test_rejects_duplicate_yaml_key(tmp_path):
    data = tmp_path / "data.yaml"
    data.write_text("assets: []\nassets: []\n")
    with pytest.raises(DataError, match="duplicate YAML key"):
        read_yaml(data)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("duplicate_asset", "duplicate asset_id"),
        ("bad_hash", "SHA256"),
        ("missing", "file missing"),
        ("wrong_status", "invalid approval status"),
        ("missing_license", "missing or orphan licenses"),
    ],
)
def test_rejects_broken_assets(project, mutation, message):
    path = project / "assets/manifest.yaml"
    data = read_yaml(path)
    row = data["assets"][0]
    if mutation == "duplicate_asset":
        data["assets"].append(deepcopy(row))
    if mutation == "bad_hash":
        row["sha256"] = "0" * 64
    if mutation == "missing":
        row["relative_path"] = "game/missing.png"
    if mutation == "wrong_status":
        row["quality_status"] = "confirmed"
    if mutation == "missing_license":
        terms = project / "assets/licenses.yaml"
        put_yaml(terms, {"licenses": read_yaml(terms)["licenses"][1:]})
    put_yaml(path, data)
    with pytest.raises(DataError, match=message):
        validate_assets(project / "assets")


def test_fixture_assets_cannot_pass_release_gate(project):
    with pytest.raises(DataError, match="public release"):
        validate_assets(project / "assets", release=True)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [("jump", "invalid jump"), ("unreachable", "unreachable branches"),
     ("speaker", "unknown character"), ("line", "duplicate"), ("approved", "internal test")],
)
def test_rejects_bad_source(project, mutation, message):
    path = project / "story/fixtures/scripts/SC001.yaml"
    data = read_yaml(path)
    segments = data["segments"]
    if mutation == "jump":
        segments[1]["next"] = "missing"
    if mutation == "unreachable":
        segments[0]["lines"][-1]["options"][1]["target"] = segments[1]["label"]
    if mutation == "speaker":
        next(row for row in segments[0]["lines"] if row["type"] == "dialogue")["character_id"] = "CHR_UNKNOWN"
    if mutation == "line":
        segments[1]["lines"][0]["line_id"] = segments[0]["lines"][0]["line_id"]
    if mutation == "approved":
        data["status"] = "approved"
    put_yaml(path, data)
    with pytest.raises(DataError, match=message):
        load_stories(project)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [("asset", "unknown asset"), ("omitted", "omitted"), ("invented", "invented"),
     ("effect", "unsupported capability"), ("jump", "invalid storyboard jump")],
)
def test_rejects_bad_storyboard(project, mutation, message):
    path = project / "storyboard/scenes/SC001.yaml"
    data = read_yaml(path)
    scenes = [shot["events"] for shot in data["shots"]]
    if mutation == "asset":
        next(event for events in scenes for event in events if "asset_id" in event)["asset_id"] = "UNKNOWN"
    if mutation == "omitted":
        events = next(events for events in scenes if len(events) > 1 and any("line_id" in e for e in events))
        events.pop(next(i for i, event in enumerate(events) if "line_id" in event))
    if mutation == "invented":
        scenes[0].insert(0, {"type": "dialogue", "line_id": "SC001_L999"})
    if mutation == "effect":
        scenes[0].insert(0, {"type": "live2d"})
    if mutation == "jump":
        next(event for events in scenes for event in events if event["type"] == "jump")["target"] = "missing"
    put_yaml(path, data)
    with pytest.raises(DataError, match=message):
        validate_storyboards(project)


def test_game_line_drift(project):
    path = project / "game/generated/SC001.rpy"
    source = path.read_text(encoding="utf-8")
    path.write_text(source.replace("我正把录音机", "我开始吧，拿着录音机", 1), encoding="utf-8")
    with pytest.raises(DataError, match="drift"):
        check_dialogue(project)


def test_import_preserves_original_and_updates_runtime_paths(project, tmp_path):
    directory = tmp_path / "delivery"
    directory.mkdir()
    asset = read_yaml(project / "assets/manifest.yaml")["assets"][0]
    source = directory / "room.webp"
    shutil.copyfile(project / asset["relative_path"], source)
    sha = digest(source)
    asset.update(relative_path="room.webp", quality_status="approved", test_only=False)
    terms = read_yaml(project / "assets/licenses.yaml")["licenses"][0]
    put_yaml(directory / "manifest.yaml", {"assets": [asset]})
    put_yaml(directory / "licenses.yaml", {"licenses": [terms]})
    paths = project / "assets/manifest.yaml"
    before = paths.read_bytes()
    assert apply_handoff(project, directory) == 1
    assert paths.read_bytes() == before
    assert apply_handoff(project, directory, apply=True) == 1
    assert apply_handoff(project, directory, apply=True) == 1
    assert digest(source) == sha
    updated, _ = validate_assets(project / "assets")
    assert updated[asset["asset_id"]]["quality_status"] == "integrated"
    assert "images/imported/" in updated[asset["asset_id"]]["relative_path"]
    assert (project / "game/generated/assets.rpy").read_bytes() == runtime_map(updated)
