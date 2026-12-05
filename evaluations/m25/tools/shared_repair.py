"""Move the one known M24-style safe shared-stage boundary without re-authoring YAML."""
from copy import deepcopy
from difflib import unified_diff
import re

import yaml

from compiler import Compiler
from freeze import require, put, digest, json_bytes
from m24 import inspect_yaml

JOIN = "branch state leaks into a shared interaction; explicitly reconcile it"
PATTERN = ["background", "expression", "expression", "position", "position", "stop_music", "narration"]
ACTORS = {"CHR_TEST_A", "CHR_TEST_B"}


def mechanical_prefix(board):
    shots = [shot for shot in board["shots"] if shot["segment"] == "sc001_end"]
    require(shots, "missing shared ending")
    shot = shots[0]
    events = shot["events"][:7]
    require([event["type"] for event in events] == PATTERN, "shared prefix does not match the supported repair")
    background, *resets, stop, narration = events
    require(background.keys() == {"type", "asset_id", "transition"}
            and background["transition"] == "dissolve", "expected a single dissolve on the leading background")
    anchor = narration["line_id"]
    for pair in (resets[:2], resets[2:]):
        require({event["character_id"] for event in pair} == ACTORS, "each actor needs its own explicit reset")
        for event in pair:
            key = "asset_id" if event["type"] == "expression" else "position"
            require(event.keys() == {"type", "character_id", key, "anchor_line_id", "reason"}
                    and event["anchor_line_id"] == anchor,
                    "reset must be static and explicitly anchored to the first shared narration")
    require(stop.keys() in ({"type"}, {"type", "fadeout"}) and stop.get("fadeout", 0) in (0, 1.0),
            "another audio behavior would require intent review")
    return shot


def reorder(raw, diagnostic):
    board = inspect_yaml(raw)
    require(JOIN in diagnostic, "original draft must fail the shared-state check")
    shot = mechanical_prefix(board)
    where = f"sc001_end/{shot['shot_id']}/event 1: {JOIN}"
    require(diagnostic.endswith(where), "diagnostic is at another interaction")

    node = yaml.compose(raw.decode())
    nodes = dict((key.value, value) for key, value in node.value)["shots"].value
    index = board["shots"].index(shot)
    events_node = dict((key.value, value) for key, value in nodes[index].value)["events"]
    starts = [child.start_mark.line for child in events_node.value[:7]]
    text_lines = raw.decode().splitlines(keepends=True)
    bullets = [re.match(r"^( +)-[ \t]", text_lines[i]) for i in starts]
    require(all(bullets) and len({m[1] for m in bullets}) == 1 and starts == sorted(set(starts)),
            "requires a block event list with unambiguous byte boundaries")
    first, second, boundary = starts[0], starts[1], starts[6]
    swapped = "".join(text_lines[:first] + text_lines[second:boundary] +
                      text_lines[first:second] + text_lines[boundary:]).encode()
    expected = deepcopy(board)
    events = expected["shots"][index]["events"]
    events.insert(5, events.pop(0))
    require(inspect_yaml(swapped) == expected, "repair altered independent content")
    return swapped, shot["shot_id"]


def repair_once(runtime, source, original, out):
    raw = original.read_bytes()
    def compile_draft(path):
        comp = Compiler(runtime, path, source)
        comp.render()
        require(comp.routes == 2, "both routes must compile")
        return comp

    try:
        compile_draft(original)
    except ValueError as error:
        diagnostic = str(error)
    else:
        raise ValueError("original already passes; no repair permitted")
    swapped, shot = reorder(raw, diagnostic)
    candidate = out / ".repair-check.yaml"
    put(candidate, swapped)
    try:
        compiled = compile_draft(candidate)
    finally:
        candidate.unlink()
    require(not compiled.diagnostics, "repair needs a deterministic, diagnostic-free output")
    transitions = [row for row in compiled.trace if row["shot_id"] == shot
                   and row["event"]["type"] == "background" and row["event"].get("transition") == "dissolve"]
    require(len(transitions) == 2 and len({tuple(row["route"]) for row in transitions}) == 2,
            "must prove the moved boundary on both routes")
    snapshots = [{k: v for k, v in row["stage"].items() if k != "sfx_channels"} for row in transitions]
    require(snapshots[0] == snapshots[1], "shared stage has not reconciled")
    require(snapshots[0]["background"] == transitions[0]["event"]["asset_id"]
            and snapshots[0]["music"] is None, "shared background and music do not match the planned reset")
    require(set(snapshots[0]["characters"]) == ACTORS and
            all(actor["visible"] for actor in snapshots[0]["characters"].values()),
            "known repair requires both actors present")
    dst = out / "repaired.yaml"
    put(dst, swapped)
    diff = unified_diff(raw.decode().splitlines(keepends=True), swapped.decode().splitlines(keepends=True),
                        fromfile="original.yaml", tofile="repaired.yaml")
    put(out / "repair.diff", "".join(diff).encode())
    report = {"operation_count": 1, "operation": "move_first_shared_dissolve_after_static_resets",
              "shot": shot, "diagnostic_before": diagnostic, "original_sha256": digest(raw),
              "repaired_sha256": digest(swapped), "routes_reconciled": len(transitions),
              "source_sha256": digest(source.read_bytes()), "diagnostics_after": compiled.diagnostics}
    put(out / "repair.json", json_bytes(report))
    return dst
