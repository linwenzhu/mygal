"""Build the anonymous M20 playtest entry from the three SC001 variants.

The public repository never contains the group-to-variant mapping: the mapping
is written to a gitignored local file, and the built entry only exposes
"试玩版本 1/2/3".
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_scene  # noqa: E402

IGNORE = shutil.ignore_patterns(".git", ".local", "saves", "cache", "*.rpyc", "*.rpyc.tmp")

ENTRY = '''# M20 anonymous playtest entry. Group identities are intentionally not shown.

label start:
    stop music fadeout 0.2
    scene black
    menu:
        "试玩版本 1":
            jump m20v1_sc001_intro
        "试玩版本 2":
            jump m20v2_sc001_intro
        "试玩版本 3":
            jump m20v3_sc001_intro
'''

BLIND_TESTS = '''init python:
    import os

    def m20_capture(filename):
        directory = os.environ.get("MYGAL_EVIDENCE")
        if directory:
            os.makedirs(directory, exist_ok=True)
            renpy.screenshot(os.path.join(directory, filename))

testsuite blind:
    before testcase:
        $ _test.timeout = 30.0

    testcase variant1:
        click id "start_game"
        click id "route_option_0"
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        $ m20_capture("v1-stay.png")
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase variant1_load:
        click id "main_load"
        assert screen "load"
        click id "file_load_1" until not screen "load"
        advance until screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        $ m20_capture("v1-return.png")
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase variant2_smoke:
        click id "start_game"
        click id "route_option_1"
        advance until screen "choice"
        $ m20_capture("v2-choice.png")
        click id "route_option_0"
        advance until "好，你来按。"
        $ m20_capture("v2-stay.png")
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase variant3_smoke:
        click id "start_game"
        click id "route_option_2"
        advance until screen "choice"
        $ m20_capture("v3-choice.png")
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        $ m20_capture("v3-return.png")
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"
'''


def build(runtime, variants, out, mapping_path, seed=None):
    """variants: list of (group, scene_yaml, source_yaml) in group order."""
    out = Path(out).resolve()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(Path(runtime).resolve(), out / "project", ignore=IGNORE)
    project = out / "project"
    (project / "game/generated/SC001.rpy").unlink(missing_ok=True)
    order = [0, 1, 2]
    rng = random.Random(seed)
    rng.shuffle(order)
    mapping = {}
    for slot, group_index in enumerate(order, 1):
        group, scene_yaml, source_yaml = variants[group_index]
        mapping[f"m20v{slot}"] = group
        render_scene.render(Path(source_yaml), Path(scene_yaml),
                            project / f"game/generated/m20v{slot}.rpy",
                            prefix=f"m20v{slot}_",
                            header=f"M20 anonymous playtest variant {slot}")
    (project / "game/script.rpy").write_text(ENTRY, encoding="utf-8")
    (project / "game/tests.rpy").write_text(BLIND_TESTS, encoding="utf-8")
    Path(mapping_path).write_text(json.dumps({"seed": seed, "mapping": mapping}, ensure_ascii=False, indent=2) + "\n",
                                  encoding="utf-8")
    return project, mapping


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--scene-a", type=Path, required=True)
    parser.add_argument("--scene-b", type=Path, required=True)
    parser.add_argument("--scene-c", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    variants = [("A", args.scene_a, args.source), ("B", args.scene_b, args.source),
                ("C", args.scene_c, args.source)]
    project, mapping = build(args.runtime, variants, args.out, args.mapping, args.seed)
    print(project)
    print("mapping written to the local gitignored path (not printed)")


if __name__ == "__main__":
    main()
