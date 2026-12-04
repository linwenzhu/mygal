"""Mechanical conversion for M20 C-group native designs (Markdown + YAML).

C-group native output already contains project execution YAML. The neutral
conversion stage only extracts it, normalizes the event encoding (the native
format used one-key event mappings) and rewrites the source_script path to the
frozen project-relative path. No staging decisions are added or changed.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml


def extract_yaml(text):
    blocks = re.findall(r"```yaml\n(.*?)```", text, re.S)
    if len(blocks) != 1:
        raise ValueError(f"expected exactly one yaml block, found {len(blocks)}")
    return blocks[0]


def normalize_event(event):
    if not isinstance(event, dict):
        raise ValueError(f"event must be a mapping: {event!r}")
    if "type" in event:
        return dict(event)
    if len(event) != 1:
        raise ValueError(f"event needs exactly one type key: {event!r}")
    (kind, payload), = event.items()
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        raise ValueError(f"event payload must be a mapping: {event!r}")
    return {"type": kind, **payload}


def convert(native_path, out_path):
    text = Path(native_path).read_text(encoding="utf-8")
    data = yaml.safe_load(extract_yaml(text))
    if not isinstance(data, dict) or "shots" not in data:
        raise ValueError("native yaml does not look like a project scene")
    scene_id = data["scene_id"]
    for shot in data["shots"]:
        shot["events"] = [normalize_event(event) for event in shot["events"]]
    data["source_script"] = f"story/fixtures/scripts/{scene_id}.yaml"
    Path(out_path).write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    data = convert(args.native, args.out)
    print(f"converted {len(data['shots'])} shots")


if __name__ == "__main__":
    main()
