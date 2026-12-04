"""Validate a project or handoff asset manifest and its licenses."""

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image

from .project_data import DataError, demand, index, project_path, read_registry, read_yaml

STATUSES = {"requested", "generating", "generated", "revision_required", "approved", "integrated"}
LICENSE_STATUSES = {"pending", "approved", "rejected"}
IMAGE_TYPES = {"sprite", "background", "cg"}
AUDIO_TYPES = {"bgm", "sfx"}
AUDIO_SUFFIXES = {".ogg", ".opus", ".wav", ".flac", ".mp3"}
SPRITE_ANCHORS = {"bottom_center", "bottom_left", "bottom_right"}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def check_image(path, asset):
    key = asset["asset_id"]
    try:
        with Image.open(path) as image:
            demand(image.format in {"PNG", "WEBP"}, f"{key}: expected PNG or WebP")
            image.load()
            demand(asset.get("dimensions") == list(image.size), f"{key}: dimensions mismatch")
            if asset["type"] in {"background", "cg"}:
                demand(image.size == (1920, 1080), f"{key}: expected 1920x1080")
            if asset["type"] == "sprite":
                alpha = image.convert("RGBA").getchannel("A")
                low, high = alpha.getextrema()
                demand(low < 255 and high > 0, f"{key}: expected visible art with transparency")
    except OSError as exc:
        raise DataError(f"{key}: unreadable image {path}") from exc


def check_audio(path, expected, key):
    try:
        output = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
             "stream=codec_name:format=duration", "-of", "json", str(path)],
            stderr=subprocess.PIPE, text=True, timeout=15,
        )
        data = json.loads(output)
        duration = float(data["format"]["duration"])
        codec = data["streams"][0]["codec_name"]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError) as exc:
        raise DataError(f"{key}: ffprobe could not verify audio") from exc
    demand(codec in {"opus", "vorbis", "pcm_s16le", "flac", "mp3"},
           f"{key}: unsupported codec {codec}")
    demand(math.isfinite(duration) and abs(expected - duration) <= max(0.1, duration * 0.01),
           f"{key}: duration mismatch ({expected} vs {duration})")


def validate_assets(directory, *, release=False, probe_audio=False, characters=None):
    records = index(read_yaml(directory / "manifest.yaml").get("assets"), "asset_id", "assets")
    licenses = index(read_yaml(directory / "licenses.yaml").get("licenses"), "asset_id", "licenses")
    files_root = directory.parent if directory.name == "assets" else directory
    demand(set(records) == set(licenses), f"missing or orphan licenses: {sorted(set(records) ^ set(licenses))}")
    for key, asset in records.items():
        asset_type = asset.get("type")
        demand(asset_type in IMAGE_TYPES | AUDIO_TYPES, f"{key}: invalid asset type")
        if asset_type == "sprite":
            owner = asset.get("character_id")
            demand(isinstance(owner, str) and (characters is None or owner in characters),
                   f"{key}: unknown sprite character")
            anchor = asset.get("anchor")
            demand(anchor is None or anchor in SPRITE_ANCHORS, f"{key}: invalid sprite anchor {anchor!r}")
        path = project_path(files_root, asset.get("relative_path"))
        if directory.name == "assets":
            demand(path.relative_to(files_root).parts[0] == "game", f"{key}: game assets belong in game/")
        license_record = licenses[key]
        quality = asset.get("quality_status")
        rights = asset.get("license_status")
        demand(quality in STATUSES and rights in LICENSE_STATUSES, f"{key}: invalid approval status")
        demand(rights == license_record.get("status"), f"{key}: asset and license status differ")
        for field in ("source", "model_version"):
            demand(isinstance(asset.get(field), str) and bool(asset[field].strip()), f"{key}: missing {field}")
        if rights == "approved":
            for field in ("terms", "evidence"):
                demand(isinstance(license_record.get(field), str) and bool(license_record[field].strip()),
                       f"{key}: approved license needs {field}")
        if release:
            demand(quality in {"approved", "integrated"} and rights == "approved" and not asset.get("test_only"),
                   f"{key}: asset is not allowed in a public release")
        sha = asset.get("sha256")
        demand(isinstance(sha, str) and re.fullmatch("[0-9a-f]{64}", sha) and sha == digest(path),
               f"{key}: SHA256 mismatch")
        if asset_type in IMAGE_TYPES:
            check_image(path, asset)
        else:
            expected = asset.get("duration")
            demand(path.suffix.lower() in AUDIO_SUFFIXES and type(expected) in (int, float)
                   and math.isfinite(expected) and expected > 0, f"{key}: missing or invalid audio format/duration")
            if probe_audio:
                check_audio(path, expected, key)
    return records, licenses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--probe-audio", action="store_true")
    args = parser.parse_args()
    try:
        records, _ = validate_assets(args.root / "assets", release=args.release, probe_audio=args.probe_audio,
                                     characters=read_registry(args.root))
    except DataError as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Assets: {len(records)} verified")


if __name__ == "__main__":
    main()
