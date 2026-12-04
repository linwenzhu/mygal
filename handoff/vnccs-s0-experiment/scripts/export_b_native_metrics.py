"""W11 native B export + consistency metrics.

Native VNCCS emotion sprites are 792x1408 RGBA (same canvas as the native
CharacterCreator base). They are exported to 500x760 RGBA bottom-center with
aspect ratio preserved (scale to 760 height, horizontally centered) and measured
against the fixed native base in the native 792x1408 coordinate system.

Evaluation masks (derived from the fixed base, never from the generated output):
  * raw face mask   - face bbox from the same face_yolov8m detector the native
                      pipeline uses (313.98,165.62,590.08,440.24 -> int rect)
  * edit mask       - same mask system as the C route: 12 px dilation + sigma 10
                      feather; "outside edit mask" numbers are directly comparable
                      in method to A/C, in B's own coordinate system
  * native detailer region - face bbox expanded by the native bbox_dilation=50
                      with noise_mask_feather=20, i.e. the configured native edit
                      neighbourhood (reported for localisation only)
"""
import csv
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
LOGS = WORK / "logs"
REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
CHAR = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\output\VNCCS\Characters\S0_TEST_B")
BESPOKE = REPO / "B_vnccs"
FINAL = RAW / "B_final"
NATIVE_FILES = {
    "natural": FINAL / "B_natural.png",
    "smile": FINAL / "B_smile.png",
    "laugh": FINAL / "B_laugh.png",
    "angry": FINAL / "B_angry.png",
    "sad": FINAL / "B_sad.png",
    "surprised": FINAL / "B_surprised.png",
}
EMOTIONS = ["natural", "smile", "laugh", "angry", "sad", "surprised"]
DILATE_C = 12
FEATHER_C = 10
DILATE_NATIVE = 50
FEATHER_NATIVE = 20
OUT_SIZE = (500, 760)


def font(size):
    for name in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/simhei.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def load_rgba(path):
    return np.array(Image.open(path).convert("RGBA"))


def rect_mask(size, rect, dilate=0, feather=0):
    width, height = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = rect
    draw.rectangle([x0 - dilate, y0 - dilate, x1 + dilate, y1 + dilate], fill=255)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return np.array(mask), mask


def bbox_anchor(alpha):
    ys, xs = np.nonzero(alpha > 0)
    if not len(xs):
        return None
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    return {
        "alpha_bbox_xyxy": [x0, y0, x1, y1],
        "bbox_bottom": y1,
        "bbox_horizontal_center": (x0 + x1) / 2.0,
    }


def resize_rgba_premultiplied(rgba, size):
    alpha = rgba[..., 3:4].astype(np.float32) / 255.0
    premultiplied = np.concatenate([rgba[..., :3].astype(np.float32) * alpha,
                                    rgba[..., 3:4].astype(np.float32)], axis=2)
    resized = np.array(Image.fromarray(np.clip(premultiplied, 0, 255).astype(np.uint8), "RGBA")
                       .resize(size, Image.Resampling.LANCZOS)).astype(np.float32)
    a = resized[..., 3:4] / 255.0
    rgb = np.where(a > 1e-6, resized[..., :3] / np.maximum(a, 1e-6), resized[..., :3])
    return np.dstack([np.clip(rgb, 0, 255), resized[..., 3]]).astype(np.uint8)


def export_500(sprites):
    out = {}
    width, height = OUT_SIZE
    for emotion, rgba in sprites.items():
        scale = height / rgba.shape[0]
        new_w = round(rgba.shape[1] * scale)
        resized = resize_rgba_premultiplied(rgba, (new_w, height))
        canvas = np.zeros((height, width, 4), dtype=np.uint8)
        x0 = (width - new_w) // 2
        canvas[:, x0:x0 + new_w] = resized
        out[emotion] = canvas
    return out


def metrics(base_rgba, sprite_rgba, face_rect, raw_mask, edit_mask, native_region):
    raw = raw_mask > 0
    native = native_region > 0
    base_rgb = base_rgba[..., :3].astype(np.int16)
    rgb = sprite_rgba[..., :3].astype(np.int16)
    base_alpha = base_rgba[..., 3]
    alpha = sprite_rgba[..., 3]
    diff = np.abs(rgb - base_rgb)
    changed = diff.max(axis=2) > 0
    visible = base_alpha > 0
    outside_raw = ~raw & visible
    outside_edit = (edit_mask == 0) & visible
    outside_native = ~native & visible
    ys, xs = np.nonzero(changed)
    observed_bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
    base_anchor = bbox_anchor(base_alpha)
    anchor = bbox_anchor(alpha)
    return {
        "visible_pixels": int(visible.sum()),
        "face_bbox_eval_xyxy": list(face_rect),
        "mask_coverage_raw": round(float(raw.sum()) / raw.size, 6),
        "mask_coverage_feathered": round(float((edit_mask > 0).sum()) / edit_mask.size, 6),
        "changed_px_outside_raw_mask": int((changed & ~raw).sum()),
        "rgb_change_ratio_outside_raw_mask_pct": round(
            100.0 * (changed & outside_raw).sum() / max(int(outside_raw.sum()), 1), 4),
        "mae_outside_raw_mask": round(float(diff[outside_raw].mean()), 4),
        "changed_px_outside_feathered_mask": int((changed & (edit_mask == 0)).sum()),
        "rgb_change_ratio_outside_feathered_mask_pct": round(
            100.0 * (changed & outside_edit).sum() / max(int(outside_edit.sum()), 1), 4),
        "mae_outside_feathered_mask": round(float(diff[outside_edit].mean()), 4),
        "changed_ratio_inside_raw_mask_pct": round(
            100.0 * (changed & raw & visible).sum() / max(int((raw & visible).sum()), 1), 4),
        "mae_inside_raw_mask": round(float(diff[raw & visible].mean()), 4),
        "alpha_diff_pixels": int((alpha != base_alpha).sum()),
        "bbox_offset_xyxy": [anchor["alpha_bbox_xyxy"][i] - base_anchor["alpha_bbox_xyxy"][i] for i in range(4)],
        "bottom_anchor_offset_px": anchor["bbox_bottom"] - base_anchor["bbox_bottom"],
        "horizontal_center_offset_px": round(anchor["bbox_horizontal_center"] - base_anchor["bbox_horizontal_center"], 2),
        "observed_changed_bbox_xyxy": observed_bbox,
        "changed_pixels_total": int(changed.sum()),
        "rgb_change_ratio_outside_native_edit_region_pct": round(
            100.0 * (changed & outside_native).sum() / max(int(outside_native.sum()), 1), 4),
        "mae_outside_native_edit_region": round(float(diff[outside_native].mean()), 4),
        "native_edit_region_coverage": round(float(native.sum()) / native.size, 6),
    }


def export_metrics(base_export, sprite_export):
    base_alpha = base_export[..., 3]
    alpha = sprite_export[..., 3]
    base_anchor = bbox_anchor(base_alpha)
    anchor = bbox_anchor(alpha)
    return {
        "export_bbox_xyxy": anchor["alpha_bbox_xyxy"],
        "export_bottom_anchor_offset_px": anchor["bbox_bottom"] - base_anchor["bbox_bottom"],
        "export_horizontal_center_offset_px": round(anchor["bbox_horizontal_center"] - base_anchor["bbox_horizontal_center"], 2),
        "export_alpha_diff_pixels_vs_base": int((alpha != base_alpha).sum()),
    }


def build_previews(sprites_native, exports, base_rgba, face_rect, raw_mask, edit_mask):
    previews = REPO / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    # full body B sheet (500x760 exports)
    tw, th = 250, 380
    sheet = Image.new("RGB", (tw * 6, th + 40), "#e8e8ef")
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 8), "B native VNCCS: fixed 792x1408 base + EmotionalGenerator/FaceDetailer - exported 500x760",
              fill="black", font=font(14))
    for index, emotion in enumerate(EMOTIONS):
        panel = Image.new("RGBA", (tw, th), (236, 236, 242, 255))
        sprite = Image.fromarray(exports[emotion], "RGBA").resize((tw, th), Image.Resampling.LANCZOS)
        panel.alpha_composite(sprite)
        sheet.paste(panel.convert("RGB"), (tw * index, 30))
        draw.text((tw * index + 6, 32), emotion, fill="#333333", font=font(13))
    sheet.save(previews / "B_native_fullbody.png")

    # face zoom: crop around detector face box
    x0, y0, x1, y1 = face_rect
    pad_x, pad_y = 70, 60
    crop = (max(0, x0 - pad_x), max(0, y0 - pad_y), min(792, x1 + pad_x), min(1408, y1 + pad_y))
    cw, ch = crop[2] - crop[0], crop[3] - crop[1]
    face_sheet = Image.new("RGB", (cw * 6, ch + 40), "#e8e8ef")
    fdraw = ImageDraw.Draw(face_sheet)
    fdraw.text((8, 8), "B native VNCCS face zoom (evaluation face bbox in native coordinates)",
               fill="black", font=font(14))
    for index, emotion in enumerate(EMOTIONS):
        rgba = sprites_native[emotion]
        panel = Image.new("RGBA", (rgba.shape[1], rgba.shape[0]), (236, 236, 242, 255))
        panel.alpha_composite(Image.fromarray(rgba, "RGBA"))
        face_sheet.paste(panel.convert("RGB").crop(crop), (cw * index, 30))
        fdraw.text((cw * index + 6, 32), emotion, fill="#333333", font=font(13))
    face_sheet.save(previews / "B_native_face_zoom.png")

    # diff heatmap vs native base
    def colormap(values):
        v = np.clip(values, 0, 1)
        red = np.clip(1.5 - np.abs(4 * v - 3), 0, 1)
        green = np.clip(1.5 - np.abs(4 * v - 2), 0, 1)
        blue = np.clip(1.5 - np.abs(4 * v - 1), 0, 1)
        return (np.dstack([red, green, blue]) * 255).astype(np.uint8)

    heat = Image.new("RGB", (cw * 6, ch + 40), "#e8e8ef")
    hdraw = ImageDraw.Draw(heat)
    hdraw.text((8, 8), "B native diff heatmap vs native base (red = change, face crop)",
               fill="black", font=font(14))
    base_rgb = base_rgba[..., :3].astype(np.int16)
    for index, emotion in enumerate(EMOTIONS):
        rgb = sprites_native[emotion][..., :3].astype(np.int16)
        diff = np.abs(rgb - base_rgb).max(axis=2).astype(np.float32)
        heat_img = Image.fromarray(colormap(diff / 64.0)).crop(crop)
        heat.paste(heat_img, (cw * index, 30))
        hdraw.text((cw * index + 6, 32), emotion, fill="white", font=font(12))
    heat.save(previews / "B_native_diff_heatmap.png")

    # switch GIF
    frames = []
    for emotion in EMOTIONS:
        panel = Image.new("RGBA", OUT_SIZE, (238, 238, 244, 255))
        panel.alpha_composite(Image.fromarray(exports[emotion], "RGBA"))
        draw_frame = ImageDraw.Draw(panel)
        draw_frame.text((12, 12), f"B native {emotion}", fill="#555555", font=font(18))
        frames.append(panel.convert("RGB"))
    frames[0].save(previews / "switch_B_native.gif", save_all=True, append_images=frames[1:],
                   duration=700, loop=0, optimize=False)

    # A/B/C overview (A and C from existing exports, B native)
    rows = [("A same-seed txt2img", "A_same_seed/A_{}.png"),
            ("B native VNCCS", "B_vnccs/sprites_500x760/B_{}.png"),
            ("C masked inpaint", "C_inpaint/C_{}.png")]
    tw2, th2 = 160, 243
    sheet2 = Image.new("RGB", (tw2 * 6, th2 * 3 + 60), "#e8e8ef")
    d2 = ImageDraw.Draw(sheet2)
    for row, (label, template) in enumerate(rows):
        d2.text((8, 8 + row * (th2 + 18)), label, fill="black", font=font(13))
        for index, emotion in enumerate(EMOTIONS):
            path = REPO / template.format(emotion)
            if not path.exists():
                continue
            img = Image.open(path).convert("RGBA").resize((tw2, th2), Image.Resampling.LANCZOS)
            panel = Image.new("RGBA", (tw2, th2), (236, 236, 242, 255))
            panel.alpha_composite(img)
            sheet2.paste(panel.convert("RGB"), (tw2 * index, 25 + row * (th2 + 18)))
    sheet2.save(previews / "B_native_ABC_overview.png")
    return {"fullbody": str(previews / "B_native_fullbody.png"),
            "face_zoom": str(previews / "B_native_face_zoom.png"),
            "diff": str(previews / "B_native_diff_heatmap.png"),
            "gif": str(previews / "switch_B_native.gif"),
            "overview": str(previews / "B_native_ABC_overview.png")}


def build_blind_ab():
    blind = REPO / "previews" / "blind_native"
    blind.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261205)
    mapping_rows = []
    score_rows = []
    for emotion in EMOTIONS:
        sides = ["A", "B"]
        rng.shuffle(sides)
        canvas = Image.new("RGB", (500 * 2 + 30, 800), "#ececf2")
        draw = ImageDraw.Draw(canvas)
        draw.text((10, 8), f"blind pair: {emotion} - native VNCCS (B) vs same-seed txt2img (A) - score each side 0-100",
                  fill="black", font=font(15))
        for index, route in enumerate(sides):
            panel = Image.new("RGBA", (500, 760), (236, 236, 242, 255))
            if route == "A":
                path = REPO / "A_same_seed" / f"A_{emotion}.png"
            else:
                path = REPO / "B_vnccs" / "sprites_500x760" / f"B_{emotion}.png"
            panel.alpha_composite(Image.open(path).convert("RGBA"))
            x = 10 + index * 510
            canvas.paste(panel.convert("RGB"), (x, 30))
            draw.text((x + 8, 34), f"S{index + 1}", fill="#c00000", font=font(26))
            mapping_rows.append({"set": "native_AB", "emotion": emotion, "side": f"S{index + 1}",
                                 "route": route, "file": f"previews/blind_native/pair_{emotion}.png",
                                 "source_sprite": path.relative_to(REPO).as_posix()})
            score_rows.append({"item_id": f"W11N-{emotion}-S{index + 1}", "emotion": emotion,
                               "side": f"S{index + 1}", "image": f"previews/blind_native/pair_{emotion}.png",
                               "score_0_100": "", "severe_defects": "", "pass_fail": "", "reviewer_notes": ""})
        canvas.save(blind / f"pair_{emotion}.png")
    # rewrite blind_scores.csv and blind_mapping.csv, replacing any previous native_AB rows
    scores_path = REPO / "blind_scores.csv"
    score_fields = ["item_id", "emotion", "side", "image", "score_0_100", "severe_defects", "pass_fail", "reviewer_notes"]
    kept_scores = []
    if scores_path.exists():
        with scores_path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            kept_scores = [row for row in reader if not str(row.get("item_id", "")).startswith("W11N-")]
    with scores_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=score_fields)
        writer.writeheader()
        writer.writerows(kept_scores)
        writer.writerows(score_rows)
    mapping_path = REPO / "logs" / "blind_mapping.csv"
    mapping_fields = ["emotion", "side", "route", "file", "source_sprite", "set"]
    kept_mapping = []
    if mapping_path.exists():
        with mapping_path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            kept_mapping = [row for row in reader if row.get("set") != "native_AB"]
    with mapping_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=mapping_fields, extrasaction="ignore")
        writer.writeheader()
        for row in kept_mapping:
            row.setdefault("set", "A_vs_C")
        writer.writerows(kept_mapping)
        writer.writerows(mapping_rows)
    return {"pairs": 6, "rows": len(score_rows), "total_rows": len(kept_scores) + len(score_rows)}


def main():
    face = json.loads((LOGS / "B_native_face_bbox.json").read_text(encoding="utf-8"))
    x0, y0, x1, y1 = face["primary_face_bbox_xyxy"]
    face_rect = (round(x0), round(y0), round(x1), round(y1))
    base_rgba = load_rgba(NATIVE_FILES["natural"])
    size = (base_rgba.shape[1], base_rgba.shape[0])
    raw_mask, _ = rect_mask(size, face_rect, 0, 0)
    edit_mask, _ = rect_mask(size, face_rect, DILATE_C, FEATHER_C)
    native_region, _ = rect_mask(size, face_rect, DILATE_NATIVE, FEATHER_NATIVE)

    sprites = {emotion: load_rgba(path) for emotion, path in NATIVE_FILES.items()}
    exports = export_500(sprites)
    base_export = exports["natural"]

    for sub in ("B_vnccs/sprites_500x760", "B_vnccs/raw792", "B_vnccs/faces", "B_vnccs/native_stages"):
        (REPO / sub).mkdir(parents=True, exist_ok=True)
    for emotion, rgba in sprites.items():
        Image.fromarray(rgba, "RGBA").save(REPO / "B_vnccs" / "raw792" / f"B_{emotion}_792x1408_rgba.png")
        Image.fromarray(exports[emotion], "RGBA").save(REPO / "B_vnccs" / "sprites_500x760" / f"B_{emotion}.png")

    # native intermediate stages and face crops
    faces = {"smile": "face_smile_0001.png", "laugh": "face_laughing_0001.png",
             "angry": "face_angry_0001.png", "sad": "face_sad_0001.png", "surprised": "face_surprised_0001.png"}
    for emotion, name in faces.items():
        src = CHAR / "Faces" / "Casual" / ("laughing" if emotion == "laugh" else emotion) / name
        if src.exists():
            (REPO / "B_vnccs" / "faces" / f"B_{emotion}_face.png").write_bytes(src.read_bytes())
    stages = {"smile": "emotion_0001_bg_remove_01.png", "laugh": "emotion_0002_bg_remove_01.png",
              "angry": "emotion_0003_bg_remove_01.png", "sad": "emotion_0004_bg_remove_01.png",
              "surprised": None}
    for emotion, name in stages.items():
        if not name:
            continue
        src = CHAR / "cache" / "poses" / "405" / name
        if src.exists():
            (REPO / "B_vnccs" / "native_stages" / f"B_{emotion}_bg_remove.png").write_bytes(src.read_bytes())

    rows = []
    for emotion in EMOTIONS:
        native_metrics = metrics(base_rgba, sprites[emotion], face_rect, raw_mask, edit_mask, native_region)
        native_metrics.update(export_metrics(base_export, exports[emotion]))
        rows.append({
            "route": "B_vnccs",
            "emotion": emotion,
            "file": f"B_vnccs/sprites_500x760/B_{emotion}.png",
            "resolution": "500x760",
            "source_raw": f"B_vnccs/raw792/B_{emotion}_792x1408_rgba.png",
            **native_metrics,
        })

    # append B rows to metrics.csv, keeping the existing A/C rows untouched
    metrics_path = REPO / "metrics.csv"
    with metrics_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        existing_rows = [row for row in reader if row.get("route") != "B_vnccs"]
        existing_fields = reader.fieldnames
    extra_fields = ["coordinate_system", "base_image", "face_bbox_eval_xyxy",
                    "observed_changed_bbox_xyxy", "changed_pixels_total",
                    "rgb_change_ratio_outside_native_edit_region_pct",
                    "mae_outside_native_edit_region", "native_edit_region_coverage",
                    "changed_px_outside_raw_mask"]
    fields = existing_fields + [field for field in extra_fields if field not in existing_fields]
    for row in existing_rows:
        row.setdefault("coordinate_system", "640x960 base")
        row.setdefault("base_image", "base/raw640/B_neutral_640x960.png")
    for row in rows:
        row["coordinate_system"] = "792x1408 native base"
        row["base_image"] = "B_vnccs/raw792/B_natural_792x1408_rgba.png"
    with metrics_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(existing_rows)
        writer.writerows(rows)

    previews = build_previews(sprites, exports, base_rgba, face_rect, raw_mask, edit_mask)
    blind = build_blind_ab()

    summary = {
        "face_bbox_eval": list(face_rect),
        "mask_coverage_raw": round(float((raw_mask > 0).sum()) / raw_mask.size, 6),
        "mask_coverage_feathered": round(float((edit_mask > 0).sum()) / edit_mask.size, 6),
        "native_edit_region_coverage": round(float((native_region > 0).sum()) / native_region.size, 6),
        "base_anchor": bbox_anchor(base_rgba[..., 3]),
        "exports": {emotion: export_metrics(base_export, exports[emotion]) for emotion in EMOTIONS},
        "metrics_rows": rows,
        "previews": previews,
        "blind_AB": blind,
    }
    (LOGS / "B_native_metrics.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: summary[key] for key in ("face_bbox_eval", "mask_coverage_raw",
                                                   "mask_coverage_feathered", "native_edit_region_coverage",
                                                   "base_anchor", "previews", "blind_AB")},
                     ensure_ascii=False, indent=2))
    for row in rows:
        print(row["emotion"],
              "out_raw%", row["rgb_change_ratio_outside_raw_mask_pct"],
              "out_edit%", row["rgb_change_ratio_outside_feathered_mask_pct"],
              "out_native_region%", row["rgb_change_ratio_outside_native_edit_region_pct"],
              "MAE_edit", row["mae_outside_feathered_mask"],
              "alpha_diff", row["alpha_diff_pixels"],
              "bbox_off", row["bbox_offset_xyxy"],
              "bottom", row["bottom_anchor_offset_px"],
              "changed_bbox", row["observed_changed_bbox_xyxy"])


if __name__ == "__main__":
    main()
