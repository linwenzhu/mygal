"""Fail-closed public/internal build entry with clean build staging.

The public channel runs every existing gate in-process and collects all failures
instead of stopping at the first one.  The internal channel runs the structural
gates only and explicitly permits ``test_only`` placeholders.  Both channels
stage a clean copy of ``game/`` so stale imported media can never leak into a
package; the source tree is only ever read.
"""

import argparse
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from .check_dialogue import check_dialogue
from .project_data import DataError, demand, read_registry, read_yaml
from .release_gate import check_release
from .validate_assets import validate_assets
from .validate_story import load_stories
from .validate_storyboard import validate_storyboards

CHANNELS = ("public", "internal")
MEDIA_DIRS = ("game/images", "game/audio")
PUBLIC_QUALITY = {"approved", "integrated"}
PUBLIC_LICENSE = "approved"
IGNORED_PARTS = {"cache", "saves", ".git"}
IGNORED_SUFFIXES = {".rpyc"}
BUILD_INFO = "BUILD_CHANNEL.txt"


def _attempt(label, func, violations):
    """Run one gate and record its first error instead of aborting the entry."""
    try:
        return func()
    except (DataError, OSError) as exc:
        violations.append(f"{label}: {exc}")
        return None


def collect_gate_violations(root):
    """Return every public-release gate violation for ``root``."""
    root = Path(root).resolve()
    violations = []
    characters = _attempt("characters", lambda: read_registry(root), violations)
    _attempt("validate_assets", lambda: validate_assets(
        root / "assets", release=True, probe_audio=True, characters=characters), violations)
    try:
        records = read_yaml(root / "assets/manifest.yaml").get("assets") or []
    except (DataError, OSError) as exc:
        violations.append(f"validate_assets: {exc}")
    else:
        for row in records:
            if isinstance(row, dict) and row.get("test_only") and isinstance(row.get("asset_id"), str):
                violations.append(
                    f"validate_assets: {row['asset_id']}: test_only asset is not allowed in a public build")
    _attempt("validate_story", lambda: load_stories(root), violations)
    _attempt("validate_storyboard", lambda: validate_storyboards(root), violations)
    _attempt("check_dialogue --strict", lambda: check_dialogue(root, strict=True), violations)
    released = _attempt("release_gate", lambda: check_release(root), violations)
    if isinstance(released, list):
        violations.extend(released)
    return list(dict.fromkeys(violations))


def collect_internal_violations(root):
    """Return every structural gate violation for the internal channel."""
    root = Path(root).resolve()
    violations = []
    characters = _attempt("characters", lambda: read_registry(root), violations)
    _attempt("validate_assets", lambda: validate_assets(
        root / "assets", release=False, probe_audio=True, characters=characters), violations)
    _attempt("validate_story", lambda: load_stories(root), violations)
    _attempt("validate_storyboard", lambda: validate_storyboards(root), violations)
    _attempt("check_dialogue", lambda: check_dialogue(root), violations)
    return list(dict.fromkeys(violations))


def _manifest_rows(root):
    rows = read_yaml(root / "assets/manifest.yaml").get("assets") or []
    demand(isinstance(rows, list), f"{root / 'assets/manifest.yaml'}: expected an asset list")
    indexed = {}
    for row in rows:
        if isinstance(row, dict) and isinstance(row.get("relative_path"), str):
            indexed[row["relative_path"]] = row
    return indexed


def _is_media(parts):
    return len(parts) > 2 and parts[0] == "game" and parts[1] in {"images", "audio"}


def _skip(parts, suffix):
    return suffix in IGNORED_SUFFIXES or any(part in IGNORED_PARTS for part in parts)


def _public_media_allowed(row):
    return (not row.get("test_only")
            and row.get("quality_status") in PUBLIC_QUALITY
            and row.get("license_status") == PUBLIC_LICENSE)


def staging_plan(root, out_dir, channel):
    """Return ``(copies, excluded, media_count)`` without touching the filesystem."""
    root = Path(root).resolve()
    out_dir = Path(out_dir).resolve()
    demand(channel in CHANNELS, f"unknown build channel: {channel}")
    indexed = _manifest_rows(root)
    copies = []
    excluded = []
    media = 0
    for path in sorted((root / "game").rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        name = relative.as_posix()
        if _skip(relative.parts, path.suffix):
            continue
        if _is_media(relative.parts):
            row = indexed.get(name)
            if row is None:
                excluded.append(name)
                continue
            if channel == "public" and not _public_media_allowed(row):
                excluded.append(name)
                continue
            media += 1
        copies.append((path, out_dir / relative))
    return copies, sorted(set(excluded)), media


def _reset_dir(out_dir):
    if out_dir.is_symlink() or out_dir.is_file():
        out_dir.unlink()
    elif out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)


def source_commit(root):
    try:
        output = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return output.strip() or "unknown"


def _build_info(root, channel):
    staged_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    return (f"MyGal clean build staging\n"
            f"channel: {channel}\n"
            f"source commit: {source_commit(root)}\n"
            f"staged at: {staged_at}\n")


def stage_build(root, out_dir, channel):
    """Replace ``out_dir`` with a clean staged copy and return excluded media paths."""
    root = Path(root).resolve()
    out_dir = Path(out_dir).resolve()
    demand(channel in CHANNELS, f"unknown build channel: {channel}")
    demand(not root.is_relative_to(out_dir),
           f"refusing to stage over the source tree: {out_dir}")
    demand(not out_dir.is_relative_to(root / "game"),
           f"refusing to stage inside the game source tree: {out_dir}")
    copies, excluded, _ = staging_plan(root, out_dir, channel)
    _reset_dir(out_dir)
    for source, target in copies:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    (out_dir / BUILD_INFO).write_text(_build_info(root, channel), encoding="utf-8")
    return excluded


def _count_media(out_dir):
    return sum(1 for name in MEDIA_DIRS
               for path in (out_dir / name).rglob("*") if path.is_file())


def _print_summary(out_dir, channel, media, excluded, *, dry_run):
    print(f"{'Staging plan' if dry_run else 'Staged'} ({channel}): {out_dir}")
    print(f"Copied media: {media}")
    print(f"Excluded media: {len(excluded)}")
    for name in excluded:
        print(f"- {name}")


def _distribute_confirmed(sdk):
    """Confirm the documented distribute CLI form from the SDK itself."""
    for path in (sdk / "launcher/game/distribute.rpy", sdk / "doc/cli.html"):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if "distribute" in text and "--package" in text and "--no-update" in text:
            return True
    return False


def _distribute_argv(sdk, launcher, project, destination, packages):
    command = [str(launcher), "launcher", "distribute", str(project),
               "--destination", str(destination), "--no-update"]
    for package in packages or ():
        command.extend(["--package", package])
    return command


def distribute(sdk, project, destination, packages):
    """Run the SDK distribute CLI, or refuse when its command form is unconfirmed."""
    sdk = Path(sdk).resolve()
    launcher = sdk / ("renpy.exe" if sys.platform == "win32" else "renpy.sh")
    if not launcher.is_file() or not _distribute_confirmed(sdk):
        suspected = _distribute_argv(sdk, launcher, project, destination, packages)
        print(f"Cannot confirm the Ren'Py distribute CLI under {sdk}")
        print(f"Suspected command: {shlex.join(suspected)}")
        return 2
    command = _distribute_argv(sdk, launcher, project, destination, packages)
    print(f"Distribute command: {shlex.join(command)}")
    try:
        completed = subprocess.run(command, cwd=str(sdk))
    except OSError as exc:
        print(f"Failed to run Ren'Py distribute: {exc}")
        return 2
    return completed.returncode


def parse_packages(value):
    packages = [item.strip() for item in value.split(",") if item.strip()]
    if not packages:
        raise argparse.ArgumentTypeError("expected a comma separated package list")
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--channel", choices=CHANNELS, required=True)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--sdk", type=Path, default=None)
    parser.add_argument("--packages", type=parse_packages, default=None)
    args = parser.parse_args()
    if args.packages is not None and args.sdk is None:
        parser.error("--packages requires --sdk")
    root = args.root.resolve()
    out_dir = (args.out or root / ".local/build" / args.channel).resolve()
    violations = (collect_gate_violations(root) if args.channel == "public"
                  else collect_internal_violations(root))
    if violations:
        for violation in violations:
            print(f"- {violation}")
        print(f"{args.channel.title()} build gate: blocked")
        return 1
    print(f"Build gate: passed ({args.channel})")
    try:
        if args.dry_run:
            _, excluded, media = staging_plan(root, out_dir, args.channel)
        else:
            excluded = stage_build(root, out_dir, args.channel)
            media = _count_media(out_dir)
    except (DataError, OSError) as exc:
        print(f"Staging failed: {exc}")
        return 2
    _print_summary(out_dir, args.channel, media, excluded, dry_run=args.dry_run)
    if args.sdk is not None and not args.dry_run:
        return distribute(args.sdk, out_dir, out_dir / "dist", args.packages)
    return 0


if __name__ == "__main__":
    sys.exit(main())
