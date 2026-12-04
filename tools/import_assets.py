"""Preflight or import an approved Windows asset handoff without touching sources.

Dry-run mode is a structural preflight: it validates the handoff package,
media and S0 compatibility rules, then reports which assets are importable and
which still wait for quality/license approval. Import (``--apply``) requires
both approvals for every asset.

S0 isolation: every asset imported through this tool is internal test material,
so the installed row always carries ``test_only: true`` — for replacements and
for brand-new IDs alike. A handoff that omits the flag or sends ``false`` cannot
clear it; promotion toward a public release needs a separate author decision,
never this import path.
"""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

import yaml

from .project_data import DataError, demand, project_path, read_registry
from .validate_assets import AUDIO_TYPES, digest, validate_assets

IMPORT_APPROVALS = {"approved", "integrated"}


def runtime_map(records):
    lines = ["# Asset paths generated from assets/manifest.yaml."]
    for key, row in sorted(records.items()):
        path = row["relative_path"].removeprefix("game/")
        lines.append(f"define {key} = {json.dumps(path, ensure_ascii=False)}")
    return ("\n".join(lines) + "\n").encode()


def serialize(key, entries):
    return yaml.safe_dump({key: list(entries.values())}, allow_unicode=True, sort_keys=False).encode()


def plan_handoff(root, directory):
    """Plan an import.

    Returns ``(plan, pending, current, licenses)`` where ``plan`` lists importable
    ``(source, target, sha256)`` tuples, ``pending`` lists
    ``(asset_id, reason)`` pairs still waiting for approval, and ``current`` /
    ``licenses`` are the would-be indexes after importing the ready rows.
    Structural and S0 compatibility errors raise :class:`DataError` in both modes.
    """
    characters = read_registry(root)
    incoming, terms = validate_assets(directory, probe_audio=True, characters=characters)
    current, licenses = validate_assets(root / "assets", characters=characters)
    demand(bool(incoming), "handoff has no assets")
    plan = []
    pending = []
    for key, row in incoming.items():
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
        if row["quality_status"] not in IMPORT_APPROVALS or row["license_status"] != "approved":
            pending.append((key, "quality and license approval required before import"))
            continue
        area = "audio" if row["type"] in AUDIO_TYPES else "images"
        name = f"game/{area}/imported/{key.lower()}-{row['sha256'][:16]}{source.suffix.lower()}"
        target = project_path(root, name, must_exist=False)
        # S0 imports are internal test material: force the marker even when the
        # handoff omits it or sends false, for replacements and new IDs alike.
        installed = {**row, "relative_path": name, "quality_status": "integrated", "test_only": True}
        plan.append((source, target, row["sha256"]))
        current[key] = installed
        licenses[key] = terms[key]
    return plan, pending, current, licenses


def apply_handoff(root, directory, *, apply=False):
    plan, pending, current, licenses = plan_handoff(root, directory)
    if pending:
        demand(not apply,
               "; ".join(f"{key}: {reason}" for key, reason in pending))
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
            print(f"Handoff: {count} assets imported")
        else:
            plan, pending, _, _ = plan_handoff(root, directory)
            print(f"Handoff: {len(plan) + len(pending)} assets structurally verified (dry run)")
            if pending:
                print(f"Pending approval (not importable yet): {len(pending)}")
                for key, reason in pending:
                    print(f"  - {key}: {reason}")
            else:
                print("All assets have quality and license approval; ready to import with --apply")
    except (OSError, DataError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
