"""W11.2 A route: same-seed txt2img expression variants (existing pipeline).

Same checkpoint, seed, resolution and sampler as the already delivered
B_neutral/B_smile/B_uneasy renders. Only the expression phrase changes, which is
exactly the earlier S0 method; body drift is expected and measured in W11.3.

Reused sources: work/s0-assets/raw/B_neutral_final.png, B_smile_final.png.
New for the six-expression matrix: laugh, angry, sad, surprised.
"""
import argparse
import json
import time
from pathlib import Path

from comfy_runner import download_output, run_graph

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
LOGS = WORK / "logs"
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
    "laugh": "big laugh, open mouth, laughing, happy, joyful",
    "angry": "angry, frown, furrowed brows, glaring",
    "sad": "sad, crying, tears, downturned mouth",
    "surprised": "surprised, wide eyes, open mouth, gasping",
}
EXISTING = {
    "neutral": "expressionless, calm",
    "smile": "gentle smile, warm, closed mouth",
    "uneasy": "uneasy, worried, slightly frowning, concerned",
}


def graph(emotion, prefix):
    text = f"{BASE_PROMPT}, {EXPRESSIONS[emotion]}"
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 1], "text": text}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 1], "text": NEGATIVE}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 640, "height": 960, "batch_size": 1}},
        "5": {"class_type": "KSampler",
              "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                         "latent_image": ["4", 0], "seed": SEED, "steps": STEPS, "cfg": CFG,
                         "sampler_name": SAMPLER, "scheduler": SCHEDULER, "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }


def run_one(emotion, tag=""):
    suffix = f"_{tag}" if tag else ""
    prefix = f"W11/A_{emotion}{suffix}"
    path = WORK / "workflows" / f"A_{emotion}{suffix}.api.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    flow = graph(emotion, prefix)
    path.write_text(json.dumps(flow, ensure_ascii=False, indent=2), encoding="utf-8")
    started = time.perf_counter()
    result = run_graph(flow, LOGS / f"A_{emotion}{suffix}.log.json", f"A:{emotion}{suffix}")
    destination = RAW / f"A_{emotion}{suffix}_final.png"
    download_output(result, destination)
    record = {
        "route": "A",
        "emotion": emotion,
        "run_tag": tag,
        "workflow": str(path),
        "model": CKPT,
        "seed": SEED,
        "steps": STEPS,
        "cfg": CFG,
        "sampler": SAMPLER,
        "scheduler": SCHEDULER,
        "denoise": 1.0,
        "positive_prompt": f"{BASE_PROMPT}, {EXPRESSIONS[emotion]}",
        "negative_prompt": NEGATIVE,
        "resolution": [640, 960],
        "raw_output": str(destination),
        "server_status": result["server_status"],
        "elapsed_seconds": result["elapsed_seconds"],
        "gpu_peak_sampled_mib": result["gpu_peak_sampled_mib"],
        "ram_peak_sampled_mib": result["ram_peak_sampled_mib"],
        "gpu_idle_before_mib": result["gpu_idle_before_mib"],
        "log": str(LOGS / f"A_{emotion}{suffix}.log.json"),
        "total_wall_seconds": round(time.perf_counter() - started, 3),
        "attempt": 1,
        "note": "Same-seed txt2img rerun of the earlier S0 method; not an inpaint result.",
    }
    (LOGS / f"A_{emotion}{suffix}.record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(record, ensure_ascii=False))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("emotions", nargs="+")
    parser.add_argument("--tag", default="")
    args = parser.parse_args()
    for emotion in args.emotions:
        run_one(emotion, args.tag)
