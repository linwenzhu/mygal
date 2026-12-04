"""Build manifest.yaml and checksums.sha256 for the W11 experiment handoff."""
import hashlib
import json
from pathlib import Path

import yaml
from PIL import Image

REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
EXPERIMENT = "W11_vnccs_same_character_expression_differential"
EMOTIONS = ["natural", "smile", "laugh", "angry", "sad", "surprised"]


def sha256(path: Path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def image_entry(relative, asset_id, method, source, model, seed, extra=None):
    path = REPO / relative
    image = Image.open(path)
    entry = {
        "asset_id": asset_id,
        "type": "sprite",
        "relative_path": relative,
        "dimensions": list(image.size),
        "mode": image.mode,
        "method": method,
        "source": source,
        "model_version": model,
        "seed": seed,
        "test_only": True,
        "quality_status": "generated",
        "license_status": "pending",
        "sha256": sha256(path),
    }
    if extra:
        entry.update(extra)
    return entry


def main():
    assets = []
    base_entry = image_entry(
        "base/B_neutral_500x760.png", "W11_BASE_NEUTRAL_500x760",
        "fixed neutral base exported 640x960 -> LANCZOS 500x760 RGBA with shared u2net alpha",
        "work/s0-assets/raw/B_neutral_final.png (same-seed txt2img seed 77002)",
        "Illustrious-XL-v0.1.safetensors; u2net.onnx", 77002, {"role": "reference base for A and C"}
    )
    assets.append(base_entry)
    for emotion in EMOTIONS:
        assets.append(image_entry(
            f"A_same_seed/A_{emotion}.png", f"W11_A_{emotion.upper()}",
            "same-seed txt2img full redraw + u2net shared alpha + LANCZOS 500x760",
            f"raw640/A_{emotion}_640x960.png (A route)",
            "Illustrious-XL-v0.1.safetensors; u2net.onnx", 77002,
            {"route": "A_same_seed", "note": "not a local edit; body drift expected"},
        ))
        assets.append(image_entry(
            f"C_inpaint/C_{emotion}.png", f"W11_C_{emotion.upper()}",
            "fixed base + pre-defined face mask + ComfyUI masked inpaint (2x/3x face crop, SetLatentNoiseMask) + fixed-base composite + shared alpha + LANCZOS 500x760",
            f"raw640/C_{emotion}_640x960_rgba.png; raw_comfy_crop/C_{emotion}_crop256.png",
            "Illustrious-XL-v0.1.safetensors; u2net.onnx", 77002,
            {"route": "C_inpaint", "note": "ordinary ComfyUI inpaint; NOT native VNCCS"},
        ))
    for name, relative in (
        ("raw_face_region", "masks/face_mask_raw.png"),
        ("dilated_edit_region", "masks/face_mask_dilated.png"),
        ("feathered_blend_region", "masks/face_mask_feather.png"),
        ("comfy_load_mask", "masks/face_mask_comfy.png"),
        ("overlay_visualization", "masks/face_mask_overlay.png"),
    ):
        path = REPO / relative
        image = Image.open(path)
        assets.append({
            "asset_id": "W11_MASK_" + name.upper(),
            "type": "mask",
            "relative_path": relative,
            "dimensions": list(image.size),
            "mode": image.mode,
            "method": "pre-defined before generation; see masks/mask_definition.json",
            "test_only": True,
            "quality_status": "generated",
            "license_status": "pending",
            "sha256": sha256(path),
        })
    for name, relative, note in (
        ("W11_B_NATIVE_CHARACTERCREATOR_RUN1", "B_vnccs/B_charactercreator_neutral_run1_792x1408.png",
         "real native /vnccs/preview_generate output, 34.8-38.7 s; not an expression variant"),
        ("W11_B_NATIVE_CHARACTERCREATOR_RUN2", "B_vnccs/B_charactercreator_neutral_run2_792x1408.png",
         "second native /vnccs/preview_generate run; same request/seed, not pixel identical (mean abs diff 1.39)"),
        ("W11_B_NATIVE_HEAD_CROP", "B_vnccs/B_charactercreator_neutral_headcrop.png",
         "head crop of the native preview for quick review"),
    ):
        path = REPO / relative
        image = Image.open(path)
        assets.append({
            "asset_id": name,
            "type": "native_reference",
            "relative_path": relative,
            "dimensions": list(image.size),
            "mode": image.mode,
            "method": "VNCCS 3.4.4 /vnccs/preview_generate (CharacterCreator)",
            "model_version": "Illustrious-XL-v0.1.safetensors via VNCCS 3.4.4 @425ecd9",
            "seed": 12042026,
            "test_only": True,
            "quality_status": "generated",
            "license_status": "pending",
            "note": note + "; contains underwear in the full frame - review before any public push",
            "sha256": sha256(path),
        })

    manifest = {
        "experiment": EXPERIMENT,
        "test_only": True,
        "license_status": "pending",
        "character": {
            "character_id": "CHR_TEST_B (S0_TEST_B profile)",
            "canvas": "500x760 RGBA bottom-center anchor; raw 640x960 retained",
            "shared_alpha": "one u2net matte of the fixed neutral base reused for every A and C sprite",
        },
        "verdict": {
            "native_vnccs_expressions": "blocked",
            "native_blocker": "RuntimeError: Required node 'UltralyticsDetectorProvider' is not available (ComfyUI-Impact-Pack not installed)",
            "c_route_feasibility": "technically verified on local hardware; NOT a VNCCS native pass",
            "author_quality_review": "pending",
        },
        "assets": assets,
        "evidence": {
            "metrics": "metrics.csv",
            "blind_review": "blind_scores.csv",
            "checksums": "checksums.sha256",
            "native_attempt_log": "logs/native_emotions_attempt1.log.json",
            "environment_evidence": "logs/w11_1_environment_evidence.json",
            "renpy_switch_analysis": "logs/renpy_switch_analysis.json",
            "renpy_screenshots": "renpy_test/screenshots/",
        },
        "excluded": "model weights, ComfyUI caches, full-resolution intermediate renders outside this folder, API keys",
        "known_limits": [
            "C sprites change 6.20-6.30% of visible pixels outside the raw semantic face rectangle because the pre-defined edit mask includes a 12 px dilation ring; outside the feathered edit mask the change is 0.0000%.",
            "C blends only within the fixed feathered mask; a faint boundary can be visible where skin tone differs.",
            "The native VNCCS CharacterCreator preview contains underwear in the full frame (model output); test-only, licence pending.",
        ],
    }
    (REPO / "manifest.yaml").write_text(
        yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8"
    )

    # checksums for every file except the checksum list itself
    lines = []
    for path in sorted(REPO.rglob("*")):
        if not path.is_file() or path.name == "checksums.sha256":
            continue
        relative = path.relative_to(REPO).as_posix()
        lines.append(f"{sha256(path)}  {relative}")
    (REPO / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"assets": len(assets), "files": len(lines)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
