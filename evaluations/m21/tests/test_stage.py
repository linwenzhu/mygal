"""Deterministic compiler, native geometry assumptions, and negative fixtures."""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys

import pytest
import yaml

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "tools"))

from compiler import Compiler  # noqa: E402
from staging import Actor, IDLE, MOTIONS, Sprite, Stage, StageError, bounds, verify  # noqa: E402

RUNTIME = Path(os.environ.get("M21_RUNTIME", Path.cwd())).resolve()
SOURCE = HOME / "fixtures/STG001.yaml"
BOARD = HOME / "fixtures/scene.yaml"


def compile_board(path=BOARD, *, legacy=False):
    compiler = Compiler(RUNTIME, path, SOURCE, legacy_safe=legacy)
    return compiler, compiler.render()


def mutate(tmp_path, change):
    board = yaml.safe_load(BOARD.read_text())
    change(board["shots"])
    file = tmp_path / "scene.yaml"
    file.write_text(yaml.safe_dump(board, allow_unicode=True, sort_keys=False))
    return file


def test_compile_and_snapshot():
    compiler, first = compile_board()
    assert compiler.render() == first
    assert compiler.routes == 2
    assert first.count("label stg_end:") == 1
    assert 'show m21_spr_test_a_casual_smile as m21_actor_chr_test_a zorder 1' in first
    assert 'show m21_bg_test_room_night as m21_background onlayer m21_back' in first
    assert first.index("play m21_fx_sfx_test_tape") < first.index("play m21_fx_sfx_test_rain")
    interaction = {row["line_id"]: row for row in compiler.trace if row["event"]["type"] in {"dialogue", "narration"}}
    natural = interaction["STG001_L02"]["stage"]["characters"]["CHR_TEST_A"]
    smile = interaction["STG001_L03"]["stage"]["characters"]["CHR_TEST_A"]
    assert natural["asset_id"] != smile["asset_id"]
    assert (natural["expression"], smile["expression"]) == ("neutral", "smile")
    assert {k: v for k, v in natural.items() if k not in {"asset_id", "expression"}} == {
        k: v for k, v in smile.items() if k not in {"asset_id", "expression"}
    }
    assert interaction["STG001_L05"]["stage"]["characters"]["CHR_TEST_B"] == {"visible": False}
    assert interaction["STG001_L07"]["stage"]["characters"]["CHR_TEST_B"]["slot"] == "right"
    assert interaction["STG001_L07"]["stage"]["background"] == "BG_TEST_ROOM_NIGHT"
    assert compiler.resources() == Compiler(RUNTIME, BOARD, SOURCE).resources()
    assert json.dumps(compiler.trace) == json.dumps(compiler_snapshot())


def compiler_snapshot():
    compiler, _ = compile_board()
    return compiler.trace


def test_renpy_xalign_and_swept_collision():
    sprite = Sprite((500, 760), (0, 0, 500, 760))
    left = Actor("base", "left", 1)
    right = Actor("base", "right", 2)
    assert bounds(left, sprite) == (284, 320, 784, 1080)
    assert bounds(right, sprite) == (1136, 320, 1636, 1080)
    with pytest.raises(StageError, match="overlap"):
        verify(Stage({"a": left, "b": right}), {"base": sprite}, "b", origin_slot="center")


@pytest.mark.parametrize("name", ["close_up", "slow_zoom", "step_back", "shake", "bounce"])
def test_motion_returns_to_idle(name):
    assert MOTIONS[name][-1][1:] == IDLE
    assert MOTIONS[name][0][1:] == IDLE


def double_center(shots):
    for index in (1, 3):
        shots[0]["events"][index].update(position="center", animation="fade_in")


@pytest.mark.parametrize(("change", "error"), [
    (double_center, "two center actors"),
    (lambda shots: shots[0]["events"][5].update(asset_id="SPR_TEST_B_CASUAL_SMILE"), "another character"),
    (lambda shots: shots[0]["events"].pop(1), "hidden character|speaker visibility"),
    (lambda shots: shots[0]["events"].pop(0), "requires background"),
    (lambda shots: shots[1]["events"][-1].update(target="stg_right"), "wrong jump target"),
    (lambda shots: shots[0]["events"].pop(2), "omitted, reordered or invented"),
    (lambda shots: shots[0]["events"][5].pop("reason"), "provide a reason"),
    (lambda shots: shots[1]["events"][1].pop("offstage"), "speaker visibility"),
    (lambda shots: shots[1]["events"].pop(2), "branch state leaks"),
    (lambda shots: shots[0]["events"][6].update(animation="fly"), "disabled effect"),
    (lambda shots: shots[0]["events"][6].pop("character_id"), "registered character_id"),
])
def test_negative(tmp_path, change, error):
    with pytest.raises(ValueError, match=error):
        compile_board(mutate(tmp_path, change))


def test_hidden_expression_rejected(tmp_path):
    def modify(shots):
        events = shots[1]["events"]
        events.insert(1, {"type": "expression", "character_id": "CHR_TEST_B",
                          "asset_id": "SPR_TEST_B_CASUAL_SMILE", "anchor_line_id": "STG001_L05",
                          "reason": "试图让画外角色重显，应当被拒绝。"})
    with pytest.raises(StageError, match="hidden character"):
        compile_board(mutate(tmp_path, modify))


def test_duplicate_expression_is_recorded(tmp_path):
    def duplicate(shots):
        event = shots[0]["events"][5]
        shots[0]["events"].insert(5, deepcopy(event))
    compiler, text = compile_board(mutate(tmp_path, duplicate))
    assert text.count("show m21_spr_test_a_casual_smile as m21_actor_chr_test_a zorder 1") == 1
    assert [d["dedup"] for d in compiler.diagnostics] == ["expression"]


def test_visible_character_requires_expression_event(tmp_path):
    def modify(shots):
        event = shots[0]["events"][5]
        event.update(type="show_character", position="left")
    with pytest.raises(StageError, match="use expression"):
        compile_board(mutate(tmp_path, modify))


def test_v2_does_not_allow_legacy_fallback(tmp_path):
    with pytest.raises(StageError, match="two center"):
        compile_board(mutate(tmp_path, double_center), legacy=True)


def test_shared_transition_is_an_observable_join(tmp_path):
    def modify(shots):
        # Separate the paths' on-screen states, then reset both during the
        # common segment, after the visible background transition would run.
        branch = shots[1]["events"]
        branch.pop(2)
        common = shots[-1]["events"]
        common.insert(1, {"type": "show_character", "character_id": "CHR_TEST_B",
                          "asset_id": "SPR_TEST_B_CASUAL_NEUTRAL", "position": "right"})
    with pytest.raises(StageError, match="branch state leaks"):
        compile_board(mutate(tmp_path, modify))
