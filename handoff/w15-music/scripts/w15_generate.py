"""W15 ACE-Step 1.5 Turbo generation: initialize once, generate six GAL tracks serially.

Reuses the verified S0 recipe (int8 weight_only, offload, bf16, sdpa, no compile, no LM,
inference_steps=8, guidance=7.0). 90 s tracks fall back to 60 s once (recorded) if the
model cannot handle 90 s safely on 6 GiB.
"""
import argparse
import json
import os
import time
import traceback
from dataclasses import asdict
from pathlib import Path


def find_wav(out_dir: Path):
    wavs = sorted(out_dir.rglob("*.wav"), key=lambda p: p.stat().st_mtime, reverse=True)
    return wavs[0] if wavs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", required=True)
    ap.add_argument("--checkpoints", required=True)
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--only", default="", help="comma separated track ids")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    design = json.loads(Path(a.design).read_text(encoding="utf-8"))
    tracks = design["tracks"]
    if a.only:
        wanted = {s.strip() for s in a.only.split(",") if s.strip()}
        tracks = [t for t in tracks if t["id"] in wanted]
    model = design["model"]

    os.environ["ACESTEP_CHECKPOINTS_DIR"] = str(Path(a.checkpoints).resolve())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

    out_root = Path(a.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    master = {"status": "running", "model": model, "tracks": [], "started_at": time.strftime("%Y-%m-%dT%H:%M:%S")}

    import torch
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationParams, GenerationConfig, generate_music

    master["torch_version"] = torch.__version__
    master["cuda_available"] = torch.cuda.is_available()
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")

    load_start = time.perf_counter()
    dit = AceStepHandler()
    status, ok = dit.initialize_service(
        project_root=str(Path(a.project_root).resolve()),
        config_path=model["config_path"],
        device=model["device"],
        use_flash_attention=False,
        compile_model=False,
        offload_to_cpu=True,
        offload_dit_to_cpu=True,
        quantization=model["quantization"],
    )
    master["load_seconds"] = round(time.perf_counter() - load_start, 3)
    master["load_status"] = str(status)
    if not ok:
        raise RuntimeError(str(status))
    master["quantization_actual"] = getattr(dit, "quantization", None)

    for t in tracks:
        rec = {
            "id": t["id"],
            "function": t["function"],
            "duration_requested": t["duration"],
            "bpm": t["bpm"],
            "keyscale": t["keyscale"],
            "seed": t["seed"],
            "caption": t["caption"],
            "status": "failed",
            "fallback_applied": False,
        }
        track_dir = out_root / "raw" / t["id"]
        existing = find_wav(track_dir) if track_dir.is_dir() else None
        if existing and not a.force:
            rec.update({"status": "reused", "wav": str(existing), "note": "existing file kept"})
            master["tracks"].append(rec)
            continue

        def attempt(duration):
            torch.cuda.reset_peak_memory_stats()
            params = GenerationParams(
                caption=t["caption"],
                lyrics="[Instrumental]",
                instrumental=True,
                duration=duration,
                bpm=t["bpm"],
                keyscale=t["keyscale"],
                timesignature="4",
                inference_steps=model["inference_steps"],
                seed=t["seed"],
                guidance_scale=model["guidance_scale"],
                thinking=False,
                use_cot_metas=False,
                use_cot_caption=False,
                use_cot_language=False,
            )
            config = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[t["seed"]], audio_format="wav")
            gen_start = time.perf_counter()
            result = generate_music(dit, LLMHandler(), params, config, save_dir=str(track_dir))
            rec["generation_seconds"] = round(time.perf_counter() - gen_start, 3)
            rec["torch_peak_allocated_mib"] = round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)
            rec["torch_peak_reserved_mib"] = round(torch.cuda.max_memory_reserved() / 2 ** 20, 1)
            rec["params"] = asdict(params)
            if not result.success or not result.audios:
                raise RuntimeError(result.error or result.status_message)
            wav = find_wav(track_dir)
            if not wav:
                raise RuntimeError("no wav produced")
            rec.update({"status": "success", "wav": str(wav), "duration_actual_requested": duration})

        try:
            attempt(t["duration"])
        except Exception as e:
            rec["first_error"] = f"{type(e).__name__}: {e}"
            rec["first_traceback"] = traceback.format_exc()
            if t["duration"] > 60:
                rec["fallback_applied"] = True
                rec["fallback_reason"] = "90s attempt failed; one reasoned retry at 60s"
                try:
                    attempt(60)
                    rec["duration_fallback_to"] = 60
                    rec["status"] = "success_fallback_60s"
                except Exception as e2:
                    rec["second_error"] = f"{type(e2).__name__}: {e2}"
                    rec["second_traceback"] = traceback.format_exc()
            # keep going to next track
        finally:
            try:
                torch.cuda.empty_cache()
            except Exception:
                pass
        master["tracks"].append(rec)
        (out_root / "logs" / f"{t['id']}.record.json").parent.mkdir(parents=True, exist_ok=True)
        (out_root / "logs" / f"{t['id']}.record.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        log_path = Path(a.log)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")

    master["status"] = "success" if all(r["status"].startswith("success") or r["status"] == "reused" for r in master["tracks"]) else "partial"
    master["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    Path(a.log).write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": master["status"], "load_seconds": master["load_seconds"],
                      "tracks": [{k: r.get(k) for k in ("id", "status", "generation_seconds", "wav", "duration_fallback_to")} for r in master["tracks"]]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
