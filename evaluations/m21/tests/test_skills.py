"""Portable Skill contract and installation in an isolated DSH project."""

from pathlib import Path
import shutil
import sys

import pytest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "tools"))

from skills_check import NAMES, check_review, check_skill, manage  # noqa: E402


def test_install_verify_remove(tmp_path):
    destination = tmp_path / ".agents/skills"
    expected = manage("check", None)
    assert set(expected) == set(NAMES)
    assert manage("install", destination) == expected
    assert manage("verify", destination) == expected
    assert manage("install", destination) == expected
    assert manage("remove", destination) == expected
    assert not any(destination.iterdir())


@pytest.mark.parametrize("pattern,replacement,error", [
    ("name: mygal-storyboard-v2", "name: different", "invalid skill name"),
    ("references/contract.md", "references/absent.md", "unreachable"),
    ("references/contract.md", "../other/contract.md", "unreachable"),
])
def test_bad_skill(tmp_path, pattern, replacement, error):
    destination = tmp_path / NAMES[0]
    shutil.copytree(HOME / "skills" / NAMES[0], destination)
    skill = destination / "SKILL.md"
    skill.write_text(skill.read_text().replace(pattern, replacement), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        check_skill(destination)


def test_remove_leaves_locally_edited_copy(tmp_path):
    destination = tmp_path / ".agents/skills"
    manage("install", destination)
    file = destination / NAMES[1] / "SKILL.md"
    file.write_text(file.read_text() + "\nlocal changes\n", encoding="utf-8")
    with pytest.raises(ValueError, match="differs"):
        manage("remove", destination)
    assert all((destination / name / "SKILL.md").is_file() for name in NAMES)


def test_review_example_requires_evidence_and_accountability(tmp_path):
    original = HOME / "fixtures/review-example.md"
    assert check_review(original) == 1
    incomplete = tmp_path / "incomplete.md"
    incomplete.write_text("\n".join(line for line in original.read_text().splitlines()
                                    if not line.startswith("证据  ")))
    with pytest.raises(ValueError, match="证据"):
        check_review(incomplete)
