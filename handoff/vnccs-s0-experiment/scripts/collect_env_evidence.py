"""W11.1 environment evidence: VNCCS version/commit/nodes/model-center/weight hashes.

Read-only collection from the running ComfyUI instance plus the installed VNCCS tree.
Outputs JSON files under work/w11-experiment/logs/.
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
VNCCS = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\custom_nodes\vnccs")
LOGS = Path(r"F:\MyGal-AI\work\w11-experiment\logs")
LOGS.mkdir(parents=True, exist_ok=True)


def get_json(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as response:
        return json.load(response)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, shell=isinstance(cmd, str), encoding="utf-8", errors="replace")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def vnccs_git():
    return {
        "head": run(["git", "-C", str(VNCCS), "rev-parse", "HEAD"]).stdout.strip(),
        "head_date": run(["git", "-C", str(VNCCS), "log", "-1", "--format=%ci"]).stdout.strip(),
        "head_subject": run(["git", "-C", str(VNCCS), "log", "-1", "--format=%s"]).stdout.strip(),
        "dirty": run(["git", "-C", str(VNCCS), "status", "--porcelain"]).stdout.strip(),
        "remote": run(["git", "-C", str(VNCCS), "remote", "get-url", "origin"]).stdout.strip(),
    }


def main():
    evidence = {}
    stats = get_json("/system_stats")
    evidence["comfyui"] = {
        "system": stats["system"],
        "devices": stats["devices"],
        "argv": stats["system"].get("argv"),
    }
    evidence["vnccs"] = {
        **_vnccs_pyproject(),
        **vnccs_git(),
        "install_path": str(VNCCS),
        "license": "MIT (VNCCS source; third-party model licences listed in MODEL_LICENSES.md)",
    }
    evidence["gpu"] = run("nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used --format=csv,noheader").stdout.strip()
    evidence["cpu"] = run("wmic cpu get name,NumberOfCores,NumberOfLogicalProcessors /format:list").stdout.strip()
    evidence["ram"] = {
        "total_bytes": stats["system"].get("ram_total"),
        "free_bytes_at_collection": stats["system"].get("ram_free"),
    }

    object_info = get_json("/object_info")
    wanted = sorted(name for name in object_info if name.startswith("VNCCS") or name in {"EmotionGeneratorV2"})
    evidence["registered_nodes"] = {
        name: {
            "display_name": object_info[name].get("display_name"),
            "category": object_info[name].get("category"),
            "output_node": object_info[name].get("output_node"),
            "output": object_info[name].get("output_name"),
            "required_inputs": list(((object_info[name].get("input") or {}).get("required") or {})),
        }
        for name in wanted
    }
    evidence["required_workflow_nodes_present"] = {
        name: name in object_info
        for name in ("UltralyticsDetectorProvider", "FaceDetailer", "SAMLoader")
    }

    emotions = get_json("/vnccs/get_emotions")
    evidence["emotions_catalog"] = {
        category: [{"key": item.get("key"), "safe_name": item.get("safe_name")} for item in items]
        for category, items in emotions.items()
    }

    model_center = json.loads((VNCCS / "control_center.json").read_text(encoding="utf-8"))
    evidence["model_center"] = {
        "name": model_center.get("name"),
        "counts": {key: len(value) for key, value in model_center.items() if isinstance(value, list)},
        "illustrious_checkpoints": [
            item.get("name") for item in model_center.get("models", []) if item.get("kind") == "Illustrious"
        ],
        "unet_components": [item.get("name") for item in model_center.get("models", []) if item.get("type") != "checkpoint"],
        "local_installed": {
            "Illustrious-XL-v0.1.safetensors": os.path.isfile(r"F:\MyGal-AI\models\Illustrious-XL-v0.1.safetensors"),
        },
    }

    weights = {}
    for label, path in (
        ("checkpoint_Illustrious-XL-v0.1.safetensors", r"F:\MyGal-AI\models\Illustrious-XL-v0.1.safetensors"),
        ("background_removal_u2net.onnx", r"F:\MyGal-AI\models\u2net.onnx"),
    ):
        if os.path.isfile(path):
            weights[label] = {"path": path, "bytes": os.path.getsize(path), "sha256": sha256_file(path)}
    evidence["weights_installed"] = weights
    evidence["face_detector_available"] = {
        "models_ultralytics_files": [
            str(path) for path in Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\models\ultralytics").rglob("*") if path.is_file()
        ],
    }

    (LOGS / "w11_1_environment_evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({
        "vnccs_head": evidence["vnccs"]["head"],
        "vnccs_version": evidence["vnccs"]["version"],
        "nodes": len(evidence["registered_nodes"]),
        "required_workflow_nodes_present": evidence["required_workflow_nodes_present"],
        "weights": {k: v["sha256"] for k, v in weights.items()},
        "emotion_categories": list(emotions),
    }, ensure_ascii=False, indent=2))


def _vnccs_pyproject():
    text = (VNCCS / "pyproject.toml").read_text(encoding="utf-8")
    version = ""
    for line in text.splitlines():
        if line.startswith("version ="):
            version = line.split("=", 1)[1].strip().strip('"')
    return {"version": version}


if __name__ == "__main__":
    sys.exit(main())
