#!/usr/bin/env python
"""Finalize backgrounds: upscale raw AI output to 1920x1080 webp, optional night grade."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance

def finalize(src, dst, size=(1920, 1080), night_grade=False, grade=None):
    im = Image.open(src).convert("RGB")
    if night_grade:
        arr = np.array(im, dtype=np.float32)
        # default night grade: darken and cool
        mul = grade or (0.55, 0.60, 0.78)
        arr = arr * np.array(mul, dtype=np.float32)[None, None, :]
        # lift warm lamp highlights slightly to keep interior glow
        arr = np.clip(arr, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), "RGB")
        im = ImageEnhance.Contrast(im).enhance(1.05)
    im = im.resize(tuple(size), Image.Resampling.LANCZOS)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "WEBP", quality=92, method=6)
    return {"src": src, "dst": dst, "size": list(im.size), "format": "webp"}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True)
    p.add_argument("--dst", required=True)
    p.add_argument("--night", action="store_true")
    p.add_argument("--log")
    a = p.parse_args()
    r = finalize(a.src, a.dst, night_grade=a.night)
    print(json.dumps(r, ensure_ascii=False))
    if a.log:
        Path(a.log).write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
