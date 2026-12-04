"""ACE-Step 1.5 DiT-only S0 daily BGM.

Adapted from prior work/mygal/scripts/windows/ace_generate.py (v0.1.8 tag kept as
source_tag for traceability; running installed package reports its own version).
Generates a ~45 s instrumental bed for SC001 daily reading-room scene.
"""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import time
import traceback


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project-root", required=True)
    p.add_argument("--checkpoints", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--log", required=True)
    p.add_argument("--duration", type=float, default=45.0)
    p.add_argument("--caption", default="Light, calm, low-presence background music for a quiet library reading room before closing time, soft felt piano and gentle warm acoustic guitar, peaceful and understated, restrained melody, no vocals, instrumental only, no rain, no clock, no tape recorder sounds")
    p.add_argument("--seed", type=int, default=12042026)
    a = p.parse_args()
    os.environ["ACESTEP_CHECKPOINTS_DIR"] = str(Path(a.checkpoints).resolve())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    log = {"status": "failed", "source_tag": "ace-step-1.5-turbo", "duration_requested": a.duration,
           "batch_size": 1, "language_model_initialized": False,
           "quantization_requested": "int8_weight_only", "compile_model": False,
           "caption": a.caption, "seed": a.seed}
    start = time.perf_counter()
    try:
        import torch
        from acestep.handler import AceStepHandler
        from acestep.llm_inference import LLMHandler
        from acestep.inference import GenerationParams, GenerationConfig, generate_music
        log["torch_version"] = torch.__version__
        log["cuda_available"] = torch.cuda.is_available()
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable")
        torch.cuda.reset_peak_memory_stats()
        dit = AceStepHandler()
        status, ok = dit.initialize_service(project_root=str(Path(a.project_root).resolve()),
            config_path="acestep-v15-turbo", device="cuda", use_flash_attention=False,
            compile_model=False, offload_to_cpu=True, offload_dit_to_cpu=True,
            quantization="int8_weight_only")
        log["load_seconds"] = round(time.perf_counter() - start, 3)
        log["load_status"] = str(status)
        if not ok:
            raise RuntimeError(str(status))
        log["quantization_actual"] = getattr(dit, "quantization", None)
        params = GenerationParams(caption=a.caption, lyrics="[Instrumental]", instrumental=True,
            duration=int(a.duration), bpm=76, keyscale="C Major", timesignature="4",
            inference_steps=8, seed=a.seed, thinking=False, use_cot_metas=False,
            use_cot_caption=False, use_cot_language=False)
        config = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[a.seed], audio_format="wav")
        log["params"] = asdict(params)
        log["config"] = asdict(config)
        gen_start = time.perf_counter()
        result = generate_music(dit, LLMHandler(), params, config, save_dir=a.out)
        log["generation_seconds"] = round(time.perf_counter() - gen_start, 3)
        log["result"] = result.to_dict() if hasattr(result, "to_dict") else str(result)
        log["torch_peak_allocated_mib"] = round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)
        log["torch_peak_reserved_mib"] = round(torch.cuda.max_memory_reserved() / 2 ** 20, 1)
        if not result.success or not result.audios:
            raise RuntimeError(result.error or result.status_message)
        log["status"] = "success"
    except Exception:
        log["traceback"] = traceback.format_exc()
        raise
    finally:
        log["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        Path(a.log).parent.mkdir(parents=True, exist_ok=True)
        Path(a.log).write_text(json.dumps(log, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
