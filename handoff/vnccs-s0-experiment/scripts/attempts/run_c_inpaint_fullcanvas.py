"""W11.2 C route: ordinary ComfyUI masked inpaint on the fixed neutral base.

Not a native VNCCS result: this is a plain ComfyUI inpainting workflow used only
to test whether expression differencing is technically feasible when the native
VNCCS Emotion Studio is unavailable.

Fixed conditions: same checkpoint, same 640x960 canvas, same seed, same negative
prompt, same pre-defined face mask (``build_masks.py``), and a pixel composite that
restores the base outside the mask.
"""
import argparse
import json
import time
from pathlib import Path

from comfy_runner import download_output, run_graph

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
LOGS = WORK / "logs"
COMFY = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI")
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
    "smile": {"tags": "gentle smile, closed mouth, warm", "denoise": 0.55},
    "laugh": {"tags": "laughing, open mouth, big smile, happy, joyful", "denoise": 0.60},
    "angry": {"tags": "angry, furrowed brows, glaring, frowning", "denoise": 0.60},
    "sad": {"tags": "sad, downturned mouth, teary eyes", "denoise": 0.60},
    "surprised": {"tags": "surprised, wide eyes, open mouth, gasping", "denoise": 0.60},
}


def graph(emotion, denoise, prefix):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"clip": ["1", 1], "text": f"{BASE_PROMPT}, {EXPRESSIONS[emotion]['tags']}"}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 1], "text": NEGATIVE}},
        "4": {"class_type": "LoadImage", "inputs": {"image": "w11_B_neutral.png"}},
        "5": {"class_type": "LoadImage", "inputs": {"image": "w11_face_mask.png"}},
        "6": {"class_type": "ImageToMask", "inputs": {"image": ["5", 0], "channel": "red"}},
        "7": {"class_type": "VAEEncodeForInpaint",
              "inputs": {"pixels": ["4", 0], "vae": ["1", 2], "mask": ["6", 0], "grow_mask_by": 6}},
        "8": {"class_type": "KSampler",
              "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                         "latent_image": ["7", 0], "seed": SEED, "steps": STEPS, "cfg": CFG,
                         "sampler_name": SAMPLER, "scheduler": SCHEDULER, "denoise": denoise}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["1", 2]}},
        "10": {"class_type": "ImageCompositeMasked",
               "inputs": {"destination": ["4", 0], "source": ["9", 0], "mask": ["6", 0],
                          "x": 0, "y": 0, "resize_source": False}},
        "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": prefix}},
    }


def run_one(emotion, tag="", denoise=None):
    spec = EXPRESSIONS[emotion]
    denoise = denoise if denoise is not None else spec["denoise"]
    suffix = f"_{tag}" if tag else ""
    prefix = f"W11/C_{emotion}{suffix}"
    path = WORK / "workflows" / f"C_{emotion}{suffix}.api.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    flow = graph(emotion, denoise, prefix)
    path.write_text(json.dumps(flow, ensure_ascii=False, indent=2), encoding="utf-8")
    started = time.perf_counter()
    result = run_graph(flow, LOGS / f"C_{emotion}{suffix}.log.json", f"C:{emotion}{suffix}")
    destination = RAW / f"C_{emotion}{suffix}_raw.png"
    download_output(result, destination)
    record = {
        "route": "C",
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
        "positive_prompt": f"{BASE_PROMPT}, {spec['tags']}",
        "negative_prompt": NEGATIVE,
        "resolution": [640, 960],
        "raw_output": str(destination),
        "elapsed_seconds": result["elapsed_seconds"],
        "gpu_peak_sampled_mib": result["gpu_peak_sampled_mib"],
        "ram_peak_sampled_mib": result["ram_peak_sampled_mib"],
        "gpu_idle_before_mib": result["gpu_idle_before_mib"],
        "server_status": result["server_status"],
        "log": str(LOGS / f"C_{emotion}{suffix}.log.json"),
        "total_wall_seconds": round(time.perf_counter() - started, 3),
        "attempt": 1,
        "note": "Plain ComfyUI inpaint; not a VNCCS native emotion result.",
    }
    (LOGS / f"C_{emotion}{suffix}.record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(record, ensure_ascii=False))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("emotions", nargs="+")
    parser.add_argument("--tag", default="")
    parser.add_argument("--denoise", type=float, default=None)
    args = parser.parse_args()
    for emotion in args.emotions:
        run_one(emotion, args.tag, args.denoise)
