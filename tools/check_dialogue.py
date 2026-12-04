"""Compare the playable Ren'Py scene dialogue and option targets with source."""

import json
import re

from .project_data import cli, demand, read_registry
from .validate_story import load_stories

# MyGal's authored scene files use double-quoted, one-line Ren'Py statements.
LABEL = re.compile(r"^label ([a-zA-Z][a-zA-Z_0-9]*):$")
TEXT = re.compile(r'^ +(?:(?P<speaker>[a-zA-Z][a-zA-Z_0-9]*) )?'
                  r'(?P<text>"(?:[^"\\]|\\.)*")(?P<option>:)? +# (?P<id>[A-Z][A-Z_0-9]*)$')
TEXT_START = re.compile(r'^ +(?:[a-zA-Z][a-zA-Z_0-9]* )?"')


def check_dialogue(root):
    registry = read_registry(root)
    stories = load_stories(root)
    total = 0
    for scene_id, (_, story) in stories.items():
        path = root / "game/generated" / f"{scene_id}.rpy"
        if not path.exists():
            continue  # Reviewed scripts can precede integration.
        parsed = {}
        active_label = None
        rows = path.read_text(encoding="utf-8").splitlines()
        for offset, row in enumerate(rows):
            if match := LABEL.fullmatch(row):
                active_label = match[1]
                demand(active_label not in parsed, f"{path}:{offset+1}: duplicate scene label")
                parsed[active_label] = []
            elif TEXT_START.match(row):
                match = TEXT.fullmatch(row)
                demand(active_label and match, f"{path}:{offset+1}: untracked Ren'Py dialogue or option")
                try:
                    text = json.loads(match["text"])
                except json.JSONDecodeError:
                    demand(False, f"{path}:{offset+1}: invalid text escaping")
                target = None
                if match["option"]:
                    following = rows[offset + 1:offset + 2]
                    jump = re.fullmatch(r" +jump (\w+)", following[0]) if following else None
                    demand(jump, f"{path}:{offset+1}: option has no explicit first-statement jump")
                    target = jump[1]
                parsed[active_label].append((match["id"], match["speaker"], text, target))
        expected = {}
        for segment in story["segments"]:
            payload = []
            for line in segment["lines"]:
                if line["type"] == "choice":
                    payload.extend((opt["option_id"], None, opt["text"], opt["target"])
                                   for opt in line["options"])
                else:
                    speaker = registry[line["character_id"]]["game_name"] if "character_id" in line else None
                    payload.append((line["line_id"], speaker, line["text"], None))
            label = segment["label"]
            expected[label] = payload
            demand(parsed.get(label) == payload, f"{label}: game text, ID, speaker or option target drift")
            total += len(payload)
        demand(parsed.keys() == expected.keys(), f"{scene_id}: extra or missing game labels")
    demand(total > 0, "no playable scene dialogue found")
    return total


if __name__ == "__main__":
    cli(check_dialogue, "Ren'Py dialogue and options")
