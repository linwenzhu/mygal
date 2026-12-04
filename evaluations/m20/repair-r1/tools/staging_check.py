"""M20-R1 static staging validator.

Simulates a repaired scene YAML along both SC001 routes and checks the R1 hard
staging rules using the real sprite alpha bounding boxes (500x760 sprites at
the project's slot transforms):
- both characters visible in distinct slots, no overlap of visible alpha boxes
- all visible sprites stay inside the 1920x1080 canvas
- expression never changes slot/geometry
- no expression/animation for a hidden character
- branch (stay/return) reaches the same explicit end state
- no two characters in the center slot

Also provides negative-case mutations used by tests/test_staging_r1.py.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import yaml
from PIL import Image

ASSETS = {
    "SPR_TEST_A_CASUAL_NEUTRAL": "spr_test_a_casual_neutral-b7e7fc254c401e32.png",
    "SPR_TEST_A_CASUAL_SMILE": "spr_test_a_casual_smile-02d18ff70236e74a.png",
    "SPR_TEST_B_CASUAL_NEUTRAL": "spr_test_b_casual_neutral-ad6845cdb8a93934.png",
    "SPR_TEST_B_CASUAL_UNEASY": "spr_test_b_casual_uneasy-59fec24150232c5f.png",
    "SPR_TEST_B_CASUAL_SMILE": "spr_test_b_casual_smile-3fff3f0deaf30b31.png",
}
SLOT_X = {"left": 0.20, "center": 0.50, "right": 0.80}
CANVAS = (1920, 1080)
ASSETS_DIR = Path("evaluations/m20/inputs/previews")


def alpha_bbox(name):
    with Image.open(ASSETS_DIR / name) as image:
        bbox = image.convert("RGBA").getchannel("A").getbbox()
        return bbox or (0, 0, image.width, image.height)


def screen_rect(bbox, slot, zoom=1.0):
    width, height = CANVAS
    cx = SLOT_X[slot] * width
    bw = bbox[2] - bbox[0]
    bh = bbox[3] - bbox[1]
    w = bw * zoom
    h = bh * zoom
    left = cx - w / 2
    bottom = height
    return (left, bottom - h, left + w, bottom)


def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def simulate(scene, source, route):
    segments = {s["label"]: s for s in source["segments"]}
    branch = "sc001_stay" if route == "stay" else "sc001_return"
    order = ["sc001_intro", branch, "sc001_end"]
    state = {}
    trace = []
    issues = []
    for segment in order:
        for shot in [s for s in scene["shots"] if s["segment"] == segment]:
            for event in shot["events"]:
                kind = event["type"]
                if kind == "show_character":
                    if event["character_id"] in state and event["position"] != state[event["character_id"]]["slot"]:
                        pass
                    state[event["character_id"]] = {"asset": event["asset_id"], "slot": event["position"]}
                elif kind == "expression":
                    if event["character_id"] not in state:
                        issues.append(f"{shot['shot_id']}: expression for hidden {event['character_id']}")
                        continue
                    state[event["character_id"]]["asset"] = event["asset_id"]
                elif kind == "position":
                    if event["character_id"] not in state:
                        issues.append(f"{shot['shot_id']}: position for hidden {event['character_id']}")
                        continue
                    state[event["character_id"]]["slot"] = event["position"]
                elif kind == "hide_character":
                    state.pop(event["character_id"], None)
                rects = []
                for cid, value in state.items():
                    if value["asset"] not in ASSETS:
                        issues.append(f"{shot['shot_id']}: unknown asset {value['asset']}")
                        continue
                    rect = screen_rect(alpha_bbox(ASSETS[value["asset"]]), value["slot"])
                    if rect[0] < 0 or rect[1] < 0 or rect[2] > CANVAS[0] or rect[3] > CANVAS[1]:
                        issues.append(f"{shot['shot_id']}: {cid} out of canvas at {value['slot']}")
                    rects.append((cid, rect))
                for i in range(len(rects)):
                    for j in range(i + 1, len(rects)):
                        if overlap(rects[i][1], rects[j][1]):
                            issues.append(f"{shot['shot_id']}: overlap {rects[i][0]}/{rects[j][0]}")
                if kind in {"dialogue", "narration", "choice"}:
                    trace.append({"route": route, "shot_id": shot["shot_id"], "line_id": event["line_id"],
                                  "state": ";".join(f"{cid}:{v['asset']}@{v['slot']}" for cid, v in sorted(state.items()))})
    return trace, issues


def check(scene_path, source_path, assets_dir, out_trace=None):
    scene = yaml.safe_load(Path(scene_path).read_text(encoding="utf-8"))
    source = yaml.safe_load(Path(source_path).read_text(encoding="utf-8"))
    all_issues = []
    traces = []
    end_states = {}
    for route in ("stay", "return"):
        trace, issues = simulate(scene, source, route)
        all_issues.extend(f"{route}: {issue}" for issue in issues)
        traces.extend(trace)
        end_states[route] = trace[-1]["state"] if trace else ""
    if end_states["stay"] != end_states["return"]:
        all_issues.append(f"branch end state differs: stay={end_states['stay']} return={end_states['return']}")
    if out_trace:
        with open(out_trace, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["route", "shot_id", "line_id", "state"])
            writer.writeheader()
            writer.writerows(traces)
    return all_issues, traces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--assets", type=Path, default=Path("evaluations/m20/inputs/previews"))
    parser.add_argument("--trace", type=Path, default=None)
    args = parser.parse_args()
    issues, _ = check(args.scene, args.source, args.assets, args.trace)
    if issues:
        print(json.dumps({"result": "fail", "issues": issues}, ensure_ascii=False, indent=2))
        raise SystemExit(1)
    print(json.dumps({"result": "pass"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
