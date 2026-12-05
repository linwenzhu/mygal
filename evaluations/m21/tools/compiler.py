"""Validate scene.yaml, simulate every frozen route and emit deterministic Ren'Py."""

from collections import defaultdict
from dataclasses import replace
import importlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

from staging import Actor, ENTRANCES, MOTIONS, SLOTS, Sprite, Stage, StageError, require, verify

INTERACTIONS = {"dialogue", "narration", "choice"}
TERMINALS = {"choice", "jump"}
DEDUP = {"animation", "expression", "position", "show_character"}
AUTHOR_METADATA = {"reason", "anchor_line_id", "offstage"}
DIRECTED = {"expression", "animation", "position"}
BAR = "# M21 deterministic stage"
BINDINGS = re.compile(r"[a-zA-Z][a-zA-Z0-9_]*\Z")


def core_modules(root):
    """Load the existing validators from the fixed runtime project."""
    require((root / "tools/validate_storyboard.py").is_file(), "runtime project tools missing")
    sys.path.insert(0, str(root))
    return tuple(importlib.import_module("tools." + name) for name in (
        "project_data", "validate_story", "validate_storyboard", "validate_assets", "check_dialogue"
    ))


def image_name(asset):
    return "m21_" + asset.lower()


def tag(cid):
    return "m21_actor_" + cid.lower()


def channel(asset):
    return "m21_fx_" + asset.lower()


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def text_token(text):
    require(not any(token in text for token in ("[", "{", "\r", "\\")),
            "frozen text uses Ren’Py markup or interpolation outside the M21 literal profile")
    return quote(text)


def source_data(root, data, story, board, external):
    path = data.project_path(root, board.get("source_script"), must_exist=False)
    if path.is_file():
        require(external is None or external.read_bytes() == path.read_bytes(),
                "explicit source differs from the registered frozen draft")
        source_path, source = story.load_stories(root)[board["scene_id"]]
        require(path == source_path, "storyboard source path does not match registered scene")
        return source
    require(external is not None and path.parent == root / "story/fixtures/scripts"
            and path.name == f'{board["scene_id"]}.yaml', "source_script must name a registered fixture")
    # Reuse the canonical standalone graph and story checks for frozen SC002/003
    # without modifying the runtime checkout or loading any evaluation drafts.
    with tempfile.TemporaryDirectory() as work:
        project = Path(work)
        directory = project / "story/fixtures/scripts"
        directory.mkdir(parents=True)
        shutil.copyfile(root / "story/characters.yaml", project / "story/characters.yaml")
        shutil.copyfile(external, directory / path.name)
        return story.load_stories(project)[board["scene_id"]][1]


class Compiler:
    def __init__(self, root, board_path, source_path=None, *, legacy_safe=False):
        self.root = root.resolve()
        self.data, story, self.schema, asset_checks, self.dialogue = core_modules(self.root)
        self.board = self.data.read_yaml(board_path)
        self.version = self.board.get("schema_version", 1)
        require(type(self.version) is int and self.version in (1, 2), "unsupported schema_version")
        fields = {"scene_id", "schema_version", "route_id", "source_script", "shots"}
        if self.version == 1:
            fields.add("r1_repair")
        require(set(self.board) <= fields, "unknown board fields")
        scene_id = self.board.get("scene_id")
        require(isinstance(scene_id, str) and BINDINGS.fullmatch(scene_id), "invalid scene_id")
        self.source = source_data(self.root, self.data, story, self.board, source_path)
        require(self.board.get("route_id") == self.source["route_id"], "route_id differs from frozen source")
        require(self.source.get("use") == "internal_test", "M21 builds internal test fixtures only")
        self.cast = self.data.read_registry(self.root)
        require(len({cid.lower() for cid in self.cast}) == len(self.cast), "case-colliding character ids")
        self.assets, _ = asset_checks.validate_assets(self.root / "assets", characters=self.cast)
        require(len({asset.lower() for asset in self.assets}) == len(self.assets), "case-colliding asset ids")
        self.sprites = {asset: Sprite.read(self.root / entry["relative_path"])
                        for asset, entry in self.assets.items() if entry["type"] == "sprite"}
        self.capabilities = self.data.read_yaml(self.root / "storyboard/schema/capabilities.yaml")
        self.legacy_safe = legacy_safe and self.version == 1
        self.segments = {s["label"]: s for s in self.source["segments"]}
        self.lines = {line["line_id"]: line for segment in self.segments.values() for line in segment["lines"]}
        self.events = self.structure()
        self.trace = []
        self.diagnostics = []
        self.rendered = {}
        self.joins = {}
        self.routes = 0

    def structure(self):
        shots = self.data.index(self.board.get("shots"), "shot_id", self.source["scene_id"])
        by_segment = defaultdict(list)
        order = []
        local_lines = defaultdict(list)
        finished = set()
        for shot_id, shot in shots.items():
            label = shot.get("segment")
            require(set(shot) == {"shot_id", "segment", "emotional_intent", "events"}
                    and isinstance(label, str) and label in self.segments and shot_id.startswith(self.source["scene_id"] + "_")
                    and isinstance(shot["emotional_intent"], str) and shot["emotional_intent"].strip(),
                    f"{shot_id}: invalid shot metadata")
            if not order or order[-1] != label:
                order.append(label)
            require(isinstance(shot["events"], list) and shot["events"], f"{shot_id}: empty events")
            source_ids = {line["line_id"] for line in self.segments[label]["lines"]}
            for i, event in enumerate(shot["events"], 1):
                where = f"{label}/{shot_id}/event {i}"
                require(isinstance(event, dict) and label not in finished, f"{where}: event after terminal or invalid")
                meta = {"reason", "anchor_line_id", "offstage"} if self.version == 2 else set()
                kind = self.schema.validate_event({k: v for k, v in event.items() if k not in meta},
                                                  where, self.capabilities, self.assets, self.cast)
                if "offstage" in event:
                    require(kind == "dialogue" and type(event["offstage"]) is bool, f"{where}: bad offstage flag")
                if self.version == 2:
                    self.require_reason(where, event, source_ids,
                                        required=kind in DIRECTED or "animation" in event)
                if kind in INTERACTIONS:
                    local_lines[label].append((kind, event["line_id"]))
                if kind in TERMINALS:
                    finished.add(label)
                if kind == "jump":
                    require(event["target"] == self.segments[label].get("next"), f"{where}: wrong jump target")
                by_segment[label].append((where, shot_id, event))
        require(order == list(self.segments), "missing, repeated or reordered storyboard segments")
        for label, segment in self.segments.items():
            expected = [(line["type"], line["line_id"]) for line in segment["lines"]]
            require(local_lines[label] == expected, f"{label}: omitted, reordered or invented dialogue/choice")
            # Legacy boards may omit a mechanically derived non-menu jump.
            if self.version == 2 and "next" in segment:
                require(by_segment[label][-1][2]["type"] == "jump", f"{label}: missing explicit jump")
        return by_segment

    @staticmethod
    def require_reason(where, event, source_ids, *, required):
        if required or any(key in event for key in ("reason", "anchor_line_id")):
            require(isinstance(event.get("reason"), str) and event["reason"].strip()
                    and isinstance(event.get("anchor_line_id"), str) and event["anchor_line_id"] in source_ids,
                    f"{where}: provide a reason and a frozen anchor_line_id in this segment")

    def check_join(self, key, snapshot):
        stable = {k: v for k, v in snapshot.items() if k != "sfx_channels"}
        prior = self.joins.setdefault(key, stable)
        require(prior == stable, "branch state leaks into a shared interaction; explicitly reconcile it")

    def visible(self, state, cid):
        require(cid in state.actors, f"{cid}: hidden character requires explicit show")
        return state.actors[cid]

    def show(self, cid, actor, at):
        return f"show {image_name(actor.asset)} as {tag(cid)} at {at} zorder {actor.z}"

    def idle(self, cid, actor):
        return self.show(cid, actor, f"m21_idle({SLOTS[actor.slot]})")

    def animate(self, state, cid, name, where, path):
        actor = self.visible(state, cid)
        require(name in MOTIONS and (name not in ENTRANCES or self.legacy_safe),
                f"unsupported standalone effect {name!r}")
        try:
            verify(state, self.sprites, cid, MOTIONS[name])
        except StageError as exc:
            if not self.legacy_safe:
                raise
            self.diagnostics.append({"where": where, "route": path, "effect": name, "fallback": str(exc)})
            return []
        result = [self.show(cid, actor, f"m21_{name}({SLOTS[actor.slot]})"),
                  f"pause {MOTIONS[name][-1][0]}"]
        if name == "fade_out":
            del state.actors[cid]
            return [*result, f"hide {tag(cid)}"]
        return [*result, self.idle(cid, actor)]

    def expression_for(self, asset):
        record = self.assets[asset]
        if isinstance(record.get("expression"), str):
            return record["expression"]
        suffix = asset.rsplit("_", 1)[-1].lower()
        return suffix if suffix in {"neutral", "smile", "uneasy"} else None

    def character_event(self, state, kind, event, where, path):
        cid = event.get("character_id")
        require(cid in self.cast, "effect requires registered character_id")
        old = state.actors.get(cid)
        effect = event.get("animation")
        if kind == "show_character":
            asset = event["asset_id"]
            actor = Actor(asset, event["position"], list(self.cast).index(cid) + 1, self.expression_for(asset))
            if old is not None:
                require(old.asset == actor.asset or self.version == 1,
                        f"{cid}: use expression to replace a visible actor's sprite")
                if old.slot != actor.slot:
                    require(self.legacy_safe, f"{cid}: use position to move a visible actor")
                    self.diagnostics.append({"where": where, "route": path, "effect": kind,
                                             "fallback": f"explicit legacy segment placement: {old.slot} to {actor.slot}"})
                require(effect is None or self.legacy_safe, f"{cid}: enter already visible")
                if effect:
                    self.diagnostics.append({"where": where, "route": path, "effect": effect,
                                             "fallback": "already visible; apply authored sprite with no re-entry"})
                state.actors[cid] = actor
                return [self.idle(cid, actor)]
            state.actors[cid] = actor
            if not effect:
                return [self.idle(cid, actor)]
            require(effect in ENTRANCES, "show animation must be an entrance")
            require(effect == "fade_in" or effect.removeprefix("enter_") == actor.slot,
                    "entrance direction disagrees with position")
            try:
                verify(state, self.sprites, cid, MOTIONS[effect])
            except StageError as exc:
                if not self.legacy_safe:
                    raise
                self.diagnostics.append({"where": where, "route": path, "effect": effect, "fallback": str(exc)})
                return [self.idle(cid, actor)]
            return [self.show(cid, actor, f"m21_{effect}({SLOTS[actor.slot]})"),
                    f"pause {MOTIONS[effect][-1][0]}", self.idle(cid, actor)]
        old = self.visible(state, cid)
        if kind == "expression":
            asset = event["asset_id"]
            state.actors[cid] = replace(old, asset=asset, expression=self.expression_for(asset))
            # No transform clause. This replaces only the image with the same
            # tag, preserving the committed geometry and z-order.
            return [f"show {image_name(event['asset_id'])} as {tag(cid)} zorder {old.z}"]
        if kind == "hide_character":
            del state.actors[cid]
            return [f"hide {tag(cid)}"]
        if kind == "animation" and effect != "move_center":
            return self.animate(state, cid, effect, where, path)
        target = event.get("position", "center")
        require(effect in (None, "move_center") and (effect != "move_center" or target == "center"),
                "use a position event, with move_center only for a center path")
        if old.slot == target:
            return []
        actor = replace(old, slot=target)
        state.actors[cid] = actor
        try:
            verify(state, self.sprites, cid, origin_slot=old.slot if effect else None)
        except StageError as exc:
            if not self.legacy_safe:
                raise
            state.actors[cid] = old
            self.diagnostics.append({"where": where, "route": path, "effect": effect or "position",
                                     "fallback": f"retained {old.slot}: {exc}"})
            return []
        if not effect:
            return [self.idle(cid, actor)]
        return [self.show(cid, actor, f"m21_slide({SLOTS[old.slot]}, {SLOTS[target]})"),
                "pause 0.5", self.idle(cid, actor)]

    def event(self, state, event, where, path, prefix, sounds):
        kind = event["type"]
        out = []
        if kind in {"show_character", "hide_character", "expression", "position", "animation"}:
            out = self.character_event(state, kind, event, where, path)
        elif kind in {"background", "show_cg"}:
            state.background = event["asset_id"]
            # Same background tag, independent from cast on master.
            out = [f"show {image_name(state.background)} as m21_background onlayer m21_back"]
        elif kind == "music":
            state.music = event["asset_id"]
            fades = "".join(f" {key} {event[key]}" for key in ("fadeout", "fadein") if key in event)
            out = [f"play music {quote(self.game_path(state.music))}{fades}"]
        elif kind == "stop_music":
            state.music = None
            out = ["stop music" + (f" fadeout {event['fadeout']}" if "fadeout" in event else "")]
        elif kind == "sound":
            asset = event["asset_id"]
            sounds.add(asset)
            state.sounds = state.sounds | {asset}
            out = [f"play {channel(asset)} {quote(self.game_path(asset))}"]
        elif kind == "pause":
            out = [f"pause {event['seconds']}"]
        elif kind == "jump":
            out = [f"jump {prefix}{event['target']}"]
        elif kind in INTERACTIONS:
            line = self.lines[event["line_id"]]
            require(state.background is not None, "first interaction requires background")
            if kind == "choice":
                out = ["menu:"]
                for option in line["options"]:
                    out.extend([f"    {text_token(option['text'])}:  # {option['option_id']}",
                                f"        jump {prefix}{option['target']}"])
            else:
                speaker = ""
                if kind == "dialogue":
                    cid = line["character_id"]
                    if self.version == 2:
                        require((cid not in state.actors) == event.get("offstage", False),
                                f"{cid}: speaker visibility disagrees with offstage flag")
                    name = self.cast[cid].get("game_name", "")
                    require(BINDINGS.fullmatch(name), f"{cid}: invalid game_name")
                    speaker = name + " "
                out = [f"{speaker}{text_token(line['text'])}  # {line['line_id']}"]
        verify(state, self.sprites)
        if "transition" in event:
            out.append(f"with {event['transition']}")
        return out

    def simulate(self, label, initial, path, prefix):
        state = initial.copy()
        code = []
        last_mechanical = None
        sounds = set()
        for where, shot_id, event in self.events[label]:
            kind = event["type"]
            # Deduplicate identical adjacent visual requests and same-asset SFX
            # in one non-interactive beat. Other events may have side effects.
            mechanical = {key: value for key, value in event.items() if key not in AUTHOR_METADATA}
            repeated = (kind in DEDUP and last_mechanical == mechanical) or (
                kind == "sound" and event["asset_id"] in sounds
            )
            motion = None
            try:
                if not repeated:
                    operations = self.event(state, event, where, path, prefix, sounds)
                    code.extend(operations)
                    if any(" at m21_" in command and "m21_idle" not in command for command in operations):
                        motion = event.get("animation")
                    if any(command.startswith(("pause ", "with ")) for command in operations):
                        sounds.clear()
                else:
                    self.diagnostics.append({"where": where, "route": path, "dedup": kind})
                snapshot = state.trace(self.sprites, self.cast)
                if kind in INTERACTIONS:
                    self.check_join(event["line_id"], snapshot)
                    sounds.clear()
                elif self.version == 2 and not repeated and any(
                        command.startswith(("pause ", "with ")) for command in operations):
                    self.check_join(where, snapshot)
                self.trace.append({"route": path, "shot_id": shot_id, "event": event,
                                   "line_id": event.get("line_id", event.get("anchor_line_id")),
                                   "animation": motion, "deduplicated": repeated,
                                   "stage": snapshot})
            except StageError as exc:
                raise StageError(f"{'/'.join(path)} {where}: {exc}") from exc
            last_mechanical = mechanical
        tail = self.events[label][-1][2]
        if tail["type"] == "choice":
            edges = [(f"{option['option_id']}:{option['target']}", option["target"])
                     for option in self.lines[tail["line_id"]]["options"]]
        elif "next" in self.segments[label]:
            target = self.segments[label]["next"]
            edges = [(None, target)]
            if tail["type"] != "jump":
                code.append(f"jump {prefix}{target}")
        else:
            code.append("return")
            edges = []
        previous = self.rendered.setdefault(label, code)
        require(previous == code, f"{label}: route-dependent mechanical instructions in shared segment")
        if not edges:
            self.routes += 1
        for choice, target in edges:
            require(self.routes < 256, "route expansion exceeds 256 complete paths")
            self.simulate(target, state, [*path, choice] if choice else path, prefix)

    def game_path(self, asset):
        relative = self.assets[asset]["relative_path"]
        require(relative.startswith("game/"), f"{asset}: must be installed under game/")
        return relative.removeprefix("game/")

    def render(self, *, prefix=""):
        self.trace.clear()
        self.diagnostics.clear()
        self.rendered.clear()
        self.joins.clear()
        self.routes = 0
        self.simulate(self.source["start"], Stage({}), ["entry"], prefix)
        rows = [BAR, ""]
        for label, code in self.rendered.items():
            rows.append(f"label {prefix}{label}:")
            rows.extend(f"    {line}" for line in code)
            rows.append("")
        return "\n".join(rows)

    def resources(self):
        lines = [BAR, "init python:", '    renpy.add_layer("m21_back", below="master")']
        for asset, item in self.assets.items():
            if item["type"] == "sfx":
                lines.append(f'    renpy.music.register_channel("{channel(asset)}", mixer="sfx")')
        lines.append("")
        for asset, item in self.assets.items():
            if item["type"] in {"sprite", "background", "cg"}:
                lines.append(f"image {image_name(asset)} = {quote(self.game_path(asset))}")
        for name, frames in {"idle": ((0., 0, 0, 1., 1.),), **MOTIONS}.items():
            lines.extend(["", f"transform m21_{name}(x):", "    xalign x", "    yalign 1.0"])
            prev = 0.
            for t, dx, dy, scale, alpha in frames:
                properties = f"xoffset {dx} yoffset {dy} zoom {scale} alpha {alpha}"
                lines.append(f"    linear {round(t - prev, 4)} {properties}" if t else f"    {properties}")
                prev = t
        lines.extend(["", "transform m21_slide(origin, destination):", "    xalign origin",
                      "    yalign 1.0", "    xoffset 0 yoffset 0 zoom 1.0 alpha 1.0",
                      "    linear 0.5 xalign destination", ""])
        return "\n".join(lines)
