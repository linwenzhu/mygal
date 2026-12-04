"""B+ post-processed variant of the native B sprites (clearly separated from B).

The native Emotion Studio output keeps a cyan/green fringe on hair edges from the
chroma-key boundary re-key. This optional despill is a plain post-process, not a
native result; B remains the raw native output.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
EMOTIONS = ["natural", "smile", "laugh", "angry", "sad", "surprised"]
REGION = (200, 60, 700, 580)  # head/neck only


def font(size):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def despill(rgba):
    out = rgba.copy()
    rgb = out[..., :3].astype(np.int16)
    red, green, blue = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cap = np.maximum(red, blue)
    excess = green - cap
    fringe = (excess > 8) & (out[..., 3] > 0)
    y0, y1, x0, x1 = REGION[1], REGION[3], REGION[0], REGION[2]
    region = np.zeros(fringe.shape, dtype=bool)
    region[y0:y1, x0:x1] = True
    fringe &= region
    green_new = np.where(fringe, cap + np.maximum(excess, 0) * 0.15, green)
    out[..., 1] = np.clip(green_new, 0, 255).astype(np.uint8)
    return out, int(fringe.sum())


def main():
    target = REPO / "B_vnccs" / "plus_500x760"
    target.mkdir(parents=True, exist_ok=True)
    stats = {}
    for emotion in EMOTIONS:
        source = REPO / "B_vnccs" / "sprites_500x760" / f"B_{emotion}.png"
        rgba = np.array(Image.open(source).convert("RGBA"))
        fixed, count = despill(rgba)
        Image.fromarray(fixed, "RGBA").save(target / f"B_plus_{emotion}.png")
        stats[emotion] = {"despilled_pixels": count}
    # comparison preview for the face area
    crop = (90, 20, 410, 420)
    cw, ch = crop[2] - crop[0], crop[3] - crop[1]
    sheet = Image.new("RGB", (cw * 6, ch * 2 + 60), "#e8e8ef")
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), "B native raw (top) vs B+ green-despill post-process (bottom) - 500x760 exports, face crop",
              fill="black", font=font(14))
    for index, emotion in enumerate(EMOTIONS):
        for row, directory, prefix in ((0, "sprites_500x760", "B"), (1, "plus_500x760", "B_plus")):
            img = Image.open(REPO / "B_vnccs" / directory / f"{prefix}_{emotion}.png").convert("RGBA")
            panel = Image.new("RGBA", (500, 760), (236, 236, 242, 255))
            panel.alpha_composite(img)
            sheet.paste(panel.convert("RGB").crop(crop), (cw * index, 40 + row * ch))
            draw.text((cw * index + 6, 42 + row * ch), emotion, fill="#333333", font=font(12))
    sheet.save(REPO / "previews" / "B_plus_vs_native_face_zoom.png")
    (WORK / "logs" / "B_plus_despill_stats.json").write_text(
        json.dumps({"method": "green-dominant fringe despill, g'=max(r,b)+0.15*excess, head region only",
                    "region_ltrb": list(REGION), "stats": stats}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
