"""Mechanical conversion for M20 A-group native designs.

A-group native output is a free-form but line-explicit storyboard. The neutral
conversion stage only re-groups the already-designed shots into the project
scene YAML; it does not add or change staging decisions. Events are taken from
the design's explicit ``事件序列`` lines. Missing terminal jumps are appended
from the frozen source (a mechanical mapping rule recorded in mapping-notes).
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

SECTION = re.compile(r"^#{2,4}\s+(?:镜头\s+)?(S?\d+|SH\d+)")
SECTION_LABEL = re.compile(r"`(sc00[123]_[a-z_]+)`")
NUMBERED = re.compile(r"^\s*\d+\.\s+(.*)$")
KINDS = ("show_character", "hide_character", "expression", "position", "animation",
         "background", "dialogue", "narration", "music", "stop_music", "sound",
         "transition", "pause", "choice", "jump")
ASSET = re.compile(r"(BG_TEST_[A-Z_]+|SPR_TEST_[A-Z_]+|BGM_TEST_[A-Z_]+|SFX_TEST_[A-Z_]+)")
CHAR = re.compile(r"(CHR_TEST_[AB])")
LINE = re.compile(r"(SC\d{3}_L\d{3})")
POS = re.compile(r"position\s*[`:=]?\s*(left|center|right)|\b(left|center|right)\b")
ANIM = re.compile(r"(enter_left|enter_right|move_center|close_up|step_back|slow_zoom|shake|bounce|fade_in|fade_out)")
TARGET = re.compile(r"(sc00[123]_[a-z_]+)")
FADEIN = re.compile(r"fadein\s*[`:=]?\s*([0-9.]+)")
FADEOUT = re.compile(r"fadeout\s*[`:=]?\s*([0-9.]+)")
SECONDS = re.compile(r"(?:seconds?\s*[`:=]?\s*)?([0-9]+(?:\.[0-9]+)?)\s*(?:秒|s\b|$)")


def parse_events(block_lines):
    events = []
    for line in block_lines:
        match = NUMBERED.match(line)
        if not match:
            continue
        rest = match.group(1)
        token = re.search(r"`([^`]+)`", rest)
        if not token:
            continue  # prose note, not an executable event line
        first_word = re.split(r"[\s:：]", token.group(1).strip())[0]
        if first_word not in KINDS:
            continue  # backticked prose, not an event
        events.append(parse_any(rest))
    return events


def parse_any(text):
    kind = next((k for k in KINDS if re.search(rf"\b{k}\b", text)), None)
    if kind is None:
        raise ValueError(f"cannot determine event kind: {text}")
    assets = ASSET.findall(text)
    chars = CHAR.findall(text)
    lines = LINE.findall(text)
    anims = ANIM.findall(text)
    positions = [a or b for a, b in POS.findall(text)]
    if kind == "background":
        return {"type": "background", "asset_id": assets[0], **({"transition": "fade" if "fade" in text and "fadein" not in text else ("dissolve" if "dissolve" in text else "")} if ("transition" in text or "fade" in text) else {})}
    if kind == "show_character":
        event = {"type": "show_character", "character_id": chars[0], "asset_id": assets[0], "position": positions[0] if positions else "center"}
        if anims:
            event["animation"] = anims[0]
        return event
    if kind == "hide_character":
        return {"type": "hide_character", "character_id": chars[0]}
    if kind == "expression":
        return {"type": "expression", "character_id": chars[0], "asset_id": assets[0]}
    if kind == "position":
        event = {"type": "position", "character_id": chars[0], "position": positions[0]}
        if anims:
            event["animation"] = anims[0]
        return event
    if kind == "animation":
        event = {"type": "animation", "animation": anims[0]}
        if chars:
            event["character_id"] = chars[0]
        return event
    if kind in {"dialogue", "narration", "choice"}:
        return {"type": kind, "line_id": lines[0]}
    if kind == "music":
        event = {"type": "music", "asset_id": assets[0]}
        if fade := FADEIN.search(text):
            event["fadein"] = float(fade.group(1))
        return event
    if kind == "stop_music":
        event = {"type": "stop_music"}
        if fade := FADEOUT.search(text):
            event["fadeout"] = float(fade.group(1))
        return event
    if kind == "sound":
        return {"type": "sound", "asset_id": assets[0]}
    if kind == "transition":
        return {"type": "transition", "transition": "fade" if "fade" in text else "dissolve"}
    if kind == "pause":
        if sec := re.search(r"([0-9]+(?:\.[0-9]+)?)", text):
            return {"type": "pause", "seconds": float(sec.group(1))}
        raise ValueError(f"cannot parse pause: {text}")
    if kind == "jump":
        return {"type": "jump", "target": TARGET.findall(text)[0]}
    raise ValueError(f"unsupported event: {text}")


def convert(native_path, source_path, out_path):
    text = Path(native_path).read_text(encoding="utf-8")
    source = yaml.safe_load(Path(source_path).read_text(encoding="utf-8"))
    source_segments = {seg["label"]: seg for seg in source["segments"]}
    line_to_segment = {}
    for seg in source["segments"]:
        for line in seg["lines"]:
            line_to_segment[line["line_id"]] = seg["label"]
    lines = text.splitlines()
    section = None
    shot_blocks = []
    current = None
    for line in lines:
        if match := re.match(r"^#{2,4}\s+(?:镜头\s+S?(\d+)|SH(\d+))\b", line):
            if current is not None:
                shot_blocks.append(current)
            current = {"number": len(shot_blocks) + 1, "segment": None, "lines": []}
            continue
        if current is not None:
            if line.strip().startswith("- 段落：") and (m := SECTION_LABEL.search(line)):
                current["segment"] = m.group(1)
            current["lines"].append(line)
    if current is not None:
        shot_blocks.append(current)
    parsed = []
    for index, block in enumerate(shot_blocks, 1):
        events = parse_events(block["lines"])
        line_events = [e["line_id"] for e in events if e["type"] in {"dialogue", "narration", "choice"}]
        segment = block["segment"]
        if segment is None:
            segment = line_to_segment[line_events[0]] if line_events else None
        demand(segment in source_segments, f"shot {index}: unknown segment {segment}")
        parsed.append({"index": index, "segment": segment, "events": events})
    last_of_segment = {}
    for item in parsed:
        last_of_segment[item["segment"]] = item["index"]
    shots = []
    for item in parsed:
        index, segment, events = item["index"], item["segment"], item["events"]
        is_last = last_of_segment[segment] == index
        terminal_kinds = {event["type"] for event in events[-1:]} if events else set()
        if is_last and "next" in source_segments[segment] and terminal_kinds.isdisjoint({"jump"}):
            events.append({"type": "jump", "target": source_segments[segment]["next"]})
        shots.append({"shot_id": f"{source['scene_id']}_SH{index:02d}", "segment": segment,
                      "emotional_intent": f"保留 A 组原生镜头 {index:02d} 的演出顺序（中立转换占位）",
                      "events": events})
    result = {"scene_id": source["scene_id"], "route_id": source["route_id"],
              "source_script": f"story/fixtures/scripts/{source['scene_id']}.yaml", "shots": shots}
    Path(out_path).write_text(yaml.safe_dump(result, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return result


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = convert(args.native, args.source, args.out)
    print(f"converted {len(result['shots'])} shots")


if __name__ == "__main__":
    main()
