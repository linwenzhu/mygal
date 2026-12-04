"""W11 native VNCCS emotion run (authorized dependency install).

Two-node official Step 3 graph: EmotionGeneratorV2 -> VNCCS_EmotionsGenerator.
Passes the fixed S0_TEST_B neutral source sprite through the native pipeline and
records workflow / server history / GPU-RAM samples / wall time per expression.
The face detailer sampling size is reduced from the VNCCS default 1536 to fit
6 GiB (guide_size=max_size configurable).
"""
import argparse
import json
import shutil
import time
import urllib.request
from pathlib import Path

from comfy_runner import run_graph

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
LOGS = WORK / "logs"
RAW = WORK / "raw"
CHAR = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\output\VNCCS\Characters\S0_TEST_B")
BASE = "http://127.0.0.1:8188"
EMOTION_KEYS = ["smile", "laughing", "angry", "sad", "surprised"]
TEST_SEED = 77002


def post(path, data):
    payload = json.dumps(data).encode()
    request = urllib.request.Request(BASE + path, payload, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def get(path, timeout=120):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as response:
        return json.load(response)


def default_widget():
    info = get("/object_info/VNCCS_EmotionsGenerator")
    return json.loads(info["VNCCS_EmotionsGenerator"]["input"]["required"]["widget_data"][1]["default"])


def build_graph(emotions, guide_size, max_size, batch_size=1, bg_tweak=False):
    widget = default_widget()
    widget["character_name"] = "S0_TEST_B"
    widget["emotion_pairs"] = [{"costume": "Casual", "emotion": emotion} for emotion in emotions]
    widget["emotion_generation"]["guide_size"] = guide_size
    widget["emotion_generation"]["max_size"] = max_size
    widget["emotion_generation"]["task_batch_size"] = batch_size
    if bg_tweak:
        # attempt 2: stronger despill / edge cleanup for the re-keyed detailer boundary
        widget["bg_remove"].update({
            "despill_strength": 0.95,
            "edge_decontaminate": 0.95,
            "matte_cleanup": 0.15,
            "edge_choke": 0.12,
            "tolerance": 0.12,
            "softness": 0.10,
        })
        widget["emotion_generation"]["matte_expand_radius"] = 12
        widget["emotion_generation"]["matte_feather_radius"] = 8
    generation_settings = {
        "generation_mode": "illustrious",
        "target_size": 1024,
        "ckpt_name": "Illustrious-XL-v0.1.safetensors",
        "sampler": "euler",
        "scheduler": "normal",
        "steps": 26,
        "cfg": 5.5,
        "dmd_lora_name": "",
        "age_lora_name": "",
        "lora_stack": [],
        "seed": TEST_SEED,
        "seed_mode": "fixed",
        "mode_settings": {},
        "selected_pose_indices": [1],
    }
    return {
        "404": {
            "class_type": "EmotionGeneratorV2",
            "inputs": {
                "generation_model": "Illustrious",
                "generation_settings": json.dumps(generation_settings, ensure_ascii=False),
                "prompt_style": "SDXL Style",
                "character": "S0_TEST_B",
                "costumes_data": json.dumps(["Casual"]),
                "emotions_data": json.dumps(emotions),
            },
        },
        "405": {
            "class_type": "VNCCS_EmotionsGenerator",
            "inputs": {
                "images": ["404", 0],
                "pipe": ["404", 1],
                "emotion_data": ["404", 2],
                "widget_data": json.dumps(widget, ensure_ascii=False),
            },
        },
    }


def collect_outputs():
    """Return files VNCCS wrote under Sprites/Casual/<emotion>/ after the run."""
    found = {}
    root = CHAR / "Sprites" / "Casual"
    if root.is_dir():
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".png", ".webp"}:
                emotion = path.relative_to(root).parts[0] if path.relative_to(root).parts else "?"
                found.setdefault(emotion, []).append(str(path))
    return found


def run(emotions, tag="", guide_size=768, max_size=768, bg_tweak=False):
    suffix = f"_{tag}" if tag else ""
    graph = build_graph(emotions, guide_size, max_size, bg_tweak=bg_tweak)
    flow_path = WORK / "workflows" / f"B_native_{'+'.join(emotions)}{suffix}.api.json"
    flow_path.parent.mkdir(parents=True, exist_ok=True)
    flow_path.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
    started = time.perf_counter()
    result = run_graph(graph, LOGS / f"B_native_{'+'.join(emotions)}{suffix}.log.json",
                       f"B-native:{'+'.join(emotions)}", timeout=2400)
    outputs = collect_outputs()
    record = {
        "route": "B_native",
        "emotions": emotions,
        "run_tag": tag,
        "workflow": str(flow_path),
        "model": "Illustrious-XL-v0.1.safetensors",
        "seed": TEST_SEED,
        "steps": 26,
        "cfg": 5.5,
        "sampler": "euler",
        "scheduler": "normal",
        "source_pose": str(CHAR / "Sprites" / "Casual" / "Neutral" / "pose_01.png"),
        "guide_size": guide_size,
        "max_size": max_size,
        "bg_remove_tweaked": bg_tweak,
        "server_status": result["server_status"],
        "elapsed_seconds": result["elapsed_seconds"],
        "gpu_peak_sampled_mib": result["gpu_peak_sampled_mib"],
        "ram_peak_sampled_mib": result["ram_peak_sampled_mib"],
        "gpu_idle_before_mib": result["gpu_idle_before_mib"],
        "log": str(LOGS / f"B_native_{'+'.join(emotions)}{suffix}.log.json"),
        "outputs_on_disk": outputs,
        "total_wall_seconds": round(time.perf_counter() - started, 3),
        "attempt": 1,
        "note": "Real VNCCS 3.4.4 native Step 3 run after authorized Impact Pack/Subpack install.",
    }
    (LOGS / f"B_native_{'+'.join(emotions)}{suffix}.record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(record, ensure_ascii=False, indent=2))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("emotions", nargs="+")
    parser.add_argument("--tag", default="")
    parser.add_argument("--guide-size", type=int, default=768)
    parser.add_argument("--max-size", type=int, default=768)
    parser.add_argument("--bg-tweak", action="store_true")
    args = parser.parse_args()
    run(args.emotions, args.tag, args.guide_size, args.max_size, args.bg_tweak)
