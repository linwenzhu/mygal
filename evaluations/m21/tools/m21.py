"""Check or build MyGal's internal, deterministic storyboard playtests."""

import argparse
import csv
import json
from pathlib import Path
import os
import re
import secrets
import shutil

import yaml

from compiler import Compiler, channel
from staging import StageError, require

IGNORE = shutil.ignore_patterns("*.rpyc", "*.rpyc.tmp", "__pycache__", "saves", "cache")
TEST_SUPPORT = Path(__file__).resolve().parent.parent / "tests" / "native_support.rpy"


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "build", "blind"))
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--board", type=Path, action="append", required=True)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--out", type=Path, help="New isolated output directory")
    parser.add_argument("--legacy-safe", action="store_true", help="Log safe fallbacks for unversioned/v1 boards")
    parser.add_argument("--native-tests", action="store_true", help="Add Ren’Py replay and visual probes")
    return parser.parse_args()


def entry(compilers, *, blind, motion_lab=False):
    first = compilers[0]
    lines = ['label start:', '    scene', '    scene onlayer m21_back', '    stop music']
    for asset, item in first.assets.items():
        if item["type"] == "sfx":
            lines.append(f"    stop {channel(asset)}")
    if motion_lab:
        lines.extend(["    if m21_native_control():", "        jump m21_motion_lab"])
    if blind:
        lines.append("    menu:")
        for slot, compiler in enumerate(compilers, 1):
            lines.extend([f'        "试玩版本 {slot}":', f'            jump m21v{slot}_{compiler.source["start"]}'])
    else:
        lines.append(f'    jump {first.source["start"]}')
    return "\n".join(lines) + "\n"


def write_check(out, compiler):
    out.mkdir(parents=True, exist_ok=True)
    summary = {"scene": compiler.source["scene_id"], "paths": compiler.routes,
               "checks": len(compiler.trace), "diagnostics": compiler.diagnostics}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "trace.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in compiler.trace),
                                   encoding="utf-8")
    with (out / "state_trace.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("route", "line_id", "shot_id", "speaker", "event", "animation",
                         "characters", "background", "music", "sfx_started"))
        for row in compiler.trace:
            stage = row["stage"]
            line = compiler.lines.get(row["line_id"], {})
            writer.writerow((" / ".join(row["route"]), row["line_id"], row["shot_id"],
                             line.get("character_id"), row["event"]["type"], row["animation"],
                             json.dumps(stage["characters"], ensure_ascii=False),
                             stage["background"], stage["music"], " ".join(stage["sfx_channels"])))
    shots = compiler.board["shots"]
    view = [f"# {compiler.source['scene_id']} 分镜", "", "由 scene.yaml 生成。", ""]
    for shot in shots:
        view.extend([f"## {shot['shot_id']} · {shot['segment']}", "", shot["emotional_intent"], ""])
        for event in shot["events"]:
            details = " · ".join(f"{key}={value}" for key, value in event.items() if key != "type")
            view.append(f"- {event['type']}" + (f" · {details}" if details else ""))
        view.append("")
    (out / "storyboard.md").write_text("\n".join(view), encoding="utf-8")


def safe_output(path, root):
    require(not path.is_symlink() and not path.exists(), f"output already exists: {path}")
    resolved = path.resolve()
    require(not (resolved.is_relative_to(root) or root.is_relative_to(resolved)), "output overlaps runtime")
    return resolved


def setup_game(out, root):
    project = out / "project"
    shutil.copytree(root / "game", project / "game", ignore=IGNORE)
    for path in (project / "game/generated").glob("*.rpy"):
        if re.search(r"^label ", path.read_text(encoding="utf-8"), re.M):
            path.unlink()
    (project / "game/tests.rpy").unlink(missing_ok=True)
    options = project / "game/options.rpy"
    text = options.read_text(encoding="utf-8")
    updated, count = re.subn(r'^define config.save_directory = .+$',
                             'define config.save_directory = "MyGal-M21-Internal"', text, flags=re.M)
    require(count == 1, "could not isolate the M21 save namespace")
    options.write_text(updated, encoding="utf-8")
    return project


def audit_script(project, compiler, script_name):
    directory = project / "story/fixtures/scripts"
    directory.mkdir(parents=True)
    shutil.copyfile(compiler.root / "story/characters.yaml", project / "story/characters.yaml")
    content = dict(compiler.source)
    labels = set(compiler.segments)
    (directory / script_name.replace(".rpy", ".yaml")).write_text(
        yaml.safe_dump(content, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    try:
        count = compiler.dialogue.check_dialogue(project, strict=True)
    finally:
        shutil.rmtree(project / "story")
    require(labels == set(compiler.rendered), "compile skipped a frozen segment")
    return count


def build(out, compilers, *, blind, native):
    root = compilers[0].root
    project = setup_game(out, root)
    game = project / "game"
    strict = []
    # Audit all three scripts on their original labels before installing the
    # anonymized labels. The final namespaced source goes through SDK Lint.
    for comp in compilers:
        filename = f'{comp.source["scene_id"]}.rpy'
        path = game / "generated" / filename
        path.write_text(comp.render(), encoding="utf-8")
        (game / "script.rpy").write_text(entry([comp], blind=False), encoding="utf-8")
        strict.append(audit_script(project, comp, filename))
        path.unlink()

    motion_lab = native and len(compilers) == 1 and compilers[0].source["scene_id"] == "STG001"
    (game / "script.rpy").write_text(entry(compilers, blind=blind, motion_lab=motion_lab), encoding="utf-8")
    if motion_lab:
        shutil.copyfile(TEST_SUPPORT.with_name("motion_lab.rpy"), game / "motion_lab.rpy")
    (game / "generated/m21_resources.rpy").write_text(compilers[0].resources(), encoding="utf-8")
    for slot, compiler in enumerate(compilers, 1):
        prefix = f"m21v{slot}_" if blind else ""
        name = f"m21v{slot}" if blind else compiler.source["scene_id"]
        (game / f"generated/{name}.rpy").write_text(compiler.render(prefix=prefix), encoding="utf-8")
        write_check(out / "review" / name, compiler)
    if native:
        from native_cases import replay_script
        shutil.copyfile(TEST_SUPPORT, game / "native_support.rpy")
        (game / "tests.rpy").write_text(replay_script(compilers, blind), encoding="utf-8")
    return strict


def main():
    args = parse_args()
    if args.command == "blind":
        require(len(args.board) >= 2, "blind entry needs at least two boards")
        require(args.out is not None, "blind entry needs a new --out location")
        secrets.SystemRandom().shuffle(args.board)
    else:
        require(len(args.board) == 1, "check/build takes exactly one board")
    require(args.command == "check" or args.out is not None, "build needs a new --out location")
    require(not args.native_tests or args.command != "check", "--native-tests needs a build")
    compilers = [Compiler(args.runtime, board, args.source, legacy_safe=args.legacy_safe) for board in args.board]
    for comp in compilers:
        comp.render()
    if args.command == "blind":
        require(all(comp.source == compilers[0].source for comp in compilers), "blind boards require identical source")
    if args.out:
        out = safe_output(args.out, compilers[0].root)
        out.mkdir(parents=True)
        try:
            if args.command == "check":
                write_check(out, compilers[0])
            else:
                strict = build(out, compilers, blind=args.command == "blind", native=args.native_tests)
                print("Strict dialogue and options per build:", ", ".join(map(str, strict)))
            if args.command == "blind":
                # Review traces and identity mapping stay outside project/.
                mapping = {str(slot): path.name for slot, path in enumerate(args.board, 1)}
                with open(out / "anon-map.local.json", "x", encoding="utf-8", opener=_private_create) as f:
                    json.dump(mapping, f, ensure_ascii=False, indent=2)
                    f.write("\n")
        except Exception:
            # This invocation exclusively created the directory above.
            shutil.rmtree(out)
            raise
    print("Playable paths:", ", ".join(str(c.routes) for c in compilers))
    print("Recorded fallbacks/deduplications:", ", ".join(str(len(c.diagnostics)) for c in compilers))


def _private_create(path, flags):
    return os.open(path, flags, 0o600)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        raise SystemExit(f"M21: {exc}") from None
