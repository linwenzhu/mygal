"""Build the three M20-R1 repaired SC001 projects and the anonymous R1 entry."""

from __future__ import annotations

import argparse
import csv
import json
import random
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_scene_v2  # noqa: E402
import repair_scene_v2  # noqa: E402
import staging_check  # noqa: E402

IGNORE = shutil.ignore_patterns(".git", ".local", "saves", "cache", "*.rpyc", "*.rpyc.tmp")

VISUAL = '''init python:
    import os, json

    _m20_frame = [0]
    _m20_log = os.environ.get("MYGAL_VISUAL_FRAMES")

    def _m20_bounds():
        result = {}
        for tag in ("lin", "zhou"):
            try:
                bounds = renpy.get_image_bounds(tag)
            except Exception:
                bounds = None
            result[tag] = list(bounds) if bounds else None
        return result

    def _m20_ok():
        rects = []
        for tag, value in _m20_bounds().items():
            if not value:
                continue
            x, y, w, h = value
            if w <= 0 or h <= 0:
                continue
            if x < 0 or y < 0 or x + w > 1920 or y + h > 1080:
                return False
            rects.append((x, y, w, h))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                a, b = rects[i], rects[j]
                if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                    return False
        return True

    def _m20_snapshot(line):
        if not _m20_log:
            return
        os.makedirs(_m20_log, exist_ok=True)
        _m20_frame[0] += 1
        renpy.screenshot(os.path.join(_m20_log, "frame-%03d.png" % _m20_frame[0]))
        state = {
            "frame": _m20_frame[0], "line": line, "bounds": _m20_bounds(),
            "showing": [tag for tag in ("lin", "zhou") if renpy.showing(tag)],
            "scene": renpy.get_return_stack(),
        }
        with open(os.path.join(_m20_log, "state.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(state, ensure_ascii=False) + "\\n")

    def _m20_callback(event, interact=True, **kwargs):
        if not interact:
            return
        if event == "end":
            _m20_snapshot(str(kwargs.get("who", "")) + "|" + str(kwargs.get("what", ""))[:40])

    config.all_character_callbacks.append(_m20_callback)
'''

TESTS = '''testsuite r1:
    before testcase:
        $ _test.timeout = 30.0

    testcase stay:
        click id "start_game"
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        assert eval _m20_ok()
        click id "route_option_0"
        advance until "好，你来按。"
        assert eval _m20_ok()
        advance until "是雨啊。"
        assert eval _m20_ok()
        advance until "她跨过门槛，回身扶住门。"
        assert eval _m20_ok()
        advance until screen "main_menu"

    testcase return_load:
        click id "main_load"
        assert screen "load"
        click id "file_load_1" until not screen "load"
        advance until screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        assert eval _m20_ok()
        advance until "她跨过门槛，回身扶住门。"
        assert eval _m20_ok()
        advance until screen "main_menu"

    testcase save_and_rollback:
        click id "start_game"
        advance until "嗯。只听这么多。"
        click id "quick_save"
        click id "file_save_1"
        assert eval renpy.can_load("1-1")
        keysym "K_ESCAPE" until not screen "save"
        advance until screen "choice"
        click id "route_option_0"
        advance until "好，你来按。"
        click id "quick_rollback"
        pause 0.3
        assert screen "choice"
        click id "route_option_1"
        advance until "先收好吧。今天不急着听。"
        assert eval _m20_ok()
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
        assert not eval preferences.afm_enable
        click id "quick_skip"
        advance until screen "choice"
        click id "route_option_0"
        advance until "她跨过门槛，回身扶住门。"
        assert eval _m20_ok()
        advance until screen "main_menu"
'''


def build_project(runtime, repaired_yaml, source_yaml, out, header):
    out = Path(out).resolve()
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(Path(runtime).resolve(), out / "project", ignore=IGNORE)
    project = out / "project"
    (project / "game/generated/SC001.rpy").unlink(missing_ok=True)
    render_scene_v2.render(Path(source_yaml), Path(repaired_yaml),
                           project / "game/generated/SC001.rpy", header=header)
    (project / "game/m20_visual.rpy").write_text(VISUAL, encoding="utf-8")
    (project / "game/tests.rpy").write_text(TESTS, encoding="utf-8")
    return project


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--anon", type=Path, default=Path(".local/m20/repair-r1/anonymous"))
    args = parser.parse_args()
    work = Path(args.work).resolve()
    (work / "state").mkdir(parents=True, exist_ok=True)
    (work / "evidence").mkdir(parents=True, exist_ok=True)
    defects = []
    all_issues = []
    for group in ("A", "B", "C"):
        original = Path(f"evaluations/m20/{group}/SC001/scene.yaml")
        source = Path("evaluations/m20/inputs/SC001.yaml")
        repaired = work / "state" / f"{group}-SC001-r1.yaml"
        scene, group_defects, _ = repair_scene_v2.repair(source, original, repaired)
        defects.extend(group_defects)
        issues, trace = staging_check.check(repaired, source, None)
        all_issues.extend(f"{group}: {issue}" for issue in issues)
        with open(work / "state" / f"{group}-state-trace.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["route", "shot_id", "line_id", "state"])
            writer.writeheader()
            writer.writerows(trace)
        project = build_project(args.runtime, repaired, source,
                                Path(args.out) / group, f"M20-R1 anonymous variant {group}")
        print(group, "project:", project, "defects:", len(group_defects), "staging issues:", len(issues))
    with open(work / "defects.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["variant", "segment", "shot_id", "line_or_event", "layer", "old", "new", "reason"])
        writer.writeheader()
        writer.writerows(defects)
    with open(work / "evidence" / "staging_check.json", "w", encoding="utf-8") as f:
        json.dump({"result": "fail" if all_issues else "pass", "issues": all_issues}, f, ensure_ascii=False, indent=2)
    # anonymous R1 entry with a fresh mapping (does not touch the original M20 entry/mapping)
    entry = Path(args.anon)
    if entry.exists():
        shutil.rmtree(entry)
    shutil.copytree(Path(args.runtime).resolve(), entry / "project", ignore=IGNORE)
    project = entry / "project"
    (project / "game/generated/SC001.rpy").unlink(missing_ok=True)
    order = [0, 1, 2]
    random.Random(20261205).shuffle(order)
    mapping = {}
    for slot, group_index in enumerate(order, 1):
        group = ("A", "B", "C")[group_index]
        mapping[f"m20v{slot}"] = group
        render_scene_v2.render(Path("evaluations/m20/inputs/SC001.yaml"),
                               work / "state" / f"{group}-SC001-r1.yaml",
                               project / f"game/generated/m20v{slot}.rpy",
                               prefix=f"m20v{slot}_",
                               header=f"M20-R1 anonymous playtest variant {slot}")
    (project / "game/script.rpy").write_text('''label start:
    stop music fadeout 0.2
    scene black
    menu:
        "试玩版本 R1-1":
            jump m20v1_sc001_intro
        "试玩版本 R1-2":
            jump m20v2_sc001_intro
        "试玩版本 R1-3":
            jump m20v3_sc001_intro
''', encoding="utf-8")
    (project / "game/m20_visual.rpy").write_text(VISUAL, encoding="utf-8")
    (project / "game/tests.rpy").write_text(TESTS.replace("testsuite r1:", "testsuite r1:"), encoding="utf-8")
    (entry / "map.local.json").write_text(json.dumps({"seed": 20261205, "mapping": mapping}, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print("anonymous entry:", project)


if __name__ == "__main__":
    main()
