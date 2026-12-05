"""W14 metrics v2: frozen detailer-region mask, aligned exports (bottom/center <=2px), pose consistency."""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

W = Path(r"F:\MyGal-AI\work\w14-experiment")
EX = W / "export"
OUT = W / "metrics"
OUT.mkdir(parents=True, exist_ok=True)
NEUTRAL = EX / "W14_B_NEUTRAL_500x760.png"
SMILE = EX / "W14_B_SMILE_500x760.png"
ANGRY = EX / "W14_B_ANGRY_500x760.png"
POSE = EX / "W14_B_POSE_HIP_500x760.png"
CANVAS = (500, 760)

# Frozen face/detailer edit mask (integration-time definition from the VNCCS detailer edit region:
# face bbox 198,89,372,237 plus neck, padded to cover y110-316 / x175-380; hash recorded).
mx0, my0, mx1, my1 = 167, 102, 388, 324
mask = np.zeros((760, 500), bool)
mask[my0:my1, mx0:mx1] = True
mask_path = OUT / "W14_frozen_face_edit_mask_500x760.png"
Image.fromarray((mask * 255).astype(np.uint8), "L").save(mask_path)
mask_sha = hashlib.sha256(mask_path.read_bytes()).hexdigest()

def load(p):
    return np.array(Image.open(p).convert("RGBA"))

def bbox(a):
    ys, xs = np.where(a > 0)
    return [0, 0, 0, 0] if not len(xs) else [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def align(rgba, target_bbox):
    """Translate sprite so bottom + horizontal center match target bbox; return aligned + residual offsets."""
    b = bbox(rgba[..., 3])
    dx = int(round((target_bbox[0] + target_bbox[2]) / 2 - (b[0] + b[2]) / 2))
    dy = int(target_bbox[3] - b[3])
    out = np.zeros((CANVAS[1], CANVAS[0], 4), np.uint8)
    x0, y0 = int(rgba.shape[1]), int(rgba.shape[0])
    tx, ty = dx, dy
    src_x0 = max(0, -tx); src_y0 = max(0, -ty)
    dst_x0 = max(0, tx); dst_y0 = max(0, ty)
    w = min(x0 - src_x0, CANVAS[0] - dst_x0)
    h = min(y0 - src_y0, CANVAS[1] - dst_y0)
    out[dst_y0:dst_y0 + h, dst_x0:dst_x0 + w] = rgba[src_y0:src_y0 + h, src_x0:src_x0 + w]
    nb = bbox(out[..., 3])
    return out, {"translation_xy": [dx, dy], "residual_bottom_offset_px": nb[3] - target_bbox[3],
                 "residual_center_offset_px": round((nb[0] + nb[2]) / 2 - (target_bbox[0] + target_bbox[2]) / 2, 2),
                 "aligned_bbox_xyxy": nb}

base = load(NEUTRAL)
base_alpha = base[..., 3]
base_bbox = bbox(base_alpha)
visible = base_alpha > 0

def expr_metrics(path):
    im = load(path)
    vis = visible & (im[..., 3] > 0)
    diff = (np.abs(im[..., :3].astype(np.int16) - base[..., :3].astype(np.int16)).max(axis=2) > 0) & vis
    om = ~mask & vis
    im_ = mask & vis
    b = bbox(im[..., 3])
    return {
        "file": path.name,
        "visible_pixels": int(vis.sum()),
        "mask_coverage": round(float(mask.mean()), 6),
        "changed_outside_mask_pct": round(100.0 * (diff & om).sum() / max(int(om.sum()), 1), 4),
        "changed_inside_mask_pct": round(100.0 * (diff & im_).sum() / max(int(im_.sum()), 1), 4),
        "alpha_diff_pixels": int((im[..., 3] != base_alpha).sum()),
        "bbox_offset_xyxy": [b[i] - base_bbox[i] for i in range(4)],
        "bottom_anchor_offset_px": b[3] - base_bbox[3],
        "horizontal_center_offset_px": round((b[0] + b[2]) / 2 - (base_bbox[0] + base_bbox[2]) / 2, 2),
    }

rows = {"neutral": expr_metrics(NEUTRAL), "smile": expr_metrics(SMILE), "angry": expr_metrics(ANGRY)}

pose = load(POSE)
pose_aligned, align_info = align(pose, base_bbox)
Image.fromarray(pose_aligned, "RGBA").save(OUT / "W14_B_POSE_HIP_500x760_aligned.png")

pose_row = {
    "source_file": POSE.name,
    "aligned_file": "W14_B_POSE_HIP_500x760_aligned.png",
    "note": "different pose from W13 QI2 AdditionalPosesGenerator (static pose reference; partial/non-native pose source); pixel diff vs neutral not meaningful (different pipeline/framing)",
    **align_info,
}
result = {
    "base": {"file": NEUTRAL.name, "alpha_bbox_xyxy": base_bbox, "canvas": list(CANVAS)},
    "frozen_face_edit_mask": {"file": mask_path.name, "sha256": mask_sha, "coverage": round(float(mask.mean()), 6), "bbox_xyxy": [mx0, my0, mx1, my1]},
    "expression_group": rows,
    "pose_group": pose_row,
    "targets": {"changed_outside_mask_pct_max": 0.1, "anchor_abs_offset_max_px": 2.0},
}
(OUT / "W14_metrics.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["group,file,metric,value"]
for name, r in rows.items():
    for k in ("changed_outside_mask_pct", "changed_inside_mask_pct", "alpha_diff_pixels", "bottom_anchor_offset_px", "horizontal_center_offset_px"):
        lines.append(f"expression,{r['file']},{k},{r[k]}")
for k in ("residual_bottom_offset_px", "residual_center_offset_px"):
    lines.append(f"pose,{pose_row['aligned_file']},{k},{pose_row[k]}")
(OUT / "W14_metrics.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
