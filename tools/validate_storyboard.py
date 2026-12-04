"""Validate storyboard schema, asset references and exact source coverage."""

from collections import defaultdict
from math import isfinite

from .project_data import cli, demand, index, project_path, read_registry, read_yaml
from .validate_assets import validate_assets
from .validate_story import load_stories


def validate_event(event, where, capabilities, assets, characters):
    demand(isinstance(event, dict), f"{where}: event must be a mapping")
    kind = event.get("type")
    rules = capabilities["events"]
    demand(isinstance(kind, str) and kind in rules, f"{where}: unsupported capability {kind!r}")
    rule = rules[kind]
    demand(set(rule["required"]) <= set(event) <= set(rule["fields"]) | {"type"},
           f"{where}: invalid fields for {kind}")
    for field in ("line_id", "target", "character_id", "asset_id"):
        if field in event:
            demand(isinstance(event[field], str) and bool(event[field]), f"{where}: invalid {field}")
    character = event.get("character_id")
    if character is not None:
        demand(character in characters, f"{where}: unknown character {character}")
    if "asset_type" in rule:
        asset_id = event["asset_id"]
        demand(asset_id in assets, f"{where}: unknown asset {asset_id}")
        asset = assets[asset_id]
        demand(asset["type"] == rule["asset_type"], f"{where}: wrong asset type for {asset_id}")
        if asset["type"] == "sprite":
            demand(asset.get("character_id") == character, f"{where}: sprite owned by another character")
    for field, options in (("position", "positions"), ("transition", "transitions"), ("animation", "animations")):
        if field in event:
            demand(event[field] in capabilities[options], f"{where}: disabled effect {event[field]!r}")
    for field in ("seconds", "fadein", "fadeout"):
        if field in event:
            value = event[field]
            demand(type(value) in (float, int) and isfinite(value) and 0 <= value <= 10,
                   f"{where}: invalid duration {value!r}")
    return kind


def validate_storyboards(root):
    characters = read_registry(root)
    assets, _ = validate_assets(root / "assets", characters=characters)
    scenes = load_stories(root)
    capabilities = read_yaml(root / "storyboard/schema/capabilities.yaml")
    seen = set()
    for path in sorted((root / "storyboard/scenes").glob("*.yaml")):
        board = read_yaml(path)
        scene_id = board.get("scene_id")
        demand(isinstance(scene_id, str) and scene_id == path.stem and scene_id in scenes
               and scene_id not in seen, f"{path}: invalid, unknown or duplicate scene ID")
        seen.add(scene_id)
        source, story = scenes[scene_id]
        demand(project_path(root, board.get("source_script")) == source
               and board.get("route_id") == story["route_id"], f"{scene_id}: source or route mismatch")
        segments = {item["label"]: item for item in story["segments"]}
        shots = index(board.get("shots"), "shot_id", scene_id)
        lines = defaultdict(list)
        jumps = defaultdict(list)
        order = []
        finished = set()
        for shot_id, shot in shots.items():
            label = shot.get("segment")
            demand(isinstance(label, str) and label in segments and isinstance(shot.get("emotional_intent"), str)
                   and shot["emotional_intent"].strip() and shot_id.startswith(scene_id + "_"),
                   f"{shot_id}: invalid shot metadata")
            if not order or label != order[-1]:
                order.append(label)
            events = shot.get("events")
            demand(isinstance(events, list) and bool(events), f"{shot_id}: missing events")
            for event in events:
                demand(label not in finished, f"{shot_id}: event after terminal choice or jump")
                kind = validate_event(event, shot_id, capabilities, assets, characters)
                if kind in {"dialogue", "narration", "choice"}:
                    lines[label].append((kind, event["line_id"]))
                if kind in {"choice", "jump"}:
                    finished.add(label)
                if kind == "jump":
                    jumps[label].append(event["target"])
        demand(order == list(segments), f"{scene_id}: incomplete, repeated or unordered segments")
        for label, segment in segments.items():
            expected = [(line["type"], line["line_id"]) for line in segment["lines"]]
            demand(lines[label] == expected, f"{label}: storyboard omitted, reordered or invented lines")
            target = [segment["next"]] if "next" in segment else []
            demand(jumps[label] == target, f"{label}: invalid storyboard jump")
    demand(bool(seen), "no storyboard files found")
    return len(seen)


if __name__ == "__main__":
    cli(validate_storyboards, "Storyboard scenes")
