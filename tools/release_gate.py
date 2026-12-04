"""Block a public build until assets, stories and media indexing are release-ready."""

import argparse
from pathlib import Path

from .check_dialogue import LABEL
from .project_data import DataError, read_registry, read_yaml
from .validate_assets import validate_assets
from .validate_story import load_stories

MEDIA_DIRS = ("game/images", "game/audio")


def scene_scripts(root):
    scripts = {}
    for path in sorted((root / "game/generated").glob("*.rpy")):
        labels = [match[1] for row in path.read_text(encoding="utf-8").splitlines()
                  if (match := LABEL.fullmatch(row))]
        if labels:
            scripts[path.stem] = path
    return scripts


def unapproved_message(scene_id, source, root):
    return (f"{scene_id}: integrated scene needs a story/approved/ source with status approved "
            f"and approved_by (found {source.relative_to(root)})")


def check_release(root):
    root = Path(root).resolve()
    violations = []
    characters = None
    try:
        characters = read_registry(root)
    except DataError as exc:
        violations.append(f"characters: {exc}")
    try:
        validate_assets(root / "assets", release=True, probe_audio=True, characters=characters)
    except DataError as exc:
        violations.append(f"assets: {exc}")
    try:
        stories = load_stories(root)
    except DataError as exc:
        violations.append(f"stories: {exc}")
        stories = {}
    scripts = scene_scripts(root)
    approved_root = (root / "story/approved").resolve()
    for scene_id, path in scripts.items():
        if scene_id not in stories:
            violations.append(f"{scene_id}: integrated scene has no source story ({path.relative_to(root)})")
            continue
        source, story = stories[scene_id]
        approved = (source.resolve().is_relative_to(approved_root)
                    and story.get("status") == "approved"
                    and isinstance(story.get("approved_by"), str)
                    and bool(story["approved_by"].strip()))
        if not approved:
            violations.append(unapproved_message(scene_id, source, root))
    for path in sorted((root / "story/fixtures/scripts").glob("*.yaml")):
        try:
            scene_id = read_yaml(path).get("scene_id")
        except DataError as exc:
            violations.append(f"{path.relative_to(root)}: {exc}")
            continue
        if scene_id in scripts:
            violations.append(unapproved_message(scene_id, path, root))
    indexed = set()
    try:
        records = read_yaml(root / "assets/manifest.yaml").get("assets") or []
        indexed = {row["relative_path"] for row in records
                   if isinstance(row, dict) and isinstance(row.get("relative_path"), str)}
    except DataError as exc:
        violations.append(f"assets manifest: {exc}")
    for name in MEDIA_DIRS:
        for path in sorted((root / name).rglob("*")):
            if path.is_file() and path.relative_to(root).as_posix() not in indexed:
                violations.append(f"{path.relative_to(root).as_posix()}: "
                                  f"media file is not indexed in assets/manifest.yaml")
    return list(dict.fromkeys(violations))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    violations = check_release(args.root)
    if not violations:
        print("Release gate: approved")
        return
    for violation in violations:
        print(f"- {violation}")
    parser.exit(1, "Release gate: blocked\n")


if __name__ == "__main__":
    main()
