"""Content Package v1: shared data-only trust boundary. Canonical in Generator."""
from collections import defaultdict
from dataclasses import dataclass
import hashlib
from io import BytesIO
import json
from math import isfinite
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import wave
import zipfile

from PIL import Image

HERE = Path(__file__).parent
LIMIT_FILE = 24 * 1024**2
LIMIT_TOTAL = 128 * 1024**2
LIMIT_FILES = 192
DATA = {"story.json", "storyboard.json", "characters.json", "assets.json", "licenses.json"}
KINDS = {"sprite": {".png"}, "background": {".png", ".webp"}, "cg": {".png", ".webp"},
         "bgm": {".wav", ".opus"}, "sfx": {".wav", ".opus"}}
INTERACTIONS = {"dialogue", "narration", "choice"}
DIRECTED = {"expression", "animation", "position"}
DEVICE = re.compile(r"(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)", re.I)


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def decode(data):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON key")
        return obj

    def invalid(value):
        raise ValueError("non-finite JSON value")

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def profile():
    return decode((HERE / "profile.json").read_bytes())


def pin_profiles():
    lock = decode((HERE / "lock.json").read_bytes())
    for name, sha in lock.items():
        require(digest((HERE / name).read_bytes()) == sha, f"protocol file differs: {name}")
    return {"id": profile()["profile_id"], "version": 1, "sha256": lock["profile.json"]}, lock["schema.json"]


def keys(value, required, optional=()):
    required = set(required.split())
    require(isinstance(value, dict) and required <= value.keys() <= required | set(optional), "unknown or missing fields")


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", value), "invalid stable ID")
    return value


def literal(value):
    require(isinstance(value, str) and 0 < len(value.strip()) <= 3000 and
            not any(c in value for c in "[{\\%") and all(c >= " " and c != "\x7f" for c in value),
            "invalid or executable/marked-up dialogue text")
    return value


def path_name(value):
    require(isinstance(value, str) and 0 < len(value) <= 180 and re.fullmatch(r"[A-Za-z0-9_./-]+", value), "invalid path")
    parts = value.split("/")
    require(all(part not in ("", ".", "..") and not part.endswith(".") and not DEVICE.match(part)
                for part in parts), "unsafe package path")
    return value


def unique_names(names):
    require(len(names) <= LIMIT_FILES and len(set(n.casefold() for n in names)) == len(names),
            "too many paths, duplicate or case collision")
    for name in names:
        path_name(name)


def bounded(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink in package input")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        st = os.fstat(stream.fileno())
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size <= LIMIT_FILE, "unsafe package file")
        result = stream.read(LIMIT_FILE + 1)
    require(len(result) <= LIMIT_FILE, "package file expanded")
    return result


def read_payload(src):
    src = Path(src).absolute()
    require(not any(p.is_symlink() for p in (src, *src.parents)), "symlink package source")
    if src.is_dir():
        paths = []
        for count, path in enumerate(src.rglob("*"), 1):
            require(count <= LIMIT_FILES * 2, "too many directory entries")
            require(not path.is_symlink(), "symlink package member")
            path_name(path.relative_to(src).as_posix())
            if not path.is_dir():
                paths.append(path.relative_to(src).as_posix())
            require(len(paths) <= LIMIT_FILES, "too many paths")
        unique_names(paths)
        require(sum((src / name).stat().st_size for name in paths) <= LIMIT_TOTAL, "package total limit")
        files, total = {}, 0
        for name in paths:
            raw = bounded(src / name)
            total += len(raw)
            require(total <= LIMIT_TOTAL, "package total limit")
            files[name] = raw
        return files
    require(src.name.endswith(".mygal.zip") and src.is_file() and
            src.stat().st_nlink == 1 and src.stat().st_size <= LIMIT_TOTAL, "expected directory or bounded .mygal.zip")
    with zipfile.ZipFile(src) as archive:
        entries = archive.infolist()
        unique_names([row.filename for row in entries])
        require(sum(row.file_size for row in entries) <= LIMIT_TOTAL, "ZIP total limit")
        files = {}
        for row in entries:
            mode = stat.S_IFMT(row.external_attr >> 16)
            require(not row.is_dir() and mode in (0, stat.S_IFREG) and row.orig_filename == row.filename
                    and not row.flag_bits & 1 and row.compress_type in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED)
                    and row.file_size <= LIMIT_FILE and row.file_size <= max(row.compress_size, 1) * 500,
                    "unsafe ZIP member or expansion")
            with archive.open(row) as stream:
                data = stream.read(LIMIT_FILE + 1)
            require(len(data) == row.file_size, "ZIP length mismatch")
            files[row.filename] = data
        return files


def indexed(rows, name):
    require(isinstance(rows, list), f"{name}: expected a list")
    result = {}
    seen = set()
    for row in rows:
        require(isinstance(row, dict), f"{name}: expected a record")
        key = identifier(row.get(name))
        require(key.casefold() not in seen, f"duplicate/case-colliding {name}")
        seen.add(key.casefold())
        result[key] = row
    return result


@dataclass
class Story:
    scenes: dict
    segments: dict
    lines: dict
    paths: list
    flags: dict
    entry: str
    owners: dict


def validate_story(story, cast):
    keys(story, "entry flags scenes")
    flags, entry = story["flags"], identifier(story["entry"])
    require(isinstance(flags, dict) and len(flags) <= 32, "invalid story flags")
    for key, value in flags.items():
        identifier(key)
        require(type(value) is bool, "flags are booleans")
    require(len({k.casefold() for k in flags}) == len(flags), "case-colliding flags")
    scenes = indexed(story["scenes"], "scene_id")
    require(1 <= len(scenes) <= 32, "scene count limit")
    segments, lines, choices, owners = {}, {}, {}, {}
    for scene_id, scene in scenes.items():
        keys(scene, "scene_id route_id title start segments")
        identifier(scene["route_id"])
        literal(scene["title"])
        local = indexed(scene["segments"], "label")
        require(scene["start"] in local, "missing scene start")
        for label, seg in local.items():
            keys(seg, "label lines", ("next",))
            require(label not in segments, "non-global segment ID")
            segments[label], owners[label] = seg, scene_id
            if "next" in seg:
                identifier(seg["next"])
            local_lines = indexed(seg["lines"], "line_id")
            require(local_lines, "empty segment")
            for i, (key, row) in enumerate(local_lines.items(), 1):
                require(key not in lines, "non-global line ID")
                lines[key] = row
                kind = row.get("type")
                if kind == "choice":
                    keys(row, "line_id type options")
                    require(i == len(local_lines) and "next" not in seg, "choice must terminate segment")
                    options = indexed(row["options"], "option_id")
                    require(2 <= len(options) <= 8, "invalid choices")
                    for oid, option in options.items():
                        keys(option, "option_id text target", ("when", "set"))
                        require(oid not in choices, "non-global choice ID")
                        choices[oid] = option
                        identifier(option["target"])
                        literal(option["text"])
                        for op in ("when", "set"):
                            values = option.get(op, {})
                            require(isinstance(values, dict) and values.keys() <= flags.keys() and
                                    all(type(v) is bool for v in values.values()), "unknown flag or non-boolean state")
                else:
                    require(kind in ("narration", "dialogue"), "unsupported line type")
                    keys(row, "line_id type text character_id" if kind == "dialogue" else "line_id type text")
                    require(kind != "dialogue" or row["character_id"] in cast, "unknown speaker")
                    literal(row["text"])
    for collection in (segments, lines, choices):
        require(len({key.casefold() for key in collection}) == len(collection), "case-colliding story ID")
    require(not lines.keys() & choices.keys(), "choice and line text IDs must be distinct")
    require(len(segments) <= 120 and len(lines) <= 1800 and entry in segments and
            scenes[owners[entry]]["start"] == entry, "invalid project entry or size")
    edges = {label: [seg["next"]] if "next" in seg else
             [x["target"] for x in seg["lines"][-1].get("options", [])] for label, seg in segments.items()}
    for label, targets in edges.items():
        for target in targets:
            require(target in segments and (owners[label] == owners[target] or scenes[owners[target]]["start"] == target),
                    "unknown target or illegal cross-scene entry")
    paths, visited, enabled_choices = [], set(), set()
    visits = 0

    def walk(label, route, selections, values):
        nonlocal visits
        visits += 1
        require(visits <= 4000 and label not in route, "cyclic graph or route limit")
        route = [*route, label]
        visited.add(label)
        tail = segments[label]["lines"][-1]
        if tail["type"] == "choice":
            enabled = [opt for opt in tail["options"] if all(values[k] == v for k, v in opt.get("when", {}).items())]
            require(enabled, "no legal choice for a reachable state")
            for item in enabled:
                enabled_choices.add(item["option_id"])
                walk(item["target"], route, [*selections, item["option_id"]], values | item.get("set", {}))
        elif edges[label]:
            walk(edges[label][0], route, selections, values)
        else:
            require(len(paths) < 128, "too many legal routes")
            paths.append({"segments": route, "choices": selections, "flags": values,
                          "line_ids": [row["line_id"] for part in route for row in segments[part]["lines"]]})

    walk(entry, [], [], flags.copy())
    require(visited == segments.keys() and enabled_choices == choices.keys(), "unreachable segment or choice")
    return Story(scenes, segments, lines, paths, flags, entry, owners)


def validate_event(event, where, capabilities, assets, cast):
    require(isinstance(event, dict) and event.get("type") in capabilities["events"], f"{where}: unsupported event")
    kind = event["type"]
    rule = capabilities["events"][kind]
    require(set(rule["required"]) <= event.keys() <= set(rule["fields"]) | {"type"}, f"{where}: invalid event fields")
    for attr in ("asset_id", "target", "line_id", "character_id"):
        if attr in event:
            identifier(event[attr])
    cid = event.get("character_id")
    require(cid is None or cid in cast, f"{where}: unknown actor")
    if "asset_type" in rule:
        entry = assets.get(event["asset_id"])
        require(entry is not None and entry["type"] == rule["asset_type"], f"{where}: unknown asset or wrong type")
        require(entry["type"] != "sprite" or entry["character_id"] == cid, f"{where}: sprite owned by another actor")
    for attr, allowed in (("transition", "transitions"), ("position", "positions"), ("animation", "animations")):
        require(attr not in event or event[attr] in capabilities[allowed], f"{where}: unsupported {attr}")
    for attr in ("seconds", "fadein", "fadeout"):
        require(attr not in event or (type(event[attr]) in (int, float) and isfinite(event[attr])
                                      and 0 <= event[attr] <= 10), f"{where}: invalid duration")
    return kind


def validate_boards(boards, graph, assets, cast):
    require(set(boards) == set(graph.scenes), "exactly one board per declared scene")
    capabilities = profile()
    for scene, board in boards.items():
        keys(board, "schema_version scene_id route_id shots")
        require(type(board["schema_version"]) is int and board["schema_version"] == 2 and board["scene_id"] == scene
                and board["route_id"] == graph.scenes[scene]["route_id"], "invalid V2 scene binding")
        shots = indexed(board["shots"], "shot_id")
        segments = {seg["label"]: seg for seg in graph.scenes[scene]["segments"]}
        order, observed = [], defaultdict(list)
        for shot_id, shot in shots.items():
            keys(shot, "shot_id segment emotional_intent events")
            label = shot["segment"]
            require(label in segments and isinstance(shot["emotional_intent"], str) and shot["emotional_intent"].strip(),
                    "invalid shot/segment")
            if not order or order[-1] != label:
                order.append(label)
            require(isinstance(shot["events"], list) and shot["events"], "empty shot")
            for event in shot["events"]:
                require(len(observed[label]) < 400 and (not observed[label] or
                        observed[label][-1]["type"] not in ("choice", "jump")), "event after terminal or limit")
                require(isinstance(event, dict), "event mapping expected")
                meta = {"anchor_line_id", "reason", "offstage"}
                kind = validate_event({k: v for k, v in event.items() if k not in meta}, shot_id, capabilities, assets, cast)
                if "offstage" in event:
                    require(kind == "dialogue" and type(event["offstage"]) is bool, "invalid offstage flag")
                if kind in DIRECTED or "animation" in event or {"anchor_line_id", "reason"} & event.keys():
                    require(event.get("anchor_line_id") in {line["line_id"] for line in segments[label]["lines"]} and
                            isinstance(event.get("reason"), str) and event["reason"].strip(), "missing motive or local anchor")
                observed[label].append(event)
        require(order == list(segments), "incomplete or reordered storyboard segments")
        for label, seg in segments.items():
            events = observed[label]
            require([(e["type"], e["line_id"]) for e in events if e["type"] in INTERACTIONS] ==
                    [(e["type"], e["line_id"]) for e in seg["lines"]], "storyboard changed source line order/coverage")
            jumps = [e["target"] for e in events if e["type"] == "jump"]
            require(jumps == ([seg["next"]] if "next" in seg else []), "storyboard jump differs from story")


def audio_duration(raw, suffix):
    if suffix == ".wav":
        with wave.open(BytesIO(raw)) as reader:
            require(reader.getnchannels() in (1, 2) and reader.getsampwidth() in (1, 2, 3, 4)
                    and 8000 <= reader.getframerate() <= 192000, "unsupported WAV")
            count = reader.getnframes()
            require(len(reader.readframes(count)) == count * reader.getsampwidth() * reader.getnchannels(),
                    "truncated WAV")
            return count / reader.getframerate()
    last, offset, sequence, preskip, serial = 0, 0, 0, None, None
    while offset < len(raw):
        require(len(raw) - offset >= 27 and raw[offset:offset + 5] == b"OggS\0", "invalid Opus Ogg page")
        kind, granule, stream, seq = struct.unpack_from("<BQII", raw, offset + 5)
        count = raw[offset + 26]
        start = offset + 27 + count
        end = start + sum(raw[offset + 27:start])
        require(end <= len(raw) and count > 0 and seq == sequence and (serial is None or serial == stream),
                "truncated or multiplexed Opus")
        if offset == 0:
            require(kind & 2 and raw[start:start + 8] == b"OpusHead" and end - start >= 19, "not Opus")
            preskip = int.from_bytes(raw[start + 10:start + 12], "little")
            serial = stream
        require(not kind & 4 or end == len(raw), "multiple Opus streams")
        offset, sequence, last = end, seq + 1, granule
    require(preskip is not None and kind & 4 and last >= preskip, "invalid Opus duration")
    return (last - preskip) / 48000


def check_media(asset, raw):
    suffix = PurePosixPath(asset["path"]).suffix
    require(asset["type"] in KINDS and suffix in KINDS[asset["type"]], "wrong media extension")
    if suffix in (".png", ".webp"):
        with Image.open(BytesIO(raw)) as img:
            require(img.format == suffix[1:].upper() and img.size == tuple(asset.get("dimensions", []))
                    and max(img.size) <= 4096 and getattr(img, "n_frames", 1) == 1, "image type/dimensions differ")
            img.verify()
        return
    duration = audio_duration(raw, suffix)
    stated = asset.get("duration")
    require(0 < duration <= 1800 and type(stated) in (int, float) and abs(stated - duration) < .08, "audio duration differs")


@dataclass
class Package:
    manifest: dict
    files: dict
    graph: Story
    boards: dict
    cast: dict
    assets: dict
    licenses: dict


def validate(files):
    manifest = decode(files["manifest.json"])
    keys(manifest, "format version schema_sha256 package_id game_id project_id revision capability entry status files")
    capability, schema = pin_profiles()
    require(manifest["format"] == "mygal-content" and type(manifest["version"]) is int and manifest["version"] == 1
            and manifest["schema_sha256"] == schema and manifest["capability"] == capability, "unsupported package/schema/profile")
    for attr in ("package_id", "game_id", "project_id"):
        identifier(manifest[attr])
    require(type(manifest["revision"]) is int and 0 < manifest["revision"] <= 10**9
            and manifest["status"] in ("internal_test", "release_approved"), "unapproved package or invalid revision")
    require(isinstance(manifest["files"], dict) and set(files) == set(manifest["files"]) | {"manifest.json"}
            and "manifest.json" not in manifest["files"] and DATA <= files.keys(), "manifest file inventory differs")
    unique_names(list(files))
    for name, record in manifest["files"].items():
        keys(record, "type size sha256")
        raw = files[name]
        require(type(record["size"]) is int and len(raw) == record["size"] and digest(raw) == record["sha256"],
                f"hash/size mismatch: {name}")
        require((name in DATA and record["type"] == "data") or
                (re.fullmatch(r"assets/[a-z0-9_]+\.(?:png|webp|wav|opus)", name) and record["type"] == "media"),
                "unapproved package member type")
    cast = indexed(decode(files["characters.json"]), "character_id")
    for character in cast.values():
        keys(character, "character_id name")
        literal(character["name"])
    assets = indexed(decode(files["assets.json"]), "asset_id")
    licenses = indexed(decode(files["licenses.json"]), "asset_id")
    require(licenses.keys() == assets.keys(), "asset licensing inventory differs")
    paths = set()
    for asset_id, asset in assets.items():
        keys(asset, "asset_id type path quality test_only", ("character_id", "expression", "dimensions", "duration"))
        path = asset["path"]
        require(path in files and path not in DATA and path != "manifest.json" and path not in paths and
                PurePosixPath(path).stem == asset_id.lower(), "invalid, missing or reused asset path")
        paths.add(path)
        require(type(asset["test_only"]) is bool and asset["quality"] in ("accepted", "reviewed"), "asset quality not accepted")
        if asset["type"] == "sprite":
            require(asset.get("character_id") in cast, "unknown sprite owner")
            if "expression" in asset:
                identifier(asset["expression"])
        else:
            require(not {"character_id", "expression"} & asset.keys(), "unexpected media ownership metadata")
        images = asset["type"] in ("background", "sprite", "cg")
        require(("dimensions" in asset and "duration" not in asset) if images else
                ("duration" in asset and "dimensions" not in asset), "invalid media dimensions or duration field")
        license_row = licenses[asset_id]
        keys(license_row, "asset_id status terms")
        require(license_row["status"] in ("internal_approved", "release_approved") and
                isinstance(license_row["terms"], str) and license_row["terms"].strip(), "media not authorized")
        if manifest["status"] == "release_approved":
            require(not asset["test_only"] and asset["quality"] == "reviewed" and
                    license_row["status"] == "release_approved", "test or unreviewed media cannot ship")
        check_media(asset, files[path])
    require(set(files) == DATA | paths | {"manifest.json"}, "unregistered package asset")
    story = validate_story(decode(files["story.json"]), cast)
    require(story.entry == manifest["entry"], "entry binding differs")
    boards = decode(files["storyboard.json"])
    validate_boards(boards, story, assets, cast)
    return Package(manifest, files, story, boards, cast, assets, licenses)


def receive(path):
    try:
        return validate(read_payload(path))
    except (OSError, KeyError, TypeError, RecursionError, wave.Error, EOFError, zipfile.BadZipFile) as exc:
        raise ValueError(f"invalid package: {exc}") from exc
