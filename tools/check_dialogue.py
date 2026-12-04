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
JUMP = re.compile(r"(?P<indent> +)jump (?P<target>[a-zA-Z][a-zA-Z_0-9]*)")
RETURN = re.compile(r"(?P<indent> +)return")


def indent(row):
    return len(row) - len(row.lstrip())


def body_indent(rows):
    for row in rows:
        if row.strip():
            return indent(row)
    return None


def statements(rows):
    return [row for row in rows if row.strip() and not row.strip().startswith("#")]


def parse_scene(path):
    parsed = {}
    bodies = {}
    active_label = None
    rows = path.read_text(encoding="utf-8").splitlines()
    for offset, row in enumerate(rows):
        if match := LABEL.fullmatch(row):
            active_label = match[1]
            demand(active_label not in parsed, f"{path}:{offset+1}: duplicate scene label")
            parsed[active_label] = []
            bodies[active_label] = []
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
                jump = JUMP.fullmatch(following[0]) if following else None
                demand(jump, f"{path}:{offset+1}: option has no explicit first-statement jump")
                target = jump["target"]
            parsed[active_label].append((match["id"], match["speaker"], text, target))
            bodies[active_label].append(row)
        elif active_label is not None:
            bodies[active_label].append(row)
    return parsed, bodies


def check_flow(path, story, parsed, bodies, script_labels):
    """Check the limited S0 label syntax, not a general Ren'Py control-flow parser.

    S0 scenes are generated with one statement per line, four-space label bodies
    and option jumps nested inside a ``menu`` block. Within that grammar we can
    reject a terminal choice/jump in the middle of a segment body; arbitrary
    conditional control flow is out of scope.
    """
    for segment in story["segments"]:
        label = segment["label"]
        rows = statements(bodies[label])
        base = body_indent(bodies[label])
        has_choice = any(line["type"] == "choice" for line in segment["lines"])
        base_rows = [row for row in rows if indent(row) == base]
        for earlier in base_rows[:-1]:
            demand(not JUMP.fullmatch(earlier) and not RETURN.fullmatch(earlier),
                   f"{label}: early jump or return inside segment")
        terminal = rows[-1] if rows else None
        direct = terminal is not None and indent(terminal) == base
        if "next" in segment:
            match = JUMP.fullmatch(terminal) if terminal else None
            demand(match and match["target"] == segment["next"] and direct,
                   f"{label}: segment must end with a direct jump {segment['next']}")
        elif not has_choice:
            demand(terminal and RETURN.fullmatch(terminal) and direct,
                   f"{label}: segment without next or choice must end with return")
    known = set(parsed) | script_labels
    for rows in bodies.values():
        for row in rows:
            if match := JUMP.fullmatch(row):
                demand(match["target"] in known, f"{path}: jump to undefined label {match['target']!r}")


def check_dialogue(root, *, strict=False):
    registry = read_registry(root)
    stories = load_stories(root)
    script_labels = set()
    if strict and (root / "game/script.rpy").is_file():
        script_labels = {
            match[1] for row in (root / "game/script.rpy").read_text(encoding="utf-8").splitlines()
            if (match := LABEL.fullmatch(row))
        }
    total = 0
    for scene_id, (_, story) in stories.items():
        path = root / "game/generated" / f"{scene_id}.rpy"
        if not path.exists():
            demand(not strict, f"{scene_id}: missing Ren'Py script")
            continue  # Reviewed scripts can precede integration.
        parsed, bodies = parse_scene(path)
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
            total += len(payload)
        if strict:
            extra = sorted(set(parsed) - set(expected))
            demand(not extra, f"{scene_id}: orphan Ren'Py labels without source: {extra}")
            missing = sorted(set(expected) - set(parsed))
            demand(not missing, f"{scene_id}: source labels missing from Ren'Py: {missing}")
        for label, payload in expected.items():
            demand(parsed.get(label) == payload, f"{label}: game text, ID, speaker or option target drift")
        demand(parsed.keys() == expected.keys(), f"{scene_id}: extra or missing game labels")
        if strict:
            check_flow(path, story, parsed, bodies, script_labels)
    if strict:
        for path in sorted((root / "game/generated").glob("*.rpy")):
            labels = [match[1] for row in path.read_text(encoding="utf-8").splitlines()
                      if (match := LABEL.fullmatch(row))]
            if labels:
                demand(path.stem in stories, f"{path}: orphan Ren'Py scene script without a source story")
    demand(total > 0, "no playable scene dialogue found")
    return total


if __name__ == "__main__":
    cli(check_dialogue, "Ren'Py dialogue and options",
        add_arguments=lambda parser: parser.add_argument("--strict", action="store_true"))
