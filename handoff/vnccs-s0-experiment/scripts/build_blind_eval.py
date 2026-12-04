"""Blind A/C review sheet and blank scoring CSV.

The reviewer sees only random side labels (S1/S2) and scores each sprite from
0 to 100 plus severe defects / pass-fail. The route behind each side is stored
separately in logs/blind_mapping.csv; no agent score is filled in here.
"""
import csv
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
LOGS = REPO / "logs"
PREVIEWS = REPO / "previews"
BLIND = PREVIEWS / "blind"
EMOTIONS = ["natural", "smile", "laugh", "angry", "sad", "surprised"]
ROUTES = {"A": "A_same_seed/A_{emotion}.png", "C": "C_inpaint/C_{emotion}.png"}
RNG_SEED = 20261204


def font(size):
    for name in ("C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    BLIND.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    rng = random.Random(RNG_SEED)
    mapping_rows = []
    score_rows = []
    for emotion in EMOTIONS:
        pair = list(ROUTES.keys())
        rng.shuffle(pair)
        canvas = Image.new("RGB", (500 * 2 + 30, 800), "#ececf2")
        draw = ImageDraw.Draw(canvas)
        draw.text((10, 8), f"blind pair: {emotion} - score each side 0-100", fill="black", font=font(16))
        for index, route in enumerate(pair):
            side = f"S{index + 1}"
            path = REPO / ROUTES[route].format(emotion=emotion)
            sprite = Image.open(path).convert("RGBA")
            panel = Image.new("RGBA", (500, 760), (236, 236, 242, 255))
            panel.alpha_composite(sprite)
            x = 10 + index * 510
            canvas.paste(panel.convert("RGB"), (x, 30))
            draw.text((x + 8, 34), side, fill="#c00000", font=font(26))
            relative = f"previews/blind/pair_{emotion}.png"
            mapping_rows.append({
                "emotion": emotion,
                "side": side,
                "route": route,
                "file": relative,
                "source_sprite": ROUTES[route].format(emotion=emotion),
            })
            score_rows.append({
                "item_id": f"W11-{emotion}-{side}",
                "emotion": emotion,
                "side": side,
                "image": relative,
                "score_0_100": "",
                "severe_defects": "",
                "pass_fail": "",
                "reviewer_notes": "",
            })
        canvas.save(BLIND / f"pair_{emotion}.png")

    with (LOGS / "blind_mapping.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["emotion", "side", "route", "file", "source_sprite"])
        writer.writeheader()
        writer.writerows(mapping_rows)
    with (REPO / "blind_scores.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["item_id", "emotion", "side", "image", "score_0_100", "severe_defects", "pass_fail", "reviewer_notes"],
        )
        writer.writeheader()
        writer.writerows(score_rows)
    print(json.dumps({"pairs": len(EMOTIONS), "rows": len(score_rows), "mapping": str(LOGS / "blind_mapping.csv")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
