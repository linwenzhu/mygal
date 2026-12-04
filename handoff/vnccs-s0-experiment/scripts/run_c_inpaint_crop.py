"""W11.2 C route variant: masked inpaint on a fixed face crop, then compositing.

Plain ComfyUI nodes only (ImageCrop / ImageScale / VAEEncode / SetLatentNoiseMask /
KSampler / VAEDecode). The pre-defined 640x960 face mask from build_masks.py is the
single source of truth: the crop only raises the sampling resolution, and the final
composite restores every base pixel outside that fixed mask.

Not a VNCCS native result.
"""
import argparse
import json
import time
from pathlib import Path

from PIL import Image

from comfy_runner import download_output, run_graph

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
LOGS = WORK / "logs"
COMFY_INPUT = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\input")
CKPT = "Illustrious-XL-v0.1.safetensors"
SEED = 77002
STEPS = 26
CFG = 5.5
SAMPLER = "euler_ancestral"
SCHEDULER = "normal"
NEGATIVE = (
    "worst quality, low quality, watermark, text, signature, logo, multiple views, "
    "extra fingers, bad hands, cropped head, child"
)
BASE_PROMPT = (
    "masterpiece, best quality, amazing quality, anime coloring, visual novel sprite, "
    "1girl, solo, adult woman, short dark blue hair, green eyes, khaki trench coat, "
    "black turtleneck, blue jeans, standing, arms at sides, looking at viewer, upper body, "
    "centered, simple light gray background"
)
EXPRESSIONS = {
    "smile": {"tags": "smiling, happy, warm smile, upturned mouth corners, cheerful expression",
              "denoise": 0.72},
    "laugh": {"tags": "laughing, open mouth, big happy smile, joyful expression, closed eyes",
              "denoise": 0.78},
    "angry": {"tags": "angry, angry eyes, furrowed brows, frowning mouth, glaring expression",
              "denoise": 0.75},
    "sad": {"tags": "sad, sad eyes, downturned mouth, sorrowful expression, teary",
            "denoise": 0.75},
    "surprised": {"tags": "surprised, wide open eyes, open mouth, shocked expression",
                  "denoise": 0.75},
}
# Fixed crop around the pre-defined mask (base pixel coordinates).
CROP = (200, 80, 456, 336)  # x0, y0, x1, y1 (exclusive)
SCALE = 3


def prepare_mask_crop(scale=SCALE):
    raw_mask = Image.open(WORK / "masks" / "face_mask_dilated.png").convert("L")
    crop = raw_mask.crop(CROP)
    scaled = crop.resize((crop.width * scale, crop.height * scale), Image.Resampling.NEAREST)
    scaled.convert("RGB").save(COMFY_INPUT / f"w11_face_mask_crop{scale}x.png")
    return {"crop": CROP, "scale": scale, "mask_crop_size": list(crop.size),
            "scaled_size": list(scaled.size)}


def graph(emotion, denoise, prefix, scale=SCALE):
    cw = (CROP[2] - CROP[0]) * scale
    ch = (CROP[3] - CROP[1]) * scale
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"clip": ["1", 1], "text": f"{BASE_PROMPT}, {EXPRESSIONS[emotion]['tags']}"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 1], "text": NEGATIVE}},
        "4": {"class_type": "LoadImage", "inputs": {"image": "w11_B_neutral.png"}},
        "5": {"class_type": "ImageCrop",
              "inputs": {"image": ["4", 0], "width": CROP[2] - CROP[0], "height": CROP[3] - CROP[1],
                         "x": CROP[0], "y": CROP[1]}},
        "6": {"class_type": "ImageScale",
              "inputs": {"image": ["5", 0], "upscale_method": "lanczos", "width": cw, "height": ch,
                         "crop": "disabled"}},
        "7": {"class_type": "LoadImage", "inputs": {"image": f"w11_face_mask_crop{scale}x.png"}},
        "8": {"class_type": "ImageToMask", "inputs": {"image": ["7", 0], "channel": "red"}},
        # Encode the crop normally and inject noise only inside the fixed mask
        # (SetLatentNoiseMask). VAEEncodeForInpaint replaces masked pixels with
        # flat gray before encoding and therefore needs denoise 1.0; at denoise
        # below 1 it produced a flat gray face (recorded as failed attempt 2).
        "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["6", 0], "vae": ["1", 2]}},
        "9b": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["9", 0], "mask": ["8", 0]}},
        "10": {"class_type": "KSampler",
               "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                          "latent_image": ["9b", 0], "seed": SEED, "steps": STEPS, "cfg": CFG,
                          "sampler_name": SAMPLER, "scheduler": SCHEDULER, "denoise": denoise}},
        "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["1", 2]}},
        "12": {"class_type": "ImageScale",
               "inputs": {"image": ["11", 0], "upscale_method": "lanczos",
                          "width": CROP[2] - CROP[0], "height": CROP[3] - CROP[1],
                          "crop": "disabled"}},
        "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": prefix}},
    }


def run_one(emotion, tag="", denoise=None, scale=SCALE):
    spec = EXPRESSIONS[emotion]
    denoise = denoise if denoise is not None else spec["denoise"]
    mask_info = prepare_mask_crop(scale)
    suffix = f"_{tag}" if tag else ""
    prefix = f"W11/Ccrop_{emotion}{suffix}"
    path = WORK / "workflows" / f"C_crop_{emotion}{suffix}.api.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    flow = graph(emotion, denoise, prefix, scale)
    path.write_text(json.dumps(flow, ensure_ascii=False, indent=2), encoding="utf-8")
    started = time.perf_counter()
    result = run_graph(flow, LOGS / f"C_crop_{emotion}{suffix}.log.json", f"Ccrop:{emotion}{suffix}")
    destination = RAW / f"C_{emotion}{suffix}_crop.png"
    download_output(result, destination)
    record = {
        "route": "C",
        "variant": "fixed face-crop masked inpaint (SetLatentNoiseMask) + fixed-base composite",
        "emotion": emotion,
        "run_tag": tag,
        "workflow": str(path),
        "model": CKPT,
        "seed": SEED,
        "steps": STEPS,
        "cfg": CFG,
        "sampler": SAMPLER,
        "scheduler": SCHEDULER,
        "denoise": denoise,
        "crop_ltrb": list(CROP),
        "crop_scale": scale,
        "positive_prompt": f"{BASE_PROMPT}, {spec['tags']}",
        "negative_prompt": NEGATIVE,
        "resolution": [640, 960],
        "sampling_resolution": list(mask_info["scaled_size"]),
        "raw_output": str(destination),
        "elapsed_seconds": result["elapsed_seconds"],
        "gpu_peak_sampled_mib": result["gpu_peak_sampled_mib"],
        "ram_peak_sampled_mib": result["ram_peak_sampled_mib"],
        "gpu_idle_before_mib": result["gpu_idle_before_mib"],
        "server_status": result["server_status"],
        "log": str(LOGS / f"C_crop_{emotion}{suffix}.log.json"),
        "total_wall_seconds": round(time.perf_counter() - started, 3),
        "note": "Plain ComfyUI inpaint; not a VNCCS native emotion result.",
    }
    (LOGS / f"C_crop_{emotion}{suffix}.record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(record, ensure_ascii=False))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("emotions", nargs="+")
    parser.add_argument("--tag", default="")
    parser.add_argument("--denoise", type=float, default=None)
    parser.add_argument("--scale", type=int, default=SCALE)
    args = parser.parse_args()
    for emotion in args.emotions:
        run_one(emotion, args.tag, args.denoise, args.scale)
