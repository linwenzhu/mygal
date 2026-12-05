"""Attach native-only probes and summarize the actual M21 engine observations."""
import json
import os
from itertools import combinations
import re
import shutil
import subprocess
import sys

from PIL import Image
from native_cases import replay_script
from staging import CANVAS, MOTIONS, overlap

from freeze import ROOT, digest, json_bytes, put, require

NAMES = ("lint", "path1", "path2", "save", "load", "preferences_rollback")
MOTION = re.compile(r"    show .* at m21_(\w+)\(")
TRANSITION = {"dissolve": .5, "fade": 1.0}


def decorate(comp, project, support):
    shutil.copyfile(support, project / "game/native_support.rpy")
    put(project / "game/tests.rpy", replay_script([comp], False).encode())
    shutil.copyfile(ROOT / "tests/native_observers.rpy", project / "game/m24_native_observers.rpy")
    file = project / "game/generated/SC001.rpy"
    raw = file.read_text()
    pending, segment, probes, rows = None, None, {}, []
    for line_number, line in enumerate(raw.splitlines(), 1):
        if line.startswith("label "):
            segment = line.removeprefix("label ").removesuffix(":")
        match = MOTION.match(line)
        if match:
            kind = match.group(1)
            pending = kind if kind in MOTIONS or kind == "slide" else None
        cut = line.strip().removeprefix("with ") if line.startswith("    with ") else None
        active = pending if pending and line.startswith("    pause ") else cut
        if active:
            if cut:
                duration = TRANSITION.get(cut)
            else:
                duration = float(line.strip().split()[1])
            if duration:
                key = f"mid-{len(probes)+1:03}"
                probes[key] = {"kind": active, "duration": duration, "mid_at": round(duration * .5, 4),
                               "source_line_in_compiled_rpy": line_number, "segment": segment}
                rows.append(f"    show screen m24_clock({key!r}, {duration * .5}) onlayer top")
                # The observer runs above the transition. Hold the interaction
                # in the test copy so clicks cannot cancel the sampled render.
                if cut:
                    rows.append(f"    $ renpy.transition({cut})")
                rows.append(f"    $ renpy.pause({duration}, hard=True)")
                rows.append("    hide screen m24_clock onlayer top")
                pending = None
                continue
        rows.append(line)
    file.write_text("\n".join(rows) + "\n")
    return probes


def events(path, prefix):
    if not path.exists():
        return []
    marker = prefix + " "
    return [json.loads(line[len(marker):]) for line in path.read_text(errors="replace").splitlines()
            if line.startswith(marker)]


def bbox(pose, sprite, *, canvas=CANVAS):
    xalign, yalign = pose["x"], pose["y"]
    width, height = sprite.size
    scale = pose["zoom"]
    x = (canvas[0] - width * scale) * xalign + pose["xoffset"]
    y = (canvas[1] - height * scale) * yalign + pose["yoffset"]
    l, t, r, b = sprite.bbox
    return [round(x + l * scale, 2), round(y + t * scale, 2), round(x + r * scale, 2), round(y + b * scale, 2)]


def inspect_record(record, comp, *, stable):
    by_image = {"m21_" + key.lower(): value for key, value in comp.sprites.items()}
    boxes, issues = {}, []
    for name, pose in record["actors"].items():
        if pose["alpha"] <= .01:
            continue
        sprite = by_image.get(pose["image"])
        if sprite is None or pose["x"] is None or pose["y"] is None:
            issues.append("unresolved_pose_or_sprite")
            continue
        rect = bbox(pose, sprite)
        # The spoken interaction and the visible part of a deliberate animated
        # crop are reported separately. All author-bound paths also pass M21's
        # exact swept-alpha check before this probe runs.
        if rect[0] < -.02 or rect[1] < -.02 or rect[2] > CANVAS[0] + .02 or rect[3] > CANVAS[1] + .02:
            issues.append("settled_outside_canvas" if stable else "motion_crop_review")
        boxes[name] = rect
    seams = []
    for a, b in combinations(boxes.values(), 2):
        left, right = sorted((a, b))
        seams.append(round(right[0] - left[2], 2))
        if overlap(a, b):
            issues.append("settled_actor_overlap" if stable else "motion_overlap_review")
    # Dialog box is common to all projects. This is a prompt for human
    # review, not an inference that a face or text is occluded.
    lower = sorted(name for name, coords in boxes.items() if coords[3] > 850)
    return {"id": record["id"], "bbox": boxes, "middle_gap": min(seams, default=None),
            "issues": issues, "common_lower_panel_intersections": lower}


def summarize(native, comp, probes, graph):
    logs = native / "v1"
    stages = {name: events(logs / (name + ".log"), "M21_STAGE") for name in NAMES[1:]}
    state = {name: events(logs / (name + ".log"), "M24_STATE") for name in NAMES[1:]}
    expected = [[f"v1-p{i}-{line}" for line in branch["line_ids"]] for i, branch in enumerate(graph["routes"], 1)]
    paths_ok = all([r["id"] for r in stages[f"path{i}"]] == rows for i, rows in enumerate(expected, 1))
    checkpoints_ok = all(stages[name] and all(row["pass"] for row in stages[name]) for name in NAMES[1:])
    moves = [dict(row, testcase=name) for name in ("path1", "path2")
             for row in events(logs / (name + ".log"), "M24_MID")]
    frames = logs / "frames"
    frame_inventory = {}
    if frames.is_dir():
        for path in sorted(frames.glob("*.png")):
            with Image.open(path) as img:
                frame_inventory[path.stem] = {"size": list(img.size), "sha256": digest(path.read_bytes())}
    frame_keys = set().union(*(set(branch) for branch in expected))
    geometry = [inspect_record(row, comp, stable=True)
                for name in ("path1", "path2") for row in state[name]]
    motion = [inspect_record(row, comp, stable=False) | {"probe": probes.get(row["id"]), "frame": row["frame"],
                                                         "actors": row["actors"], "testcase": row["testcase"],
                                                         "transition_active": row["transition_active"]}
              for row in moves]
    active_channels = {channel for rows in state.values() for row in rows
                       for channel, file in row["sound"].items() if file}
    audio_by_path = {name: {channel: [row["id"] for row in state[name] if row["sound"].get(channel)]
                            for channel in sorted(active_channels)} for name in ("path1", "path2")}
    captured = {(row["testcase"], row["id"]) for row in moves if row["frame"] in frame_inventory
                and (probes[row["id"]]["kind"] not in TRANSITION or row["transition_active"])}
    targets = {(f"path{i}", key) for i, branch in enumerate(graph["routes"], 1)
               for key, probe in probes.items() if probe["segment"] in branch["segments"]}
    return {
        "route_counts": {f"path{i}": len(stages[f"path{i}"]) for i in (1, 2)},
        "path_exact": paths_ok, "settled_checks": checkpoints_ok,
        "strict_checkpoint_coverage": all(state[name] and len(state[name]) == len(stages[name]) for name in NAMES[1:]),
        "frames": frame_inventory, "all_line_frames": frame_keys <= frame_inventory.keys(),
        "middle_gap_min": min((row["middle_gap"] for row in geometry if row["middle_gap"] is not None), default=None),
        "stage_boxes": geometry, "midpoint_boxes": motion,
        "midpoint_missing": [f"{case}/{key}" for case, key in sorted(targets - captured)],
        "runtime_active_audio": sorted(active_channels), "audio_by_path": audio_by_path, "audio_listening": "unknown",
        "audio_authored": sorted({r["event"]["asset_id"] for r in comp.trace if r["event"]["type"] in {"sound", "music"}}),
    }


def run(sdk, tools, build, private, comp, graph):
    stage = private / "instrumented"
    shutil.copytree(build, stage)
    probes = decorate(comp, stage, tools.parent / "tests/native_support.rpy")
    with (private / "original-lint.log").open("x") as log:
        env = os.environ | {"RENPY_PATH_TO_SAVES": str(private / "lint-saves")}
        lint = subprocess.run([sdk, build, "lint"], stdout=log, stderr=subprocess.STDOUT, env=env)
    lint_log = (private / "original-lint.log").read_text(encoding="utf-8-sig", errors="replace")
    version = re.search(r"Ren'Py ([\d.]+) lint report", lint_log)
    require(lint.returncode == 0 and version is not None, "unaltered author project failed Ren'Py lint")
    # Lint may create logs and rpyc. Copy only the game source to author/
    # when packaging, so lint/temp diagnostics do not leak into the sample.
    native = private / "native"
    with (private / "runner.log").open("x") as log:
        result = subprocess.run([sys.executable, tools / "run_native.py", "--sdk", sdk,
                                 "--project", stage, "--out", native], stdout=log, stderr=subprocess.STDOUT)
    report = summarize(native, comp, probes, graph) if native.is_dir() else {}
    report.update(native_runner_exit=result.returncode, lint_exit=lint.returncode, sdk_version=version[1])
    put(private / "native-summary.json", json_bytes(report))
    return report
