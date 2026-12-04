from pathlib import Path
import hashlib
import shutil
import subprocess
import sys

import pytest
import yaml

from tools.build_entry import (
    collect_gate_violations,
    collect_internal_violations,
    stage_build,
)
from tools.project_data import DataError, read_yaml

ROOT = Path(__file__).resolve().parents[1]


def put_yaml(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def project(tmp_path):
    for folder in ("assets", "story", "storyboard", "game"):
        shutil.copytree(ROOT / folder, tmp_path / folder,
                        ignore=shutil.ignore_patterns("*.rpyc", "cache", "saves", "*.ttf"))
    return tmp_path


def test_public_gate_blocks_fixture_tree():
    violations = collect_gate_violations(ROOT)
    assert violations
    joined = "\n".join(violations)
    assert "test_only" in joined or "public release" in joined
    assert "approved" in joined


def test_internal_gate_passes_fixture_tree():
    assert collect_internal_violations(ROOT) == []


def test_stage_internal_includes_indexed_and_excludes_unindexed(project, tmp_path):
    indexed_row = next(row for row in read_yaml(project / "assets/manifest.yaml")["assets"]
                       if row["type"] == "background")
    indexed = project / indexed_row["relative_path"]
    before = sha256(indexed)
    stale = project / "game/images/s0/stale.webp"
    shutil.copyfile(indexed, stale)
    out = tmp_path / "out"
    excluded = stage_build(project, out, "internal")
    assert (out / indexed_row["relative_path"]).is_file()
    assert not (out / "game/images/s0/stale.webp").exists()
    assert "game/images/s0/stale.webp" in excluded
    assert indexed_row["relative_path"] not in excluded
    assert (out / "BUILD_CHANNEL.txt").read_text(encoding="utf-8").startswith(
        "MyGal clean build staging\nchannel: internal\n")
    assert stale.is_file()
    assert sha256(indexed) == before


def test_stage_public_drops_test_only_defense_in_depth(project, tmp_path):
    manifest = project / "assets/manifest.yaml"
    data = read_yaml(manifest)
    backgrounds = [row for row in data["assets"] if row["type"] == "background"]
    dropped, kept = backgrounds[0], backgrounds[1]
    dropped["quality_status"] = "approved"
    dropped["test_only"] = True
    kept["quality_status"] = "approved"
    kept.pop("test_only", None)
    put_yaml(manifest, data)
    out = tmp_path / "out"
    excluded = stage_build(project, out, "public")
    assert not (out / dropped["relative_path"]).exists()
    assert (out / kept["relative_path"]).is_file()
    assert dropped["relative_path"] in excluded
    assert (project / dropped["relative_path"]).is_file()


def test_cli_dry_run(tmp_path):
    public = subprocess.run(
        [sys.executable, "-m", "tools.build_entry",
         "--root", str(ROOT), "--channel", "public", "--dry-run",
         "--out", str(tmp_path / "public-out")],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert public.returncode == 1
    assert "blocked" in public.stdout
    internal = subprocess.run(
        [sys.executable, "-m", "tools.build_entry",
         "--root", str(ROOT), "--channel", "internal", "--dry-run",
         "--out", str(tmp_path / "internal-out")],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert internal.returncode == 0
    assert "passed" in internal.stdout


def test_internal_gate_requires_strict_dialogue(project):
    script = project / "game/generated/SC001.rpy"
    script.rename(project / "game/generated/SC001.rpy.bak")
    violations = collect_internal_violations(project)
    assert any("missing Ren'Py script" in violation for violation in violations)


def test_refuses_existing_project_directory(project):
    sentinel = project / "story" / "sentinel.txt"
    sentinel.write_text("keep", encoding="utf-8")
    with pytest.raises(DataError, match="protected project directory"):
        stage_build(project, project / "story", "internal")
    assert sentinel.read_text(encoding="utf-8") == "keep"


def test_refuses_new_directory_inside_protected_tree(project):
    out = project / "assets" / "build-out"
    with pytest.raises(DataError, match="protected project directory"):
        stage_build(project, out, "internal")
    assert not out.exists()


def test_refuses_existing_external_directory(project, tmp_path):
    out = tmp_path / "external"
    out.mkdir()
    sentinel = out / "keep.txt"
    sentinel.write_text("keep", encoding="utf-8")
    with pytest.raises(DataError, match="outside"):
        stage_build(project, out, "internal")
    assert sentinel.read_text(encoding="utf-8") == "keep"


def test_refuses_symlinked_output(project, tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "link"
    link.symlink_to(target, target_is_directory=True)
    with pytest.raises(DataError, match="symlink"):
        stage_build(project, link, "internal")
    assert list(target.iterdir()) == []


def test_allows_new_output_directory(project, tmp_path):
    out = tmp_path / "fresh-build"
    stage_build(project, out, "internal")
    assert (out / "game/script.rpy").is_file()
    assert (out / "BUILD_CHANNEL.txt").read_text(encoding="utf-8").startswith(
        "MyGal clean build staging\nchannel: internal\n")


def test_reuses_dedicated_build_directory_with_marker(project):
    out = project / ".local/build/internal"
    stage_build(project, out, "internal")
    first = (out / "game/script.rpy").read_bytes()
    stage_build(project, out, "internal")
    assert (out / "game/script.rpy").read_bytes() == first
    assert (out / "BUILD_CHANNEL.txt").read_text(encoding="utf-8").startswith(
        "MyGal clean build staging\nchannel: internal\n")


def test_refuses_dedicated_directory_without_marker(project):
    out = project / ".local/build/internal"
    out.mkdir(parents=True)
    sentinel = out / "keep.txt"
    sentinel.write_text("keep", encoding="utf-8")
    with pytest.raises(DataError, match="marker"):
        stage_build(project, out, "internal")
    assert sentinel.read_text(encoding="utf-8") == "keep"


def test_refuses_reuse_with_wrong_channel(project):
    out = project / ".local/build/internal"
    stage_build(project, out, "internal")
    with pytest.raises(DataError, match="another channel"):
        stage_build(project, out, "public")


def test_cli_refuses_symlinked_output(tmp_path):
    target = tmp_path / "cli-target"
    target.mkdir()
    link = tmp_path / "cli-link"
    link.symlink_to(target, target_is_directory=True)
    result = subprocess.run(
        [sys.executable, "-m", "tools.build_entry",
         "--root", str(ROOT), "--channel", "internal", "--out", str(link)],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "symlink" in (result.stdout + result.stderr)
    assert list(target.iterdir()) == []
