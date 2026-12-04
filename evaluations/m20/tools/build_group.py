"""Build one isolated M20 Ren'Py project from a frozen scene YAML.

The same neutral renderer (render_scene.py) and neutral test suite are used for
every group, so group differences come only from the frozen design YAML.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_scene  # noqa: E402

IGNORE = shutil.ignore_patterns(".git", ".local", "saves", "cache", "*.rpyc", "*.rpyc.tmp")

NEUTRAL_TESTS = '''init python:
    import os

    def m20_capture(filename):
        directory = os.environ.get("MYGAL_EVIDENCE")
        if directory:
            os.makedirs(directory, exist_ok=True)
            renpy.screenshot(os.path.join(directory, filename))

testsuite m20:
    before testcase:
        $ _test.timeout = 20.0

    testcase save_stay:
        assert screen "main_menu"
        click id "start_game"
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase load_return:
        assert screen "main_menu"
        assert eval renpy.can_load("1-1")
        click id "main_load"
        assert screen "load"
        click id "file_load_1" until not screen "load"
        advance until screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase rollback_skip:
        click id "start_game"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        click id "quick_rollback"
        pause 0.3
        assert screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"

    testcase preferences:
        click id "main_preferences"
        assert screen "preferences"
        keysym "K_ESCAPE" until not screen "preferences"
        click id "start_game"
        advance until screen "choice"
        click id "quick_auto"
        assert eval preferences.afm_enable
        click id "quick_auto"
        assert eval not preferences.afm_enable
        click id "quick_skip"
        advance until screen "choice"
        click id "route_option_0"
        advance until "她跨过门槛，回身扶住门。"
        advance until screen "main_menu"
'''


def build(runtime, scene_yaml, source_yaml, out, prefix="", header=""):
    runtime = Path(runtime).resolve()
    out = Path(out).resolve()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(runtime, out / "project", ignore=IGNORE)
    project = out / "project"
    (project / "game/generated/SC001.rpy").unlink(missing_ok=True)
    render_scene.render(Path(source_yaml), Path(scene_yaml),
                        project / "game/generated/SC001.rpy", prefix=prefix, header=header)
    (project / "game/tests.rpy").write_text(NEUTRAL_TESTS, encoding="utf-8")
    return project


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--scene-yaml", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--header", default="M20 anonymous scene variant")
    args = parser.parse_args()
    project = build(args.runtime, args.scene_yaml, args.source, args.out, args.prefix, args.header)
    print(project)


if __name__ == "__main__":
    main()
