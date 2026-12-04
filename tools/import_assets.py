"""Preflight or import an approved Windows asset handoff without touching sources."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

import yaml

from .project_data import DataError, demand, project_path, read_registry
from .validate_assets import AUDIO_TYPES, digest, validate_assets


def runtime_map(records):
    lines = ["# Asset paths generated from assets/manifest.yaml."]
    for key, row in sorted(records.items()):
        path = row["relative_path"].removeprefix("game/")
        lines.append(f"define {key} = {json.dumps(path, ensure_ascii=False)}")
    return ("\n".join(lines) + "\n").encode()


def serialize(key, entries):
    return yaml.safe_dump({key: list(entries.values())}, allow_unicode=True, sort_keys=False).encode()


def apply_handoff(root, directory, *, apply=False):
    characters = read_registry(root)
    incoming, terms = validate_assets(directory, probe_audio=True, characters=characters)
    current, licenses = validate_assets(root / "assets", characters=characters)
    demand(bool(incoming), "handoff has no assets")
    plan = []
    for key, row in incoming.items():
        demand(row["quality_status"] in {"approved", "integrated"} and row["license_status"] == "approved",
               f"{key}: import requires quality and rights approval")
        previous = current.get(key)
        if previous:
            demand(previous["type"] == row["type"], f"{key}: replacement cannot change type")
            demand(previous.get("character_id") == row.get("character_id"),
                   f"{key}: replacement cannot change character_id")
            demand(previous.get("dimensions") == row.get("dimensions"),
                   f"{key}: replacement dimensions must match the indexed placeholder")
            demand(previous.get("anchor", "bottom_center") == row.get("anchor", "bottom_center"),
                   f"{key}: replacement anchor must match the indexed placeholder")
        elif row["type"] == "sprite":
            demand(row.get("dimensions") == [500, 760], f"{key}: new sprite must use the 500x760 canvas")
        source = project_path(directory, row["relative_path"])
        area = "audio" if row["type"] in AUDIO_TYPES else "images"
        name = f"game/{area}/imported/{key.lower()}-{row['sha256'][:16]}{source.suffix.lower()}"
        target = project_path(root, name, must_exist=False)
        installed = {**row, "relative_path": name, "quality_status": "integrated"}
        plan.append((source, target, row["sha256"]))
        current[key] = installed
        licenses[key] = terms[key]
    if apply:
        updates = {
            root / "assets/manifest.yaml": serialize("assets", current),
            root / "assets/licenses.yaml": serialize("licenses", licenses),
            root / "game/generated/assets.rpy": runtime_map(current),
        }
        commit_staged(root, plan, updates)
    return len(plan)


def commit_staged(root, plan, updates):
    with tempfile.TemporaryDirectory(dir=root / "assets", prefix=".import-stage-") as work:
        staging = Path(work)
        files = []
        for entry, (source, target, sha) in enumerate(plan):
            if target.exists():
                demand(target.is_file() and digest(target) == sha, f"file collision: {target}")
                continue
            staged = staging / f"asset-{entry}"
            shutil.copyfile(source, staged)
            demand(digest(staged) == sha, f"handoff changed during import: {source}")
            files.append((staged, target))
        for entry, (target, data) in enumerate(updates.items()):
            staged = staging / f"index-{entry}"
            staged.write_bytes(data)
            files.append((staged, target))
        backups = {}
        for entry, (_, target) in enumerate(files):
            if target.exists():
                backup = staging / f"backup-{entry}"
                shutil.copyfile(target, backup)
                backups[target] = backup
        replaced = []
        try:
            for staged, target in files:
                target.parent.mkdir(parents=True, exist_ok=True)
                staged.replace(target)
                replaced.append(target)
        except BaseException:
            for target in reversed(replaced):
                if target in backups:
                    backups[target].replace(target)
                else:
                    target.unlink()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--handoff", type=Path, default=Path("handoff/windows-s0"))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    directory = (root / args.handoff).resolve()
    try:
        if args.apply:
            lock = root / "assets/.import-lock"
            try:
                lock.mkdir()
            except FileExistsError as exc:
                raise DataError("another import holds assets/.import-lock") from exc
            try:
                count = apply_handoff(root, directory, apply=True)
            finally:
                lock.rmdir()
        else:
            count = apply_handoff(root, directory)
    except (OSError, DataError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Handoff: {count} assets {'imported' if args.apply else 'verified (dry run)'}")


if __name__ == "__main__":
    main()
