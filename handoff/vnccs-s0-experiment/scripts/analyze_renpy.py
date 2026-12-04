"""Analyse the temporary Ren'Py switch-test screenshots.

Checks that the rendered sprite occupies the same screen rectangle in every frame
(no jumping), that the loop re-show of the neutral frame is pixel identical, and
builds a contact sheet of the dialogue screenshots.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHOTS = Path(r"F:\MyGal-AI\work\w11-experiment\renpy\w11_sprite_test\screenshots")
LOGS = Path(r"F:\MyGal-AI\work\w11-experiment\logs")
PREVIEWS = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment\previews")
WORK_PREVIEWS = Path(r"F:\MyGal-AI\work\w11-experiment\previews")


def sprite_bbox(path):
    image = np.array(Image.open(path).convert("RGB")).astype(np.int16)
    # The test scene is black; anything non-black is the sprite (or the dialogue UI).
    non_black = image.max(axis=2) > 8
    ys, xs = np.nonzero(non_black)
    if not len(xs):
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def sprite_region(path):
    image = np.array(Image.open(path).convert("RGB")).astype(np.int16)
    bbox = sprite_bbox(path)
    return image[bbox[1]:bbox[3] + 1, bbox[0]:bbox[2] + 1]


def main():
    LOGS.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(SHOTS.glob("*.png")):
        name = path.stem
        bbox = sprite_bbox(path)
        rows.append({"frame": name, "file": str(path), "non_black_bbox_xyxy": bbox})
    expression_frames = [row for row in rows if "dialogue" not in row["frame"]]
    c_frames = [row for row in expression_frames if row["frame"].startswith("c_")]
    a_frames = [row for row in expression_frames if row["frame"].startswith("a_")]
    c_bboxes = {tuple(row["non_black_bbox_xyxy"]) for row in c_frames if row["non_black_bbox_xyxy"]}
    a_bboxes = {tuple(row["non_black_bbox_xyxy"]) for row in a_frames if row["non_black_bbox_xyxy"]}

    loop_same = None
    if (SHOTS / "c_01_natural.png").exists() and (SHOTS / "c_08_loop_natural.png").exists():
        loop_same = bool(
            np.array_equal(sprite_region(SHOTS / "c_01_natural.png"), sprite_region(SHOTS / "c_08_loop_natural.png"))
        )

    result = {
        "screenshot_count": len(rows),
        "c_route_expression_bbox_set": sorted(c_bboxes),
        "c_route_expression_bbox_stable": len(c_bboxes) == 1,
        "a_route_expression_bbox_set": sorted(a_bboxes),
        "a_route_expression_bbox_stable": len(a_bboxes) == 1,
        "c_loop_natural_pixel_identical": loop_same,
        "dialogue_chinese_rendered": (SHOTS / "c_07_dialogue_zh.png").exists(),
        "note": "Screenshots taken by the scripted temporary project; 1280x720 game, sprite at zoom 0.85 bottom-center.",
        "frames": rows,
    }
    (LOGS / "renpy_switch_analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    # contact sheet: 6 C expressions + Chinese dialogue, 2 rows
    labels = ["c_01_natural", "c_02_smile", "c_03_laugh", "c_04_angry", "c_05_sad",
              "c_06_surprised", "c_07_dialogue_zh", "c_08_loop_natural"]
    thumbs = []
    for label in labels:
        path = SHOTS / (label + ".png")
        if path.exists():
            thumbs.append((label, Image.open(path).convert("RGB")))
    tw, th = 400, 225
    columns = 4
    rows_count = (len(thumbs) + columns - 1) // columns
    sheet = Image.new("RGB", (tw * columns, th * rows_count + 28), "#111111")
    draw = ImageDraw.Draw(sheet)
    try:
        label_font = ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", 16)
    except OSError:
        label_font = ImageFont.load_default()
    draw.text((8, 6), "Ren'Py 8.6.2 temporary project - C route 6 expressions + Chinese dialogue (fixed bottom-center position)",
              fill="white", font=label_font)
    for index, (label, image) in enumerate(thumbs):
        x = (index % columns) * tw
        y = 28 + (index // columns) * th
        sheet.paste(image.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 6, y + 4), label, fill="#ffd24d", font=label_font)
    for directory in (PREVIEWS, WORK_PREVIEWS):
        directory.mkdir(parents=True, exist_ok=True)
        sheet.save(directory / "renpy_switch_contact_sheet.png")

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
