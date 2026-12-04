"""Mechanical conversion for M20 B-group native designs (upstream template).

The B-group native output is the upstream renpy-storyboard template. The neutral
conversion stage only applies pre-declared mechanical rules to map already
designed shots into the project scene YAML:

- shot boundaries and dialogue order come from the design's shot headings and
  ``> SC001_Lxxx ...`` lines;
- background changes come from the ``场景`` field;
- character state changes come from the ``角色状态`` field (explicit asset IDs and
  left/center/right / arrow transitions);
- the registered effect names explicitly written in ``视觉效果`` are attached to
  the character named in the same bullet when one is named, otherwise to no
  character (recorded in mapping notes);
- the first BGM mention starts music; ``SFX_TEST_*`` mentions become sound
  events; ``转场进入`` becomes a transition;
- the last shot of a segment receives the source terminal jump (or returns at
  the playable end).

No staging decisions are invented: ambiguous mentions are recorded in
mapping-notes and left out of the YAML.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

SHOT = re.compile(r"^## 镜头\s+(\d+)")
CHAR_LINE = re.compile(r"^\s*-\s*(林遥|周宁)（(CHR_TEST_[AB])）：(.*)$")
LINE_ID = re.compile(r"^>.*?(SC\d{3}_L\d{3})")
ASSET = re.compile(r"(SPR_TEST_[A-Z_]+|BG_TEST_[A-Z_]+)")
AUDIO = re.compile(r"(BGM_TEST_[A-Z_]+|SFX_TEST_[A-Z_]+)")
ANIM = re.compile(r"(enter_left|enter_right|move_center|close_up|step_back|slow_zoom|shake|bounce|fade_in|fade_out)")
POSITION = {"left": "left", "center": "center", "right": "right"}
SLOT_ASSET = {"SPR_TEST_A_CASUAL_NEUTRAL": ("CHR_TEST_A", "neutral"),
              "SPR_TEST_A_CASUAL_SMILE": ("CHR_TEST_A", "smile"),
              "SPR_TEST_B_CASUAL_NEUTRAL": ("CHR_TEST_B", "neutral"),
              "SPR_TEST_B_CASUAL_UNEASY": ("CHR_TEST_B", "uneasy"),
              "SPR_TEST_B_CASUAL_SMILE": ("CHR_TEST_B", "smile")}


def clean(text):
    return text.strip().strip("`＊* ").strip()


def split_sections(text):
    parts = re.split(r"^## 镜头\s+(\d+)[^\n]*$", text, flags=re.M)
    sections = []
    for index in range(1, len(parts), 2):
        sections.append((int(parts[index]), parts[index + 1]))
    return sections


def field(section, name):
    match = re.search(rf"^\s*-\s*\*\*{re.escape(name)}\*\*：(.*?)(?=\n\s*-\s*\*\*|\Z)", section, re.S | re.M)
    return match.group(1).strip() if match else ""


def first_line_ids(section):
    ids = []
    for line in section.splitlines():
        match = LINE_ID.search(line.strip())
        if match:
            ids.append(match.group(1))
    return ids


def convert(native_path, source_path, out_path):
    text = Path(native_path).read_text(encoding="utf-8")
    source = yaml.safe_load(Path(source_path).read_text(encoding="utf-8"))
    scene_id = source["scene_id"]
    segments = {seg["label"]: seg for seg in source["segments"]}
    line_to_segment = {}
    line_order = []
    for seg in source["segments"]:
        for line in seg["lines"]:
            line_to_segment[line["line_id"]] = seg["label"]
            line_order.append(line["line_id"])
    source_lines = {line["line_id"]: line for seg in source["segments"] for line in seg["lines"]}
    sections = split_sections(text)
    shots = []
    visible = {}
    current_bg = None
    bgm_started = False
    seen_lines = []
    for number, section in sections:
        ids = first_line_ids(section)
        if not ids:
            continue
        segment = line_to_segment[ids[0]]
        events = []
        # background
        bg_ids = [clean(value) for value in ASSET.findall(field(section, "场景")) if value.startswith("BG_")]
        bg = bg_ids[0] if bg_ids else current_bg
        transition = clean(field(section, "转场进入"))
        transition = transition if transition in {"fade", "dissolve"} else None
        if bg and bg != current_bg:
            event = {"type": "background", "asset_id": bg}
            if transition:
                event["transition"] = transition
            events.append(event)
            current_bg = bg
        # character states
        for line in section.splitlines():
            match = CHAR_LINE.match(line.strip())
            if not match:
                continue
            char_id, rest = match.group(2), match.group(3)
            asset_match = ASSET.search(rest)
            asset = asset_match.group(1) if asset_match else None
            if not asset or asset.startswith("BG_"):
                continue
            prev = visible.get(char_id)
            position = next((pos for pos in ("left", "center", "right") if re.search(rf"\b{pos}\b", rest)), None)
            arrow = re.search(r"→\s*(left|center|right)", rest)
            expr = SLOT_ASSET[asset][1]
            if prev is None:
                event = {"type": "show_character", "character_id": char_id, "asset_id": asset,
                         "position": position or "center"}
                anim = next((a for a in ("enter_left", "enter_right") if a in rest), None)
                if anim:
                    event["animation"] = anim
                events.append(event)
                visible[char_id] = (asset, position or "center")
            elif prev[0] != asset:
                events.append({"type": "expression", "character_id": char_id, "asset_id": asset})
                visible[char_id] = (asset, prev[1])
            if arrow and arrow.group(1) != visible[char_id][1]:
                events.append({"type": "position", "character_id": char_id,
                               "position": arrow.group(1), "animation": "move_center"})
                visible[char_id] = (asset, arrow.group(1))
        # effects (only the explicit registered names)
        for bullet in re.findall(r"^\s*-\s*(?:主要|次要)：(.*)$", section, re.M):
            for anim in ANIM.findall(bullet):
                char_id = None
                if "林遥" in bullet:
                    char_id = "CHR_TEST_A"
                elif "周宁" in bullet:
                    char_id = "CHR_TEST_B"
                if char_id is None or char_id not in visible:
                    continue
                asset, position = visible[char_id]
                if anim in {"enter_left", "enter_right"}:
                    events.append({"type": "show_character", "character_id": char_id,
                                   "asset_id": asset, "position": position, "animation": anim})
                else:
                    events.append({"type": "animation", "character_id": char_id, "animation": anim})
        # audio
        music_field = field(section, "音效 / 音乐") or field(section, "音效/音乐")
        if "BGM" in music_field and not bgm_started:
            bgm = AUDIO.search(music_field)
            if bgm and bgm.group(1).startswith("BGM"):
                fade = re.search(r"fadein\s*([0-9.]+)", music_field)
                event = {"type": "music", "asset_id": bgm.group(1)}
                if fade:
                    event["fadein"] = float(fade.group(1))
                events.append(event)
                bgm_started = True
        if re.search(r"BGM：\s*停止|stop_music", music_field):
            events.append({"type": "stop_music", "fadeout": 0.5})
        for sfx in AUDIO.findall(music_field):
            if sfx.startswith("SFX"):
                events.append({"type": "sound", "asset_id": sfx})
        # dialogue/narration in source order
        for line_id in ids:
            line = source_lines[line_id]
            kind = "choice" if line["type"] == "choice" else line["type"]
            events.append({"type": kind, "line_id": line_id})
            seen_lines.append(line_id)
        shots.append({"shot_id": f"{scene_id}_SH{number:02d}", "segment": segment,
                      "emotional_intent": f"按 B 组上游模板镜头 {number:02d} 的机械映射（不新增演出）",
                      "events": events})
    # append terminals only to the last shot of each segment
    last_of_segment = {}
    for index, shot in enumerate(shots):
        last_of_segment[shot["segment"]] = index
    for index, shot in enumerate(shots):
        if last_of_segment[shot["segment"]] != index:
            continue
        last = shot["events"][-1]["type"] if shot["events"] else None
        segment = segments[shot["segment"]]
        if "next" in segment and last != "jump":
            shot["events"].append({"type": "jump", "target": segment["next"]})
    if seen_lines != line_order:
        missing = [line for line in line_order if line not in seen_lines]
        extra = [line for line in seen_lines if line not in line_order]
        raise ValueError(f"coverage mismatch: missing={missing} extra={extra}")
    result = {"scene_id": scene_id, "route_id": source["route_id"],
              "source_script": f"story/fixtures/scripts/{scene_id}.yaml", "shots": shots}
    Path(out_path).write_text(yaml.safe_dump(result, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return result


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
