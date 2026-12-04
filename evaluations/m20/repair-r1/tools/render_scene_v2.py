"""Neutral M20 scene.yaml -> Ren'Py renderer.

This is the single mechanical implementation used for every M20 group. It does
not design anything: it renders the frozen project scene YAML (which the neutral
conversion stage produced from each native design) into a Ren'Py scene file with
the project's registered image/audio names and ATL transforms.

Unsupported capabilities are reported as errors instead of being silently
dropped, so the environment record can list them.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

CHARS = {"CHR_TEST_A": {"name": "lin", "game_name": "lin"},
         "CHR_TEST_B": {"name": "zhou", "game_name": "zhou"}}
IMAGES = {
    "BG_TEST_ROOM_DAY": "room day",
    "BG_TEST_ROOM_NIGHT": "room night",
    "SPR_TEST_A_CASUAL_NEUTRAL": "lin neutral",
    "SPR_TEST_A_CASUAL_SMILE": "lin smile",
    "SPR_TEST_B_CASUAL_NEUTRAL": "zhou neutral",
    "SPR_TEST_B_CASUAL_UNEASY": "zhou uneasy",
    "SPR_TEST_B_CASUAL_SMILE": "zhou smile",
}
AUDIO = {"BGM_TEST_DAILY", "SFX_TEST_TAPE", "SFX_TEST_RAIN"}
SLOT = {"left": "slot_left", "center": "slot_center", "right": "slot_right"}
POSITIONAL_ANIM = {"enter_left", "enter_right", "move_center", "slow_zoom"}
ADDITIVE_ANIM = {"fade_in", "fade_out", "shake", "bounce", "close_up", "step_back"}
TRANSITIONS = {"fade", "dissolve"}


class RenderError(ValueError):
    pass


def demand(condition, message):
    if not condition:
        raise RenderError(message)


def load_yaml(path):
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    demand(isinstance(data, dict), f"{path}: expected a mapping")
    return data


def line_map(source):
    result = {}
    order = []
    for segment in source["segments"]:
        for line in segment["lines"]:
            key = line["line_id"]
            demand(key not in result, f"duplicate line id {key}")
            result[key] = line
            order.append(key)
    return result, order


def render_event(event, state, source_lines, out, prefix, indent="    "):
    kind = event.get("type")
    if kind == "background":
        asset = event["asset_id"]
        demand(asset in IMAGES, f"unsupported background asset {asset}")
        out.append(f"{indent}scene {IMAGES[asset]}")
        if "transition" in event:
            demand(event["transition"] in TRANSITIONS, f"unsupported transition {event['transition']}")
            out.append(f"{indent}with {event['transition']}")
        # scene clears the stage; restore visible characters from tracked state
        for char_id, (expr, slot) in sorted(state["visible"].items()):
            out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}")
        return
    if kind == "show_character":
        char_id = event["character_id"]
        demand(char_id in CHARS, f"unknown character {char_id}")
        asset = event["asset_id"]
        demand(asset in IMAGES, f"unsupported sprite asset {asset}")
        position = event["position"]
        demand(position in SLOT, f"unsupported position {position}")
        expr = asset.replace("SPR_TEST_", "").lower()
        expr = {"a_casual_neutral": "neutral", "a_casual_smile": "smile",
                "b_casual_neutral": "neutral", "b_casual_uneasy": "uneasy",
                "b_casual_smile": "smile"}.get(expr)
        demand(expr is not None, f"unsupported sprite {asset}")
        slot = SLOT[position]
        anim = event.get("animation")
        if anim is not None:
            demand(anim in POSITIONAL_ANIM | ADDITIVE_ANIM, f"unsupported animation {anim}")
            if anim in POSITIONAL_ANIM:
                out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {anim}")
                slot = _slot_of_anim(anim) or slot
            else:
                out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}, {anim}")
        else:
            out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}")
        state["visible"][char_id] = (expr, slot)
        return
    if kind == "hide_character":
        char_id = event["character_id"]
        demand(char_id in CHARS, f"unknown character {char_id}")
        transition = event.get("transition")
        out.append(f"{indent}hide {CHARS[char_id]['name']}")
        if transition is not None:
            demand(transition in TRANSITIONS, f"unsupported transition {transition}")
            out.append(f"{indent}with {transition}")
        state["visible"].pop(char_id, None)
        return
    if kind == "expression":
        char_id = event["character_id"]
        asset = event["asset_id"]
        demand(char_id in state["visible"], f"expression for hidden character {char_id}")
        expr = _expr_of(asset)
        out.append(f"{indent}show {CHARS[char_id]['name']} {expr}")
        old = state["visible"].get(char_id)
        if old is not None:
            state["visible"][char_id] = (expr, old[1])
        else:
            state["visible"][char_id] = (expr, "slot_center")
        return
    if kind == "position":
        char_id = event["character_id"]
        position = event["position"]
        demand(position in SLOT, f"unsupported position {position}")
        expr, _ = state["visible"].get(char_id, ("neutral", "slot_center"))
        slot = SLOT[position]
        anim = event.get("animation")
        if anim is not None:
            demand(anim in POSITIONAL_ANIM | ADDITIVE_ANIM, f"unsupported animation {anim}")
            if anim in POSITIONAL_ANIM:
                out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {anim}")
                slot = _slot_of_anim(anim) or slot
            else:
                out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}, {anim}")
        else:
            out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}")
        state["visible"][char_id] = (expr, slot)
        return
    if kind == "animation":
        char_id = event["character_id"]
        anim = event["animation"]
        demand(anim in ADDITIVE_ANIM, f"R1 only allows additive character animation, got {anim}")
        demand(char_id in state["visible"], f"animation for hidden character {char_id}")
        expr, slot = state["visible"].get(char_id, ("neutral", "slot_center"))
        if anim in POSITIONAL_ANIM:
            out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {anim}")
            slot = _slot_of_anim(anim) or slot
        else:
            out.append(f"{indent}show {CHARS[char_id]['name']} {expr} at {slot}, {anim}")
        state["visible"][char_id] = (expr, slot)
        return
    if kind in {"dialogue", "narration"}:
        line_id = event["line_id"]
        demand(line_id in source_lines, f"unknown line id {line_id}")
        line = source_lines[line_id]
        text = json.dumps(line["text"], ensure_ascii=False)
        if kind == "narration" or "character_id" not in line:
            out.append(f'{indent}"{line["text"]}"  # {line_id}'.replace(f'"{line["text"]}"', text))
        else:
            speaker = CHARS[line["character_id"]]["name"]
            out.append(f"{indent}{speaker} {text}  # {line_id}")
        return
    if kind == "music":
        asset = event["asset_id"]
        demand(asset in AUDIO, f"unsupported music asset {asset}")
        fadein = event.get("fadein")
        suffix = f" fadein {fadein}" if fadein is not None else ""
        out.append(f"{indent}play music {asset}{suffix}")
        return
    if kind == "stop_music":
        fadeout = event.get("fadeout")
        suffix = f" fadeout {fadeout}" if fadeout is not None else ""
        out.append(f"{indent}stop music{suffix}")
        return
    if kind == "sound":
        asset = event["asset_id"]
        demand(asset in AUDIO, f"unsupported sound asset {asset}")
        out.append(f"{indent}play sound {asset}")
        return
    if kind == "pause":
        out.append(f"{indent}pause {event['seconds']}")
        return
    if kind == "transition":
        demand(event["transition"] in TRANSITIONS, f"unsupported transition {event['transition']}")
        out.append(f"{indent}with {event['transition']}")
        return
    if kind == "choice":
        line_id = event["line_id"]
        demand(line_id in source_lines, f"unknown line id {line_id}")
        line = source_lines[line_id]
        demand(line.get("type") == "choice", f"{line_id}: not a choice line")
        out.append(f"{indent}menu:")
        for option in line["options"]:
            out.append(f'{indent}    "{option["text"]}":  # {option["option_id"]}')
            out.append(f'{indent}        jump {prefix}{option["target"]}')
        state["finished"] = True
        return
    if kind == "jump":
        out.append(f"{indent}jump {prefix}{event['target']}")
        state["finished"] = True
        return
    if kind == "show_cg":
        raise RenderError("show_cg is registered but no CG asset exists in this S0 set")
    raise RenderError(f"unsupported event type {kind!r}")


def _expr_of(asset):
    mapping = {"SPR_TEST_A_CASUAL_NEUTRAL": "neutral", "SPR_TEST_A_CASUAL_SMILE": "smile",
               "SPR_TEST_B_CASUAL_NEUTRAL": "neutral", "SPR_TEST_B_CASUAL_UNEASY": "uneasy",
               "SPR_TEST_B_CASUAL_SMILE": "smile"}
    demand(asset in mapping, f"unsupported sprite {asset}")
    return mapping[asset]


def _slot_of_anim(anim):
    return {"enter_left": "slot_left", "enter_right": "slot_right",
            "move_center": "slot_center", "slow_zoom": "slot_center"}.get(anim)


def render(source_path, scene_path, out_path, prefix="", header=None):
    source = load_yaml(source_path)
    scene = load_yaml(scene_path)
    source_lines, _ = line_map(source)
    segments = {segment["label"]: segment for segment in source["segments"]}
    out = []
    if header:
        out.extend(f"# {line}" for line in header.splitlines())
        out.append("")
    starts = {}
    for index, shot in enumerate(scene["shots"]):
        starts.setdefault(shot["segment"], []).append(index)
    state = {}
    started = set()
    for index, shot in enumerate(scene["shots"]):
        label = shot["segment"]
        if label not in started:
            out.append(f"label {prefix}{label}:")
            started.add(label)
            state[label] = {"visible": {}, "finished": False}
        shot_state = state[label]
        for event in shot["events"]:
            render_event(event, shot_state, source_lines, out, prefix)
        segment = segments[label]
        is_last = starts[label][-1] == index
        if is_last:
            if not shot_state["finished"]:
                if "next" in segment:
                    out.append(f"    jump {prefix}{segment['next']}")
                else:
                    out.append("    return")
            out.append("")
    Path(out_path).write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--scene", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--header", default=None)
    args = parser.parse_args()
    render(args.source, args.scene, args.out, args.prefix, args.header)


if __name__ == "__main__":
    main()
