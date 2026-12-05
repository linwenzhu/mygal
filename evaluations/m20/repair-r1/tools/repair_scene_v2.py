"""M20-R1 deterministic staging repair and validation (experimental).

Turns the three M20 SC001 scene YAMLs into repaired "R1" YAMLs with a
deterministic state model:
- explicit visible character state at every segment start (no hidden carry-over)
- no camera-level animation (no character_id) in the runtime
- unsafe absolute animations (slow_zoom/move_center/close_up/step_back) are
  downgraded to a static state and recorded
- expression only changes the image of an already-visible character
- background changes restore the explicit visible characters at their slots
- two characters may never share the same slot
- duplicated identical show events are merged

Also emits defects.csv, scene_state_trace.csv and a static staging check with
negative cases. The original M20 files are never overwritten.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import yaml

CENTER = {"center"}
SLOTS = {"left", "center", "right"}
UNSAFE_ANIM = {"slow_zoom", "move_center", "close_up", "step_back"}
SAFE_ANIM = {"enter_left", "enter_right", "fade_in", "fade_out", "shake", "bounce"}
SPRITE = {"SPR_TEST_A_CASUAL_NEUTRAL": ("CHR_TEST_A", "neutral", "left"),
          "SPR_TEST_A_CASUAL_SMILE": ("CHR_TEST_A", "smile", "left"),
          "SPR_TEST_B_CASUAL_NEUTRAL": ("CHR_TEST_B", "neutral", "right"),
          "SPR_TEST_B_CASUAL_UNEASY": ("CHR_TEST_B", "uneasy", "right"),
          "SPR_TEST_B_CASUAL_SMILE": ("CHR_TEST_B", "smile", "right")}
DEFAULT_SLOT = {"CHR_TEST_A": "left", "CHR_TEST_B": "right"}


def load(path):
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected mapping")
    return data


def save(path, data):
    Path(path).write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


class Repairer:
    def __init__(self, variant):
        self.variant = variant
        self.defects = []
        self.state = {}

    def defect(self, segment, shot, event, layer, old, new, reason):
        self.defects.append({"variant": self.variant, "segment": segment, "shot_id": shot,
                             "line_or_event": event, "layer": layer, "old": json.dumps(old, ensure_ascii=False),
                             "new": json.dumps(new, ensure_ascii=False), "reason": reason})

    def reset_segment(self, segment):
        self.state = {}
        self.first_shot = True

    def visible(self, cid):
        return self.state.get(cid)

    def slot_owner(self, slot):
        for cid, value in self.state.items():
            if value["slot"] == slot:
                return cid
        return None

    def fix_shot(self, segment, shot):
        events = shot.get("events", [])
        fixed = []
        background = [e for e in events if e.get("type") == "background"]
        rest = [e for e in events if e.get("type") != "background"]
        if background:
            bg = dict(background[-1])
            if events and events[0].get("type") != "background":
                self.defect(segment, shot["shot_id"], "background", "conversion",
                            "background not first", "moved to shot start", "scene clears the stage; background must run before character/expression")
            if len(background) > 1:
                self.defect(segment, shot["shot_id"], "background", "conversion",
                            f"{len(background)} backgrounds", "last one kept", "one background per shot")
            fixed.append(bg)
        if getattr(self, "first_shot", False):
            for cid in ("CHR_TEST_A", "CHR_TEST_B"):
                asset = "SPR_TEST_A_CASUAL_NEUTRAL" if cid == "CHR_TEST_A" else "SPR_TEST_B_CASUAL_NEUTRAL"
                slot = DEFAULT_SLOT[cid]
                fixed.append({"type": "show_character", "character_id": cid, "asset_id": asset, "position": slot})
                self.state[cid] = {"asset": asset, "slot": slot}
                self.defect(segment, shot["shot_id"], "segment-start", "conversion", None,
                            {"show_character": cid, "asset": asset, "slot": slot},
                            "explicit deterministic state at segment start")
            self.first_shot = False
        for event in rest:
            etype = event.get("type")
            if etype == "animation":
                anim = event.get("animation")
                cid = event.get("character_id")
                if anim in UNSAFE_ANIM or cid is None:
                    self.defect(segment, shot["shot_id"], "animation", "renderer",
                                event, {"type": "noop"}, "absolute/camera animation disabled in R1; static staging keeps the designed rhythm")
                    continue
                if anim not in SAFE_ANIM:
                    self.defect(segment, shot["shot_id"], "animation", "conversion", event, {"type": "noop"}, "unsupported animation")
                    continue
                if self.visible(cid) is None:
                    self.defect(segment, shot["shot_id"], "animation", "conversion", event, {"type": "noop"}, "animation for hidden character")
                    continue
                fixed.append(event)
                continue
            if etype == "position":
                target = event.get("position")
                cid = event.get("character_id")
                if self.visible(cid) is None:
                    self.defect(segment, shot["shot_id"], "position", "conversion", event, {"type": "noop"}, "position for hidden character")
                    continue
                other_visible = [c for c in self.state if c != cid]
                if target in CENTER and other_visible:
                    self.defect(segment, shot["shot_id"], "position", "conversion", event, {"type": "noop"}, "center move is unsafe while another character is visible (real 500px sprites overlap); centered pose downgraded to static current slot")
                    continue
                fixed.append({**event, "animation": None} if "animation" in event else event)
                if "animation" in event:
                    fixed[-1].pop("animation", None)
                if target in CENTER:
                    self.defect(segment, shot["shot_id"], "position", "conversion", event, {**event, "animation": "removed"}, "center move kept as static position; absolute move animation disabled")
                self.state[cid]["slot"] = target
                continue
            if etype in {"show_character", "expression"}:
                asset = event.get("asset_id")
                if asset not in SPRITE:
                    self.defect(segment, shot["shot_id"], etype, "conversion", event, {"type": "noop"}, "unknown sprite asset")
                    continue
                cid = event.get("character_id") or SPRITE[asset][0]
                if cid != SPRITE[asset][0]:
                    self.defect(segment, shot["shot_id"], etype, "conversion", event, {"type": "noop"}, "sprite does not belong to character")
                    continue
                if etype == "show_character":
                    slot = event.get("position") or (self.visible(cid) or {}).get("slot") or DEFAULT_SLOT[cid]
                    if slot not in SLOTS:
                        self.defect(segment, shot["shot_id"], etype, "conversion", event, {"position": DEFAULT_SLOT[cid]}, "invalid/missing slot")
                        slot = DEFAULT_SLOT[cid]
                    owner = self.slot_owner(slot)
                    if owner not in (None, cid):
                        self.defect(segment, shot["shot_id"], etype, "conversion", event,
                                    {"position": DEFAULT_SLOT[cid]}, f"slot {slot} already occupied by {owner}")
                        slot = DEFAULT_SLOT[cid]
                    if slot == "center" and any(c != cid for c in self.state):
                        self.defect(segment, shot["shot_id"], etype, "conversion", event,
                                    {"position": DEFAULT_SLOT[cid]}, "center while another character is visible would overlap real 500px sprites")
                        slot = DEFAULT_SLOT[cid]
                    old = self.visible(cid)
                    new = {"asset": asset, "slot": slot}
                    if old == new:
                        self.defect(segment, shot["shot_id"], etype, "renderer", event, {"type": "noop"}, "duplicate identical show state merged")
                        continue
                    animation = event.get("animation")
                    if animation in UNSAFE_ANIM:
                        self.defect(segment, shot["shot_id"], "show_character", "conversion", event, {"animation": None}, "absolute animation disabled")
                        animation = None
                    clean = {"type": "show_character", "character_id": cid, "asset_id": asset, "position": slot}
                    if animation in SAFE_ANIM:
                        clean["animation"] = animation
                    fixed.append(clean)
                    self.state[cid] = new
                else:
                    if self.visible(cid) is None:
                        self.defect(segment, shot["shot_id"], etype, "conversion", event, {"type": "noop"}, "expression cannot create a hidden character")
                        continue
                    if self.state[cid]["asset"] == asset:
                        self.defect(segment, shot["shot_id"], etype, "renderer", event, {"type": "noop"}, "duplicate expression merged")
                        continue
                    fixed.append({"type": "expression", "character_id": cid, "asset_id": asset})
                    self.state[cid]["asset"] = asset
                continue
            if etype == "hide_character":
                cid = event.get("character_id")
                if self.visible(cid) is None:
                    self.defect(segment, shot["shot_id"], etype, "conversion", event, {"type": "noop"}, "hide for hidden character")
                    continue
                self.state.pop(cid, None)
                fixed.append(event)
                continue
            fixed.append(event)
        shot = dict(shot)
        shot["events"] = fixed
        return shot


def repair(source_path, scene_path, out_path, variants=None):
    scene = load(scene_path)
    source = load(source_path)
    repairer = Repairer(scene.get("scene_id", ""))
    segments = [seg["label"] for seg in source["segments"]]
    shots = []
    current_segment = None
    for shot in scene["shots"]:
        segment = shot["segment"]
        if segment != current_segment:
            current_segment = segment
            repairer.reset_segment(segment)
        shots.append(repairer.fix_shot(segment, shot))
    scene = dict(scene)
    scene["shots"] = shots
    scene["r1_repair"] = {"variant": scene.get("scene_id"), "rules": "M20-R1 deterministic staging repair"}
    save(out_path, scene)
    return scene, repairer.defects, segments


def state_trace(scene, source, out_csv):
    rows = []
    segments = {seg["label"]: seg for seg in source["segments"]}
    # simulate both route entries for sc001
    routes = [("stay", "sc001_stay"), ("return", "sc001_return")]
    for route_name, branch in routes:
        state = {}
        trace_segments = ["sc001_intro", branch, "sc001_end"]
        for segment in trace_segments:
            seg = segments[segment]
            for shot in scene["shots"]:
                if shot["segment"] != segment:
                    continue
                for event in shot["events"]:
                    etype = event["type"]
                    if etype == "show_character":
                        state[event["character_id"]] = {"asset": event["asset_id"], "slot": event["position"]}
                    elif etype == "expression":
                        state[event["character_id"]]["asset"] = event["asset_id"]
                    elif etype == "position":
                        state[event["character_id"]]["slot"] = event["position"]
                    elif etype == "hide_character":
                        state.pop(event["character_id"], None)
                    elif etype in {"dialogue", "narration", "choice"}:
                        rows.append({"variant": scene.get("scene_id"), "route": route_name,
                                     "segment": segment, "shot_id": shot["shot_id"], "line_id": event["line_id"],
                                     "visible": ";".join(f"{cid}:{v['asset']}@{v['slot']}" for cid, v in sorted(state.items())),
                                     "reason": event["type"]})
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["variant", "route", "segment", "shot_id", "line_id", "visible", "reason"])
        writer.writeheader()
        writer.writerows(rows)
    return rows
