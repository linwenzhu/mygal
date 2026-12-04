"""W11.2/W11.3 export + consistency metrics for the A / C expression sets.

Shared alpha: one u2net matte computed from the fixed neutral base and reused for
every expression, so the transparent boundary is pixel identical across sprites.
RGBA export: 640x960 master -> LANCZOS 500x760, bottom-center anchored inside the
character bounds (the 500x760 canvas is filled by the resized 640x960 frame, so the
alpha bbox bottom is the last row and the horizontal center is the canvas center).

Metrics are computed in the fixed 640x960 base coordinate system against the mask
defined by build_masks.py. Transparent pixels are excluded from RGB statistics;
alpha is tested separately.
"""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
BASE_RAW = Path(r"F:\MyGal-AI\work\s0-assets\raw\B_neutral_final.png")
U2NET = Path(r"F:\MyGal-AI\models\u2net.onnx")
REUSED_A = {
    "neutral": Path(r"F:\MyGal-AI\work\s0-assets\raw\B_neutral_final.png"),
    "smile": Path(r"F:\MyGal-AI\work\s0-assets\raw\B_smile_final.png"),
}
EXPRESSION_ORDER = ["natural", "smile", "laugh", "angry", "sad", "surprised"]
C_CROP = (200, 80, 456, 336)

_sess = None


def alpha_matte():
    """u2net alpha for the fixed base, identical to the earlier S0 remove_bg step."""
    global _sess
    import onnxruntime as ort

    if _sess is None:
        options = ort.SessionOptions()
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        _sess = ort.InferenceSession(str(U2NET), options, providers=["CPUExecutionProvider"])

    image = Image.open(BASE_RAW).convert("RGB")
    small = image.resize((320, 320), Image.Resampling.BILINEAR)
    arr = np.array(small, dtype=np.float32)
    arr = arr / max(arr.max(), 1.0)
    arr = (arr - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array(
        [0.229, 0.224, 0.225], dtype=np.float32
    )
    arr = arr.transpose(2, 0, 1)[None, ...]
    name = _sess.get_inputs()[0].name
    mask = _sess.run(None, {name: arr})[0][0][0]
    mask = (mask - mask.min()) / (mask.max() - mask.min() + 1e-8)
    values = np.clip((mask - 0.15) / (0.85 - 0.15), 0, 1)
    alpha = Image.fromarray((values * 255).astype(np.uint8), "L").resize(
        image.size, Image.Resampling.BILINEAR
    ).filter(ImageFilter.GaussianBlur(2))
    return np.array(alpha)


def load_rgb(path):
    return np.array(Image.open(path).convert("RGB"))


def composite_crop(base_rgb, crop_rgb, feather):
    """Paste the generated crop back into the fixed base using the fixed feather mask."""
    edited = base_rgb.copy()
    x0, y0, x1, y1 = C_CROP
    crop = Image.fromarray(crop_rgb).resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
    edited[y0:y1, x0:x1] = np.array(crop)
    f = feather.astype(np.float32) / 255.0
    blended = base_rgb.astype(np.float32) * (1.0 - f[..., None]) + edited.astype(np.float32) * f[..., None]
    blended = np.clip(blended, 0, 255)
    out = blended.astype(np.uint8)
    out[feather == 0] = base_rgb[feather == 0]
    return out


def export_500(rgb640, alpha640):
    rgba = np.dstack([rgb640, alpha640]).astype(np.uint8)
    image = Image.fromarray(rgba, "RGBA").resize((500, 760), Image.Resampling.LANCZOS)
    return image


def bbox_anchor(alpha):
    a = alpha > 0
    ys, xs = np.nonzero(a)
    if not len(xs):
        return None
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    return {
        "alpha_bbox_xyxy": [x0, y0, x1, y1],
        "bbox_bottom": y1,
        "bbox_horizontal_center": (x0 + x1) / 2.0,
        "bbox_width": x1 - x0 + 1,
        "bbox_height": y1 - y0 + 1,
    }


def metrics(base_rgb, base_alpha, rgb, alpha, mask_raw, mask_feather):
    visible = base_alpha > 0
    diff = np.abs(rgb.astype(np.int16) - base_rgb.astype(np.int16))
    changed_any = diff.max(axis=2) > 0
    outside_raw = ~mask_raw & visible
    outside_feather = (mask_feather == 0) & visible
    inside_raw = mask_raw & visible
    result = {
        "visible_pixels": int(visible.sum()),
        "mask_coverage_raw": round(float(mask_raw.sum()) / mask_raw.size, 6),
        "mask_coverage_feathered": round(float((mask_feather > 0).sum()) / mask_feather.size, 6),
        "changed_px_outside_raw_mask": int((changed_any & ~mask_raw).sum()),
        "rgb_change_ratio_outside_raw_mask_pct": round(
            100.0 * (changed_any & outside_raw).sum() / max(int(outside_raw.sum()), 1), 4
        ),
        "mae_outside_raw_mask": round(float(diff[outside_raw].mean()), 4),
        "changed_px_outside_feathered_mask": int((changed_any & (mask_feather == 0)).sum()),
        "rgb_change_ratio_outside_feathered_mask_pct": round(
            100.0 * (changed_any & outside_feather).sum() / max(int(outside_feather.sum()), 1), 4
        ),
        "mae_outside_feathered_mask": round(float(diff[outside_feather].mean()), 4),
        "changed_ratio_inside_raw_mask_pct": round(
            100.0 * (changed_any & inside_raw).sum() / max(int(inside_raw.sum()), 1), 4
        ),
        "mae_inside_raw_mask": round(float(diff[inside_raw].mean()), 4),
        "alpha_diff_pixels": int((alpha != base_alpha).sum()),
    }
    base_anchor = bbox_anchor(base_alpha)
    anchor = bbox_anchor(alpha)
    result["base_anchor"] = base_anchor
    result["anchor"] = anchor
    result["bbox_offset_xyxy"] = [
        anchor["alpha_bbox_xyxy"][i] - base_anchor["alpha_bbox_xyxy"][i] for i in range(4)
    ]
    result["bottom_anchor_offset_px"] = anchor["bbox_bottom"] - base_anchor["bbox_bottom"]
    result["horizontal_center_offset_px"] = round(
        anchor["bbox_horizontal_center"] - base_anchor["bbox_horizontal_center"], 2
    )
    return result


def export_500_metrics(image, base_export, base_export_anchor):
    alpha = np.array(image.getchannel("A"))
    anchor = bbox_anchor(alpha)
    return {
        "export_bbox_xyxy": anchor["alpha_bbox_xyxy"],
        "export_bottom_anchor_offset_px": anchor["bbox_bottom"] - base_export_anchor["bbox_bottom"],
        "export_horizontal_center_offset_px": round(
            anchor["bbox_horizontal_center"] - base_export_anchor["bbox_horizontal_center"], 2
        ),
        "export_alpha_diff_pixels_vs_base": int(
            (alpha != np.array(base_export.getchannel("A"))).sum()
        ),
    }


def colormap(values):
    v = np.clip(values, 0, 1)
    red = np.clip(1.5 - np.abs(4 * v - 3), 0, 1)
    green = np.clip(1.5 - np.abs(4 * v - 2), 0, 1)
    blue = np.clip(1.5 - np.abs(4 * v - 1), 0, 1)
    return (np.dstack([red, green, blue]) * 255).astype(np.uint8)


def font(size):
    from PIL import ImageFont

    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_previews(c_masters, a_masters, base_rgb, base_alpha, mask_raw, mask_feather, alpha):
    previews = REPO / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    (WORK / "previews").mkdir(parents=True, exist_ok=True)
    labels = {
        "natural": "natural", "smile": "smile", "laugh": "laugh",
        "angry": "angry", "sad": "sad", "surprised": "surprised",
    }
    # Full-body comparison sheet: A row, C row
    tw, th = 250, 380
    sheet = Image.new("RGB", (tw * 6, th * 2 + 60), "#e8e8ef")
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), "A: same-seed txt2img (full redraw)", fill="black", font=font(16))
    draw.text((8, th + 32), "C: fixed base + masked inpaint", fill="black", font=font(16))
    for index, emotion in enumerate(EXPRESSION_ORDER):
        for row, masters in ((0, a_masters), (1, c_masters)):
            image = export_500(masters[emotion][0], masters[emotion][1]).convert("RGBA")
            thumb = Image.new("RGBA", (tw, th), (232, 232, 239, 255))
            sprite = image.resize((tw, th), Image.Resampling.LANCZOS)
            thumb.alpha_composite(sprite)
            sheet.paste(thumb.convert("RGB"), (tw * index, 28 + row * th))
            draw.text((tw * index + 6, 28 + row * th + 4), labels[emotion], fill="#333333", font=font(13))
    sheet.save(previews / "fullbody_A_vs_C.png")
    sheet.save(WORK / "previews" / "fullbody_A_vs_C.png")

    # Face zoom: 3x on the mask region with generous context
    crop_box = (220, 90, 430, 300)
    scale = 2
    cw, ch = (crop_box[2] - crop_box[0]) * scale, (crop_box[3] - crop_box[1]) * scale
    face = Image.new("RGB", (cw * 6, ch * 2 + 60), "#e8e8ef")
    fdraw = ImageDraw.Draw(face)
    fdraw.text((8, 8), "A: same-seed txt2img - face zoom 2x", fill="black", font=font(16))
    fdraw.text((8, ch + 32), "C: masked inpaint - face zoom 2x", fill="black", font=font(16))
    for index, emotion in enumerate(EXPRESSION_ORDER):
        for row, masters in ((0, a_masters), (1, c_masters)):
            rgb = masters[emotion][0]
            patch = Image.fromarray(rgb).crop(crop_box).resize((cw, ch), Image.Resampling.LANCZOS)
            face.paste(patch, (cw * index, 28 + row * ch))
            fdraw.text((cw * index + 6, 28 + row * ch + 4), labels[emotion], fill="#333333", font=font(13))
    face.save(previews / "face_zoom_A_vs_C.png")
    face.save(WORK / "previews" / "face_zoom_A_vs_C.png")

    # Difference heatmaps vs the fixed base (visible pixels only)
    for route, masters in (("A", a_masters), ("C", c_masters)):
        heat = Image.new("RGB", (cw * 6, ch + 30), "#e8e8ef")
        hdraw = ImageDraw.Draw(heat)
        hdraw.text((8, 6), f"{route}: abs RGB diff vs base (face zoom, red = change)", fill="black", font=font(14))
        for index, emotion in enumerate(EXPRESSION_ORDER):
            rgb = masters[emotion][0]
            diff = np.abs(rgb.astype(np.int16) - base_rgb.astype(np.int16)).max(axis=2)
            visible = base_alpha > 0
            diff = np.where(visible, diff, 0)
            heat_img = Image.fromarray(colormap(diff / 64.0)).crop(crop_box).resize(
                (cw, ch), Image.Resampling.NEAREST
            )
            heat.paste(heat_img, (cw * index, 28))
            hdraw.text((cw * index + 6, 30), labels[emotion], fill="white", font=font(12))
        heat.save(previews / f"diff_heatmap_{route}.png")
        heat.save(WORK / "previews" / f"diff_heatmap_{route}.png")

    # Mask visualization on the base (full body + face zoom)
    for route, masters in (("A", a_masters), ("C", c_masters)):
        for emotion in ("smile", "angry"):
            rgb = masters[emotion][0]
            overlay = rgb.copy()
            overlay[mask_raw] = (
                0.5 * overlay[mask_raw].astype(np.float32) + 0.5 * np.array([255, 60, 60])
            ).astype(np.uint8)
            Image.fromarray(overlay).crop(crop_box).resize((cw, ch), Image.Resampling.LANCZOS).save(
                WORK / "previews" / f"mask_zone_{route}_{emotion}.png"
            )

    # Quick-switch GIFs (500x760 final sprites on a flat VN-like background)
    for route, masters, name in (
        ("A", a_masters, "switch_A_same_seed.gif"),
        ("C", c_masters, "switch_C_inpaint.gif"),
    ):
        frames = []
        for emotion in EXPRESSION_ORDER:
            sprite = export_500(masters[emotion][0], masters[emotion][1])
            background = Image.new("RGBA", (500, 760), (238, 238, 244, 255))
            background.alpha_composite(sprite)
            draw_frame = ImageDraw.Draw(background)
            draw_frame.text((12, 12), f"{route} {emotion}", fill="#555555", font=font(18))
            frames.append(background.convert("RGB"))
        frames[0].save(
            previews / name,
            save_all=True,
            append_images=frames[1:],
            duration=700,
            loop=0,
            optimize=False,
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-metrics", action="store_true")
    args = parser.parse_args()
    for subdir in ("base", "A_same_seed", "C_inpaint", "masks", "workflows", "logs", "previews"):
        (REPO / subdir).mkdir(parents=True, exist_ok=True)

    base_rgb = load_rgb(BASE_RAW)
    alpha = alpha_matte()
    mask_raw = np.array(Image.open(WORK / "masks" / "face_mask_raw.png").convert("L")) > 0
    mask_feather = np.array(Image.open(WORK / "masks" / "face_mask_feather.png").convert("L"))

    # base deliverables
    base_export = export_500(base_rgb, alpha)
    base_export.save(REPO / "base" / "B_neutral_500x760.png")
    (REPO / "base" / "raw640").mkdir(parents=True, exist_ok=True)
    Image.fromarray(base_rgb).save(REPO / "base" / "raw640" / "B_neutral_640x960.png")
    np.dstack([base_rgb, alpha]).astype(np.uint8)
    Image.fromarray(np.dstack([base_rgb, alpha]).astype(np.uint8), "RGBA").save(
        REPO / "base" / "B_neutral_640x960_rgba.png"
    )
    base_anchor_640 = bbox_anchor(alpha)
    base_anchor_500 = bbox_anchor(np.array(base_export.getchannel("A")))

    rows = []
    a_masters = {}
    c_masters = {}
    for emotion in EXPRESSION_ORDER:
        route_a_source = RAW / f"A_{emotion}_final.png"
        if emotion == "natural":
            rgb_a = base_rgb.copy()
            source_a = "reused existing neutral render (B_neutral_final.png)"
        elif emotion == "smile":
            rgb_a = load_rgb(REUSED_A["smile"])
            source_a = "reused existing smile render (B_smile_final.png)"
        else:
            rgb_a = load_rgb(route_a_source)
            source_a = str(route_a_source)
        a_masters[emotion] = (rgb_a, alpha)
        image_a = export_500(rgb_a, alpha)
        image_a.save(REPO / "A_same_seed" / f"A_{emotion}.png")
        (REPO / "A_same_seed" / "raw640").mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgb_a).save(REPO / "A_same_seed" / "raw640" / f"A_{emotion}_640x960.png")
        metrics_a = metrics(base_rgb, alpha, rgb_a, alpha, mask_raw, mask_feather)
        metrics_a.update(export_500_metrics(image_a, base_export, base_anchor_500))
        rows.append({
            "route": "A_same_seed",
            "emotion": emotion,
            "file": f"A_same_seed/A_{emotion}.png",
            "resolution": "500x760",
            "source_raw": source_a,
            **metrics_a,
        })

        if emotion == "natural":
            rgb_c = base_rgb.copy()
            source_c = "fixed base (no generation)"
        else:
            crop = load_rgb(RAW / f"C_{emotion}_crop.png")
            rgb_c = composite_crop(base_rgb, crop, mask_feather)
            source_c = f"C crop inpaint raw {RAW / f'C_{emotion}_crop.png'}"
        c_masters[emotion] = (rgb_c, alpha)
        image_c = export_500(rgb_c, alpha)
        image_c.save(REPO / "C_inpaint" / f"C_{emotion}.png")
        (REPO / "C_inpaint" / "raw640").mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.dstack([rgb_c, alpha]).astype(np.uint8), "RGBA").save(
            REPO / "C_inpaint" / "raw640" / f"C_{emotion}_640x960_rgba.png"
        )
        metrics_c = metrics(base_rgb, alpha, rgb_c, alpha, mask_raw, mask_feather)
        metrics_c.update(export_500_metrics(image_c, base_export, base_anchor_500))
        rows.append({
            "route": "C_inpaint",
            "emotion": emotion,
            "file": f"C_inpaint/C_{emotion}.png",
            "resolution": "500x760",
            "source_raw": source_c,
            **metrics_c,
        })

    # raw ComfyUI crop outputs retained for audit
    (REPO / "C_inpaint" / "raw_comfy_crop").mkdir(parents=True, exist_ok=True)
    for emotion in EXPRESSION_ORDER:
        source = RAW / f"C_{emotion}_crop.png"
        if source.exists():
            (REPO / "C_inpaint" / "raw_comfy_crop" / f"C_{emotion}_crop256.png").write_bytes(source.read_bytes())

    build_previews(c_masters, a_masters, base_rgb, alpha, mask_raw, mask_feather, alpha)

    # metrics.csv
    columns = [
        "route", "emotion", "file", "resolution", "visible_pixels",
        "mask_coverage_raw", "mask_coverage_feathered",
        "rgb_change_ratio_outside_raw_mask_pct", "mae_outside_raw_mask",
        "rgb_change_ratio_outside_feathered_mask_pct", "mae_outside_feathered_mask",
        "changed_px_outside_feathered_mask",
        "changed_ratio_inside_raw_mask_pct", "mae_inside_raw_mask",
        "alpha_diff_pixels", "bbox_offset_xyxy", "bottom_anchor_offset_px",
        "horizontal_center_offset_px", "export_bbox_xyxy",
        "export_bottom_anchor_offset_px", "export_horizontal_center_offset_px",
        "export_alpha_diff_pixels_vs_base", "source_raw",
    ]
    import csv

    with (REPO / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out = dict(row)
            out["bbox_offset_xyxy"] = json.dumps(row["bbox_offset_xyxy"])
            out["export_bbox_xyxy"] = json.dumps(row["export_bbox_xyxy"])
            writer.writerow(out)
    (WORK / "logs" / "metrics_rows.json").write_text(
        json.dumps({"base_anchor_640": base_anchor_640, "base_anchor_500": base_anchor_500,
                    "base_export_bbox": base_export.getchannel("A").getbbox(), "rows": rows},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"rows": len(rows), "base_anchor_640": base_anchor_640,
                      "base_anchor_500": base_anchor_500, "metrics_csv": str(REPO / "metrics.csv")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
