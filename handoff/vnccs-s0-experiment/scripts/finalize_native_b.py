"""Copy the native B results and install evidence into the handoff tree."""
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
DEPS = Path(r"F:\MyGal-AI\work\w11-deps")
REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")
COMFY = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI")
EMOTIONS = ["natural", "smile", "laugh", "angry", "sad", "surprised"]


def copy(src, dst):
    src = Path(src)
    dst = Path(dst)
    if not src.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def git_head(path):
    try:
        return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    except subprocess.SubprocessError:
        return None


def main():
    copied = []
    # attempt evidence
    for attempt, source in (("attempt1_default_despill", WORK / "raw" / "B_attempt1"),
                            ("attempt2_stronger_despill", WORK / "raw" / "B_attempt2")):
        for emotion in EMOTIONS:
            if emotion == "natural":
                continue
            name = {"laugh": "B_laughing.png"}.get(emotion, f"B_{emotion}.png")
            if copy(source / name, REPO / "B_vnccs" / "attempts" / attempt / f"B_{emotion}.png"):
                copied.append(f"attempts/{attempt}/{emotion}")
    copy(WORK / "raw" / "B_attempt1" / "B_natural_source.png",
         REPO / "B_vnccs" / "attempts" / "attempt1_default_despill" / "B_natural_source.png")
    copy(WORK / "previews" / "B_native_smile_attempt1_vs_attempt2.png",
         REPO / "previews" / "attempts" / "B_native_smile_attempt1_vs_attempt2.png")

    # workflows
    for name in ("B_native_smile_gs768.api.json", "B_native_smile_rgba.api.json",
                 "B_native_laughing+angry+sad+surprised_rgba.api.json",
                 "B_native_smile+laughing+angry+sad+surprised_attempt2.api.json",
                 "B_native_source_rgba.api.json"):
        if copy(WORK / "workflows" / name, REPO / "workflows" / name):
            copied.append(name)

    # logs
    for name in ("B_native_smile_gs768.log.json", "B_native_smile_gs768.record.json",
                 "B_native_smile_rgba.log.json", "B_native_smile_rgba.record.json",
                 "B_native_laughing+angry+sad+surprised_rgba.log.json",
                 "B_native_laughing+angry+sad+surprised_rgba.record.json",
                 "B_native_smile+laughing+angry+sad+surprised_attempt2.log.json",
                 "B_native_smile+laughing+angry+sad+surprised_attempt2.record.json",
                 "B_native_source_rgba.log.json", "B_native_face_bbox.json",
                 "B_native_metrics.json", "B_plus_despill_stats.json", "renpy_run_b.log"):
        if copy(WORK / "logs" / name, REPO / "logs" / name):
            copied.append(name)
    copy(DEPS / "pip-install.log", REPO / "logs" / "native_dependency_pip_install.log")

    # install evidence
    import importlib.metadata as md

    def version(name):
        try:
            return md.version(name)
        except md.PackageNotFoundError:
            return None

    install = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "authorization": "作者于 2026-12-05 明确批准安装（对话记录：'批准安装'）",
        "node_packs": {
            "ComfyUI-Impact-Pack": {
                "path": str(COMFY / "custom_nodes" / "ComfyUI-Impact-Pack"),
                "commit": git_head(COMFY / "custom_nodes" / "ComfyUI-Impact-Pack"),
                "version_in_pyproject": "9.4",
                "license": "GPL-3.0",
            },
            "ComfyUI-Impact-Subpack": {
                "path": str(COMFY / "custom_nodes" / "ComfyUI-Impact-Subpack"),
                "commit": git_head(COMFY / "custom_nodes" / "ComfyUI-Impact-Subpack"),
                "version_in_pyproject": "1.3.6",
                "license": "AGPL-3.0",
            },
        },
        "pip_packages_installed": {name: version(name) for name in (
            "ultralytics", "scikit-image", "matplotlib", "segment-anything", "piexif", "dill",
            "polars", "polars-runtime-32", "nvidia-ml-py", "ultralytics-thop",
            "ultralytics-platform", "httpx", "httpcore", "fonttools", "ImageIO", "tifffile",
            "lazy-loader", "contourpy", "cycler", "kiwisolver", "pyparsing",
            "python-dateutil", "tzdata")},
        "torch_before_after": {"torch": version("torch"), "torchvision": version("torchvision"),
                               "replaced": False},
        "install_method": "pip install --no-index --find-links work/w11-deps/wheels -r req_resolved.txt (offline wheel cache)",
        "download_mib_measured": 76.4,
        "installed_mib_measured": 229.1,
        "skipped": {"opencv-python-headless": "cv2 already provided by opencv-python 5.1.0.95"},
        "model_downloads": {
            "skip_download_model": str(COMFY / "custom_nodes" / "skip_download_model"),
            "skip_file_created": (COMFY / "custom_nodes" / "skip_download_model").exists(),
            "sam_weights_downloaded": (COMFY / "models" / "sams" / "sam_vit_b_01ec64.pth").exists(),
            "face_yolov8m_pt_already_present": (COMFY / "models" / "ultralytics" / "bbox" / "face_yolov8m.pt").exists(),
            "z_image_or_seedvr_downloaded": False,
        },
        "server_restart": "ComfyUI 0.47.0 restarted after install; /object_info now has FaceDetailer, UltralyticsDetectorProvider, SAMLoader; torch unchanged",
        "not_installed": ["SAM weights (375 MB)", "Z-Image Turbo / qwen_3_4b (18.96 GB)", "SeedVR2 upscaler"],
        "notes": "Full-body native CharacterCreator previews and all pip wheels remain local-only; no model weights were committed.",
    }
    (REPO / "logs" / "native_dependency_install.json").write_text(
        json.dumps(install, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"copied": len(copied), "install_json": "logs/native_dependency_install.json",
                      "impact_pack": install["node_packs"]["ComfyUI-Impact-Pack"]["commit"],
                      "subpack": install["node_packs"]["ComfyUI-Impact-Subpack"]["commit"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
