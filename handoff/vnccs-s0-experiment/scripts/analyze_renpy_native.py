"""Extend the Ren'Py switch analysis with the native B route and publish evidence."""
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHOTS = Path(r"F:\MyGal-AI\work\w11-experiment\renpy\w11_sprite_test\screenshots")
REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
PREVIEWS = REPO / "previews"
LOGS = REPO / "logs"


def font(size):
    for name in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/simhei.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def non_black_bbox(path):
    image = np.array(Image.open(path).convert("RGB")).astype(np.int16)
    mask = image.max(axis=2) > 8
    ys, xs = np.nonzero(mask)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None


def region(path, bbox=None):
    image = np.array(Image.open(path).convert("RGB")).astype(np.int16)
    if bbox is None:
        bbox = non_black_bbox(path)
    return image[bbox[1]:bbox[3] + 1, bbox[0]:bbox[2] + 1]


def route_analysis(prefix):
    frames = sorted(path for path in SHOTS.glob(f"{prefix}_*.png"))
    expression = [path for path in frames if "dialogue" not in path.stem]
    bboxes = {tuple(non_black_bbox(path)) for path in expression}
    loop = None
    first = SHOTS / f"{prefix}_01_natural.png"
    loop_shot = SHOTS / f"{prefix}_08_loop_natural.png"
    if first.exists() and loop_shot.exists():
        loop = bool(np.array_equal(region(first), region(loop_shot)))
    return {
        "frames": [path.stem for path in frames],
        "expression_bbox_set": sorted(bboxes),
        "expression_bbox_stable": len(bboxes) == 1,
        "loop_natural_pixel_identical": loop,
        "dialogue_frame": any("dialogue" in path.stem for path in frames),
    }


def main():
    routes = {name: route_analysis(name) for name in ("a", "b", "c")}
    result = {
        "note": "Temporary Ren'Py 8.6.2 project; sprites at fixed bottom-center position, zoom 0.85, 1280x720 game.",
        "routes": routes,
        "frames_total": len(list(SHOTS.glob("*.png"))),
    }
    (REPO / "logs" / "renpy_switch_analysis.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    # copy B screenshots next to the existing ones (old screenshots untouched)
    target = REPO / "renpy_test" / "screenshots"
    target.mkdir(parents=True, exist_ok=True)
    copied = 0
    for path in sorted(SHOTS.glob("b_*.png")):
        shutil.copy2(path, target / path.name)
        copied += 1
    shutil.copy2(SHOTS.parent / "game" / "script.rpy", REPO / "renpy_test" / "script.rpy")

    # B GIF from the real engine screenshots (sprite area)
    frames = []
    for name in ("b_01_natural", "b_02_smile", "b_03_laugh", "b_04_angry", "b_05_sad", "b_06_surprised"):
        path = SHOTS / f"{name}.png"
        if not path.exists():
            continue
        image = Image.open(path).convert("RGB")
        frames.append(image.crop((500, 80, 1100, 900)).resize((450, 615), Image.Resampling.LANCZOS))
    if frames:
        frames[0].save(PREVIEWS / "renpy_switch_B_native.gif", save_all=True,
                       append_images=frames[1:], duration=800, loop=0)

    # combined contact sheet (all three routes)
    labels = [("c_01_natural", "C natural"), ("b_01_natural", "B natural"), ("a_01_natural", "A natural"),
              ("c_07_dialogue_zh", "C zh dialogue"), ("b_07_dialogue_zh", "B zh dialogue"),
              ("a_07_dialogue_zh", "A zh dialogue"),
              ("c_06_surprised", "C surprised"), ("b_06_surprised", "B surprised"), ("a_06_surprised", "A surprised")]
    thumbs = []
    for name, label in labels:
        path = SHOTS / f"{name}.png"
        if path.exists():
            thumbs.append((label, Image.open(path).convert("RGB")))
    tw, th = 400, 225
    columns = 3
    rows_count = (len(thumbs) + columns - 1) // columns
    sheet = Image.new("RGB", (tw * columns, th * rows_count + 30), "#111111")
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 7), "Ren'Py 8.6.2 temporary project - A/B/C routes, fixed position, Chinese dialogue",
              fill="white", font=font(15))
    for index, (label, image) in enumerate(thumbs):
        x = (index % columns) * tw
        y = 30 + (index // columns) * th
        sheet.paste(image.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 6, y + 4), label, fill="#ffd24d", font=font(14))
    sheet.save(PREVIEWS / "renpy_switch_contact_sheet_all.png")
    print(json.dumps({"result": result, "b_screenshots_copied": copied}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
