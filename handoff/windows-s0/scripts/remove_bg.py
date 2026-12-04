#!/usr/bin/env python
"""Background removal with u2net ONNX + resize to target sprite size.

Usage: remove_bg.py --src RAW.png --dst OUT.png [--size W H] [--alpha-src BASE.png] [--feather 2]
If --alpha-src is given, its alpha mask (computed with the same u2net) is reused, so
expression variants share the exact same transparent boundary.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import onnxruntime as ort

MODEL = Path(r"F:\MyGal-AI\models\u2net.onnx")

def load_session():
    so = ort.SessionOptions()
    so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(str(MODEL), so, providers=["CPUExecutionProvider"])

def normalize(im):
    arr = np.array(im.convert("RGB"), dtype=np.float32)
    arr = arr / max(arr.max(), 1.0)
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    arr = arr.transpose(2, 0, 1)[None, ...]
    return arr

def predict_mask(sess, pil_img, size=320):
    small = pil_img.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    inp = normalize(small)
    name = sess.get_inputs()[0].name
    out = sess.run(None, {name: inp})[0]
    m = out[0][0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-8)
    return m

def alpha_from_mask(mask, target_size, feather=2, lo=0.15, hi=0.85):
    a = np.clip((mask - lo) / (hi - lo), 0, 1)
    a = (a * 255).astype(np.uint8)
    im = Image.fromarray(a, "L").resize(target_size, Image.Resampling.BILINEAR)
    if feather > 0:
        im = im.filter(ImageFilter.GaussianBlur(feather))
    return np.array(im)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True)
    p.add_argument("--dst", required=True)
    p.add_argument("--size", nargs=2, type=int, default=[500, 760])
    p.add_argument("--alpha-src")
    p.add_argument("--feather", type=int, default=2)
    p.add_argument("--log")
    a = p.parse_args()
    sess = load_session()
    src = Image.open(a.src).convert("RGB")
    if a.alpha_src:
        base = Image.open(a.alpha_src).convert("RGB")
        base_alpha = alpha_from_mask(predict_mask(sess, base), base.size, a.feather)
        # resize base alpha to source size (should match)
        alpha = np.array(Image.fromarray(base_alpha, "L").resize(src.size, Image.Resampling.BILINEAR))
    else:
        alpha = alpha_from_mask(predict_mask(sess, src), src.size, a.feather)
    rgba = np.dstack([np.array(src), alpha]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA").resize(tuple(a.size), Image.Resampling.LANCZOS)
    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.dst)
    arr = np.array(im)
    res = {"src": a.src, "dst": a.dst, "size": list(im.size), "alpha_bbox": im.getchannel("A").getbbox(),
           "transparent_frac": float((arr[:, :, 3] == 0).mean()),
           "solid_frac": float((arr[:, :, 3] == 255).mean())}
    print(json.dumps(res, ensure_ascii=False))
    if a.log:
        Path(a.log).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
