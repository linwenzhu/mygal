"""Detect the face bbox on the native VNCCS base with the same detector the
native pipeline uses (Bingsu/adetailer face_yolov8m via ultralytics). This box is
the fixed evaluation reference for native-B consistency metrics."""
import json
from pathlib import Path

from PIL import Image
from ultralytics import YOLO

DETECTOR = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\models\ultralytics\bbox\face_yolov8m.pt")
BASE = Path(r"F:\MyGal-AI\work\w11-experiment\raw\B_native_base_rgba.png")
OUT = Path(r"F:\MyGal-AI\work\w11-experiment\logs\B_native_face_bbox.json")

image = Image.open(BASE).convert("RGBA")
background = Image.new("RGBA", image.size, (15, 180, 90, 255))
background.alpha_composite(image)
rgb = background.convert("RGB")

model = YOLO(str(DETECTOR))
results = model.predict(rgb, conf=0.5, verbose=False)
boxes = []
for result in results:
    for box in result.boxes:
        xyxy = [round(float(v), 2) for v in box.xyxy[0].tolist()]
        boxes.append({"xyxy": xyxy, "conf": round(float(box.conf[0]), 4),
                      "cls": int(box.cls[0]) if box.cls is not None else None})
boxes.sort(key=lambda item: -item["conf"])
payload = {
    "base_image": str(BASE),
    "base_size": list(image.size),
    "detector": str(DETECTOR),
    "detector_conf": 0.5,
    "face_boxes": boxes,
    "primary_face_bbox_xyxy": boxes[0]["xyxy"] if boxes else None,
    "config_reference": {
        "bbox_dilation": 50,
        "noise_mask_feather": 20,
        "bbox_crop_factor": 3.0,
        "guide_size": 768,
        "max_size": 768,
        "source": "native_emotions run widget_data (VNCCS defaults, guide/max reduced for 6 GiB)",
    },
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(payload, ensure_ascii=False, indent=2))
