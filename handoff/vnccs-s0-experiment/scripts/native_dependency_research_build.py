"""Assemble the read-only native-dependency research record for the W11 handoff.

No installation is performed. Sizes come from actual wheel downloads into the
local work directory (not committed) and from the GitHub tree API.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path

DEPS = Path(r"F:\MyGal-AI\work\w11-deps")
REPO = Path(r"F:\MyGal-AI\mygal-repo\handoff\vnccs-s0-experiment")

SATISFIED = {
    "torch": "2.14.1+cu126",
    "torchvision": "0.29.1+cu126",
    "numpy": "2.5.4",
    "scipy": "1.18.1",
    "pillow": "13.0.0",
    "psutil": "7.2.2",
    "PyYAML": "6.0.3",
    "requests": "2.34.2",
    "tqdm": "4.70.1",
    "transformers": "5.21.0",
    "opencv-python": "5.1.0.95 (provides cv2; Impact requirements name opencv-python-headless instead)",
}


def main():
    sizes = json.loads((DEPS / "size_analysis.json").read_text(encoding="utf-8"))
    wheel_hashes = json.loads((DEPS / "wheel_sha256.json").read_text(encoding="utf-8"))
    wheel_rows = {row["file"]: row for row in sizes["pip_wheels"]["wheels"]}
    installed = []
    for wheel in wheel_hashes:
        measured = wheel_rows.get(wheel["file"], {})
        installed.append({
            "wheel": wheel["file"],
            "bytes_downloaded": wheel["bytes"],
            "bytes_unpacked": measured.get("bytes_unpacked"),
            "sha256": wheel["sha256"],
        })

    research = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "research_only_not_installed",
        "trigger": "docs/reviews/2026-12-04-s0-w11-w12-m19.md 与 docs/tasks/windows_deepseek.md 最新审阅调度：未获作者安装授权前暂停 B，先明确 Impact Pack 及可能拆分子包/ultralytics 的版本、来源、许可、实际依赖和安装体积",
        "vnccs": {
            "version": "3.4.4",
            "commit": "425ecd901deb4e87de067077ce8b0b24ac4a36e0",
            "emotion_node": "VNCCS_EmotionsGenerator (nodes/character_generator.py)",
            "requires_node_classes": ["UltralyticsDetectorProvider", "FaceDetailer", "SAMLoader (only use_sam=true)"],
            "raw_error": "RuntimeError: Required node 'UltralyticsDetectorProvider' is not available",
            "requirements_txt_declares_impact": False,
        },
        "node_providers": {
            "FaceDetailer": {
                "pack": "ComfyUI-Impact-Pack",
                "source": "modules/impact/impact_pack.py -> class FaceDetailer",
                "verified_by": "upstream source at pinned commit",
            },
            "SAMLoader": {
                "pack": "ComfyUI-Impact-Pack",
                "source": "modules/impact/impact_pack.py -> class SAMLoader",
                "note": "only used when emotion_generation.use_sam=true (VNCCS default false)",
            },
            "UltralyticsDetectorProvider": {
                "pack": "ComfyUI-Impact-Subpack (NOT the main Impact Pack)",
                "source": "modules/subpack_nodes.py -> class UltralyticsDetectorProvider",
                "verified_by": "upstream source + Impact Pack README line: 'The UltralyticsDetectorProvider node is not part of the ComfyUI-Impact-Pack... install the ComfyUI-Impact-Subpack separately.'",
            },
        },
        "upstream_pins": {
            "ComfyUI-Impact-Pack": {
                "repo": "https://github.com/ltdrdata/ComfyUI-Impact-Pack",
                "default_branch": "Main",
                "version_in_pyproject": "9.4",
                "pin_commit": "7185cc86a2552fbc2b50f5d1161c8396055474e6",
                "commit_date": "2026-12-04T00:11:20Z",
                "license": "GPL-3.0",
                "github_releases": "none (tags are evidence markers) -> pin commit, not tag",
                "checkout": {
                    "tree_sha": sizes["impact_pack_checkout"]["tree_sha"],
                    "blob_count": sizes["impact_pack_checkout"]["blob_count"],
                    "checkout_mib": sizes["impact_pack_checkout"]["checkout_mib"],
                    "largest_dirs_mib": sizes["impact_pack_checkout"]["largest_dirs_mib"],
                    "github_api_repo_size_kib": 182851,
                    "note": "GitHub API size counts git history metadata; the actual file checkout is 5.8 MiB",
                },
                "requirements_txt": ["segment-anything", "scikit-image", "piexif", "transformers",
                                     "opencv-python-headless", "scipy", "numpy", "dill", "matplotlib"],
                "install_script_model_downloads": [
                    "sams/sam_vit_b_01ec64.pth 375 MB - skipped when an empty file custom_nodes/skip_download_model exists",
                ],
            },
            "ComfyUI-Impact-Subpack": {
                "repo": "https://github.com/ltdrdata/ComfyUI-Impact-Subpack",
                "default_branch": "main",
                "version_in_pyproject": "1.3.6",
                "pin_commit": "b4bf952cde06df01eb3deff27d6dc6a9fc9d464a",
                "commit_date": "2026-11-25T15:22:46Z",
                "license": "AGPL-3.0",
                "requirements_txt": ["matplotlib", "ultralytics>=8.3.162", "numpy", "opencv-python-headless", "dill"],
                "install_script_model_downloads": [
                    "bbox/face_yolov8m.pt (already present locally)",
                    "bbox/hand_yolov8s.pt - not needed, skipped by skip_download_model",
                    "segm/person_yolov8m-seg.pt - not needed, skipped by skip_download_model",
                ],
            },
            "ultralytics": {
                "pypi": "https://pypi.org/project/ultralytics/",
                "pin_version": "8.4.226",
                "license": "AGPL-3.0",
                "requires_python": ">=3.8",
                "satisfies": "Impact-Subpack requirement ultralytics>=8.3.162",
                "runtime_requires": ["numpy>=1.23", "matplotlib>=3.3", "opencv-python>=4.7,!=4.13.0.90",
                                     "pillow>=7.1.2", "requests>=2.23", "torch>=1.8,!=2.4.0",
                                     "torchvision>=0.9", "psutil>=5.8", "polars>=0.20",
                                     "nvidia-ml-py>=12", "ultralytics-thop>=2.2.4", "ultralytics-platform>=0.1.102"],
            },
        },
        "environment": {
            "comfyui": "0.47.0 (2026-12-01 build ABI, python 3.12.10, torch 2.14.1+cu126)",
            "already_satisfied": SATISFIED,
            "currently_missing": ["segment-anything", "scikit-image", "piexif", "dill", "matplotlib",
                                   "ultralytics", "polars", "nvidia-ml-py", "ultralytics-thop",
                                   "ultralytics-platform", "httpx", "fonttools", "imageio", "tifffile",
                                   "lazy-loader", "networkx(already?)", "contourpy", "cycler", "kiwisolver",
                                   "pyparsing", "python-dateutil", "tzdata"],
        },
        "would_install_pip_26_3_dry_run": sizes["dry_run_would_install"],
        "measured_sizes": {
            "pip_download_mib": sizes["pip_wheels"]["download_mib"],
            "pip_installed_mib": sizes["pip_wheels"]["installed_mib"],
            "wheel_count": sizes["pip_wheels"]["wheel_count"],
            "repos_checkout_mib_estimated": 5.9,
            "no_new_model_weights": "face_yolov8m.pt 52,026,019 B already present; SAM 375 MB explicitly not installed",
            "skipped_opencv_headless": "opencv-python-headless 5.1.0.95 win_amd64 wheel is 47,789,463 B and would duplicate the already-installed opencv-python 5.1.0.95 (both provide cv2); plan installs the other packages and keeps opencv-python",
            "total_new_disk_estimate_mib": round(sizes["pip_wheels"]["installed_mib"] + 5.9, 1),
        },
        "wheels_local_cache_not_committed": {
            "path": str(DEPS / "wheels"),
            "sha256": installed,
        },
        "compatibility_static_check": {
            "comfyui_min_version_stated_by_impact_pack": "0.3.63 (V8.24 note); no upper bound stated",
            "impact_pack_head_date_vs_comfyui_build": "both 2026-12-01..2026-12-04 -> likely compatible, runtime unverified",
            "vnccs_face_detailer_kwargs_covered_by_impact_pack_9_4_input_types": True,
            "kwargs_checked": ["image", "model", "clip", "vae", "guide_size", "guide_size_for", "max_size",
                               "seed", "steps", "cfg", "sampler_name", "scheduler", "positive", "negative",
                               "denoise", "feather", "noise_mask", "force_inpaint", "bbox_threshold",
                               "bbox_dilation", "bbox_crop_factor", "sam_detection_hint", "sam_dilation",
                               "sam_threshold", "sam_bbox_expansion", "sam_mask_hint_threshold",
                               "sam_mask_hint_use_negative", "drop_size", "bbox_detector", "wildcard",
                               "cycle", "sam_model_opt", "segm_detector_opt", "detailer_hook",
                               "inpaint_model", "noise_mask_feather", "scheduler_func_opt",
                               "tiled_encode", "tiled_decode"],
            "detector_return_types": "UltralyticsDetectorProvider returns (BBOX_DETECTOR, SEGM_DETECTOR); VNCCS uses [0] for bbox and [1] only when use_sam=true",
            "python_123_12_torch_2_14": "dry run installs no torch/torchvision wheel -> existing CUDA build is kept",
            "risks": [
                "Impact Pack has no explicit upper ComfyUI version bound; runtime verification required.",
                "opencv-python-headless from verbatim requirements would duplicate cv2; skip it.",
                "Frontend JS of the packs is not needed for node-graph execution, but missing JS compatibility would only affect UI widgets.",
                "VNCCS guide_size/max_size default 1536 makes FaceDetailer sample up to 1536x1536 (~2.36 MP); on 6 GiB this is likely to OOM, so the first authorized run must lower it.",
            ],
        },
        "vram_plan": {
            "measured_existing_peak_whole_card_mib": [5434, 5596],
            "face_detailer_default_sampling_px": "up to 1536x1536 (guide_size_for=bbox, bbox_crop_factor=3.0, max_size=1536)",
            "estimate_detector_extra_mib": "roughly 300-500 (unverified)",
            "first_authorized_run": "1 smile, batch 1, emotion_generation.guide_size=max_size=768 (fallback 1024 then 640 if OOM)",
            "second_stage": "if smile works, run the remaining 5 expressions with the same fixed base and reuse metrics/RenPy test",
        },
        "proposed_install_plan_after_authorization": [
            "1. Create empty file ComfyUI/custom_nodes/skip_download_model (prevents 375 MB SAM and unnecessary hand/person YOLO downloads).",
            "2. git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Impact-Pack custom_nodes/ComfyUI-Impact-Pack; checkout 7185cc86a2552fbc2b50f5d1161c8396055474e6 (shallow fetch of the pinned commit).",
            "3. git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Impact-Subpack custom_nodes/ComfyUI-Impact-Subpack; checkout b4bf952cde06df01eb3deff27d6dc6a9fc9d464a.",
            "4. python_embeded\\python.exe -m pip install segment-anything==1.0 scikit-image==0.26.0 piexif==1.1.3 dill==0.4.1 matplotlib==3.11.2 ultralytics==8.4.226 (skip opencv-python-headless; cv2 already provided by opencv-python 5.1.0.95).",
            "5. Restart ComfyUI; confirm /object_info contains FaceDetailer and UltralyticsDetectorProvider and no torch replacement (python -c 'import torch; print(torch.__version__)').",
            "6. Only then run the native B smile at reduced guide_size; log raw output/workflow/history; keep A/C untouched.",
        ],
        "abort_conditions": [
            "pip resolver proposes replacing torch/torchvision -> abort, restore environment.",
            "ComfyUI fails to start or VNCCS node registration breaks -> remove the two packs, no further retry without author decision.",
            "FaceDetailer OOM even at guide_size 640 -> report raw error and stop (max 2 configuration rounds per W11.1).",
        ],
        "authorization": {
            "state": "pending",
            "installed": False,
            "system_permission_changes": False,
            "sam_weights_downloaded": False,
            "a_c_regenerated": False,
            "question_for_author": "是否批准在本地 ComfyUI portable 安装上述两个节点包与 6 个 pip 依赖（约 76 MiB 下载 / 229 MiB 磁盘，GPL-3.0 + AGPL-3.0），并只在授权后复测 B（先微笑、再六表情）？若拒绝，是否接受 C 作为 S0 替代路线？",
        },
    }
    REPO.joinpath("logs").mkdir(parents=True, exist_ok=True)
    target = REPO / "logs" / "native_dependency_research.json"
    target.write_text(json.dumps(research, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"written": str(target), "bytes": target.stat().st_size,
                      "download_mib": research["measured_sizes"]["pip_download_mib"],
                      "installed_mib": research["measured_sizes"]["pip_installed_mib"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
