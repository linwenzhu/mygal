from pathlib import Path
import shutil

import pytest
import yaml

from tools.project_data import read_yaml
from tools.release_gate import check_release

ROOT = Path(__file__).resolve().parents[1]


def put_yaml(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


@pytest.fixture
def project(tmp_path):
    for folder in ("assets", "story", "storyboard", "game"):
        shutil.copytree(ROOT / folder, tmp_path / folder,
                        ignore=shutil.ignore_patterns("*.rpyc", "cache", "saves", "*.ttf"))
    return tmp_path


def release_ready(project):
    manifest = project / "assets/manifest.yaml"
    data = read_yaml(manifest)
    for row in data["assets"]:
        row["quality_status"] = "approved"
        row.pop("test_only", None)
    put_yaml(manifest, data)
    characters = project / "story/characters.yaml"
    cast = read_yaml(characters)
    for row in cast["characters"]:
        row["test_only"] = False
    put_yaml(characters, cast)
    approved = project / "story/approved"
    approved.mkdir()
    story = read_yaml(project / "story/fixtures/scripts/SC001.yaml")
    story["status"] = "approved"
    story["approved_by"] = "author"
    story.pop("use", None)
    put_yaml(approved / "SC001.yaml", story)
    (project / "story/fixtures/scripts/SC001.yaml").unlink()
    # A release-ready tree must not keep media that is no longer indexed
    # (for example the pre-import placeholders still present under game/).
    indexed = {row["relative_path"] for row in read_yaml(manifest)["assets"]}
    for media_dir in ("game/images", "game/audio"):
        for path in (project / media_dir).rglob("*"):
            if path.is_file() and path.relative_to(project).as_posix() not in indexed:
                path.unlink()


def test_release_gate_blocks_current_fixture_tree():
    violations = check_release(ROOT)
    assert violations
    joined = "\n".join(violations)
    assert "public release" in joined
    assert "fixture" in joined or "approved" in joined


def test_release_gate_approves_release_ready_tree(project):
    release_ready(project)
    assert check_release(project) == []


def test_release_gate_rejects_unindexed_media(project):
    release_ready(project)
    (project / "game/images/s0/stray.png").write_bytes(b"not indexed")
    violations = check_release(project)
    assert any("stray.png" in violation and "not indexed" in violation for violation in violations)
