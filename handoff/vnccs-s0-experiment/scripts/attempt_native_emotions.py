"""W11.1 native VNCCS Emotion Studio attempt (official Step 3 two-node graph).

The official workflow `VNCCS_3.2_Step3_CharacterEmotions.json` (still referenced by
the 3.4 README) is exactly two nodes: EmotionGeneratorV2 -> VNCCS_EmotionsGenerator.
This script rebuilds that graph as an API prompt against the locally installed
character S0_TEST_B, whose neutral source sprite is the real
/vnccs/preview_generate output, and records the raw server result/error.

No upstream code is modified. The graph is submitted as-is so any missing
dependency is reported by the server itself.
"""
import json
import shutil
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
COMFY = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI")
CHAR = COMFY / "output" / "VNCCS" / "Characters" / "S0_TEST_B"
WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
LOGS = WORK / "logs"
SOURCE_SPRITE = WORK / "raw" / "B_neutral_vnccs.png"
FALLBACK_SOURCE = Path(r"F:\MyGal-AI\work\s0-assets\vnccs\B_neutral_vnccs.png")
PREVIEW_REQUEST = Path(r"F:\MyGal-AI\work\s0-assets\vnccs\B_preview.request.json")
EMOTIONS = ["smile", "laughing", "angry", "sad", "surprised"]
TEST_SEED = 77002


def post(path, data):
    payload = json.dumps(data).encode()
    request = urllib.request.Request(BASE + path, payload, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def get(path, timeout=60):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as response:
        return json.load(response)


def object_info_default(node, field):
    info = get(f"/object_info/{node}")
    node_info = info[node]["input"]
    container = node_info.get("required", {})
    for section in ("required", "optional"):
        entry = (node_info.get(section) or {}).get(field)
        if entry and len(entry) > 1 and isinstance(entry[1], dict):
            return entry[1].get("default")
    raise KeyError(field)


def prepare_character():
    config_path = CHAR / "S0_TEST_B_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    (LOGS / "S0_TEST_B_config_original.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    request = json.loads(PREVIEW_REQUEST.read_text(encoding="utf-8"))
    info = request["character_info"]
    # The character profile drives the native emotion prompts; align it with the
    # exact definition used for the real /vnccs/preview_generate neutral sprite.
    config["character_info"].update({
        key: info[key] for key in (
            "sex", "age", "race", "hair", "eyes", "body", "background_color",
            "aesthetics", "additional_details", "negative_prompt",
        ) if key in info
    })
    config["character_info"]["face"] = info.get("face", "") or ""
    config.setdefault("costumes", {}).setdefault("Casual", {})
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    sprite_dir = CHAR / "Sprites" / "Casual" / "Neutral"
    sprite_dir.mkdir(parents=True, exist_ok=True)
    for name in ("Faces", "Sheets"):
        (CHAR / name / "Casual").mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE_SPRITE if SOURCE_SPRITE.exists() else FALLBACK_SOURCE, sprite_dir / "pose_01.png")
    return config


def main():
    LOGS.mkdir(parents=True, exist_ok=True)
    prepare_character()
    widget_data = json.loads(object_info_default("VNCCS_EmotionsGenerator", "widget_data"))
    widget_data["character_name"] = "S0_TEST_B"
    widget_data["character_info"] = json.loads(
        (CHAR / "S0_TEST_B_config.json").read_text(encoding="utf-8")
    )["character_info"]
    widget_data["emotion_pairs"] = [{"costume": "Casual", "emotion": emotion} for emotion in EMOTIONS]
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
    graph = {
        "404": {
            "class_type": "EmotionGeneratorV2",
            "inputs": {
                "generation_model": "Illustrious",
                "generation_settings": json.dumps(generation_settings, ensure_ascii=False),
                "prompt_style": "SDXL Style",
                "character": "S0_TEST_B",
                "costumes_data": json.dumps(["Casual"]),
                "emotions_data": json.dumps(EMOTIONS),
            },
        },
        "405": {
            "class_type": "VNCCS_EmotionsGenerator",
            "inputs": {
                "images": ["404", 0],
                "pipe": ["404", 1],
                "emotion_data": ["404", 2],
                "widget_data": json.dumps(widget_data, ensure_ascii=False),
            },
        },
    }
    (LOGS / "native_emotions_attempt1.graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log = {"attempt": 1, "graph": "native_emotions_attempt1.graph.json", "status": "failed"}
    start = time.perf_counter()
    try:
        submitted = post("/prompt", {"prompt": graph, "client_id": "mygal-w11-native"})
        log["submission"] = submitted
        prompt_id = submitted["prompt_id"]
        deadline = start + 900
        history = {}
        while time.perf_counter() < deadline:
            history = get("/history/" + prompt_id, timeout=60)
            if prompt_id in history:
                break
            time.sleep(1)
        log["history"] = history.get(prompt_id, {})
        status = (history.get(prompt_id, {}).get("status") or {})
        log["server_status"] = status.get("status_str")
        log["server_completed"] = status.get("completed")
        messages = status.get("messages") or []
        errors = []
        for message in messages:
            if isinstance(message, list) and len(message) > 1 and message[0] == "execution_error":
                errors.append(message[1])
        log["execution_errors"] = errors
    except Exception as exc:  # submission-level failure is evidence too
        log["error"] = repr(exc)
    finally:
        log["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        (LOGS / "native_emotions_attempt1.log.json").write_text(
            json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    summary = {
        "server_status": log.get("server_status"),
        "elapsed_seconds": log.get("elapsed_seconds"),
        "error_count": len(log.get("execution_errors") or []),
        "first_error": (log.get("execution_errors") or [{}])[0].get("exception_message") if log.get("execution_errors") else log.get("error"),
        "log": str(LOGS / "native_emotions_attempt1.log.json"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
