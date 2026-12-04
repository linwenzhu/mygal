"""W11.3 pre-defined face edit mask on the fixed neutral base (640x960).

The mask is defined once, before any generation, in the fixed base coordinate
system. It covers brows, eyes, nose, mouth and a limited cheek area. Dilation and
feather boundaries are stored as separate files; the edit region is never grown
after generation to hide drift.

Outputs (work/w11-experiment/masks and repo handoff):
  face_mask_raw.png       hard rounded-rect face region
  face_mask_dilated.png   raw dilated by DILATE px
  face_mask_feather.png   0..255 soft boundary (blur of dilated) used for blending
  face_mask_comfy.png     white-on-black RGB hard mask fed to ComfyUI LoadImage
  face_mask_overlay.png   visualization on the fixed base
  mask_definition.json    coordinates + coverage metrics
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = Path(r"F:\MyGal-AI\work\s0-assets\raw\B_neutral_final.png")
WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
MASK_DIR = WORK / "masks"
REPO_MASKS = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment\masks")
COMFY_INPUT = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\input")

# Fixed coordinate system: the 640x960 neutral base (B_leutral_final.png).
# Measured from the real sprite; covers brows (y~136), eyes (~165-205),
# nose, mouth (~245-272) and cheeks, without the coat/neck collar.
FACE_RECT = (258, 134, 388, 286)  # left, top, right, bottom (exclusive)
CORNER_RADIUS = 34
DILATE = 12
FEATHER_SIGMA = 10


def build():
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    REPO_MASKS.mkdir(parents=True, exist_ok=True)
    base = Image.open(BASE).convert("RGB")
    size = base.size
    assert size == (640, 960), size

    raw = Image.new("L", size, 0)
    draw = ImageDraw.Draw(raw)
    draw.rounded_rectangle(FACE_RECT, radius=CORNER_RADIUS, fill=255)
    arr = np.array(raw) > 0

    dilated = Image.fromarray((arr * 255).astype(np.uint8), "L").filter(
        ImageFilter.MaxFilter(DILATE * 2 + 1)
    )
    dilated_arr = np.array(dilated) > 0
    feather = dilated.filter(ImageFilter.GaussianBlur(FEATHER_SIGMA))
    feather_arr = np.array(feather)

    raw.save(MASK_DIR / "face_mask_raw.png")
    dilated.save(MASK_DIR / "face_mask_dilated.png")
    feather.save(MASK_DIR / "face_mask_feather.png")
    Image.fromarray(np.where(dilated_arr, 255, 0).astype(np.uint8), "L").convert("RGB").save(
        MASK_DIR / "face_mask_comfy.png"
    )

    overlay = np.array(base).copy()
    # translucent red fill inside raw mask, blue line at the dilated boundary
    inside = np.array(raw) > 0
    overlay[inside] = (0.55 * overlay[inside] + 0.45 * np.array([220, 40, 40])).astype(np.uint8)
    eroded = np.array(dilated.filter(ImageFilter.MinFilter(3))) > 0
    boundary = dilated_arr & ~eroded
    overlay[boundary] = [0, 160, 255]
    Image.fromarray(overlay).save(MASK_DIR / "face_mask_overlay.png")
    Image.fromarray(overlay).save(REPO_MASKS / "face_mask_overlay.png")

    total = int(size[0] * size[1])
    definition = {
        "base_image": str(BASE),
        "base_size": list(size),
        "coordinate_system": "fixed 640x960 neutral base pixels, origin top-left",
        "face_rect_ltrb": list(FACE_RECT),
        "corner_radius": CORNER_RADIUS,
        "dilate_px": DILATE,
        "feather_sigma_px": FEATHER_SIGMA,
        "raw_mask_pixels": int(arr.sum()),
        "raw_mask_coverage": round(float(arr.sum()) / total, 6),
        "dilated_mask_pixels": int(dilated_arr.sum()),
        "dilated_mask_coverage": round(float(dilated_arr.sum()) / total, 6),
        "feathered_mask_pixels": int((feather_arr > 0).sum()),
        "feathered_mask_coverage": round(float((feather_arr > 0).sum()) / total, 6),
        "note": "Mask fixed before generation; not expanded after outputs to hide drift.",
    }
    (MASK_DIR / "mask_definition.json").write_text(json.dumps(definition, indent=2), encoding="utf-8")
    (REPO_MASKS / "mask_definition.json").write_text(json.dumps(definition, indent=2), encoding="utf-8")

    for name in ("face_mask_raw.png", "face_mask_dilated.png", "face_mask_feather.png", "face_mask_comfy.png"):
        (REPO_MASKS / name).write_bytes((MASK_DIR / name).read_bytes())

    # copies for ComfyUI LoadImage
    COMFY_INPUT.mkdir(parents=True, exist_ok=True)
    base.save(COMFY_INPUT / "w11_B_neutral.png")
    Image.open(MASK_DIR / "face_mask_comfy.png").save(COMFY_INPUT / "w11_face_mask.png")
    print(json.dumps(definition, indent=2))


if __name__ == "__main__":
    build()
