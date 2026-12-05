# W15 · GAL music generation, loop post-process and Ren'Py in-engine audition (sanitized evidence)

Non-production. Six original instrumental tracks generated once with the local ACE-Step 1.5 Turbo DiT-only recipe; audio, loop masters, the Ren'Py audition project and screenshots stay on the local machine (paths under `local_only` in `manifest.yaml`). This repo holds design/metadata, technical metrics, in-engine state logs, scripts and checksums only.

## Six tracks (all generated, no retry, no fallback)

| ID | Function | Requested | Final (loop/natural) | BPM/key | Seed |
|---|---|---|---|---|---|
| W15_BGM_DAILY | daily / light | 60 s | 57.90 s loop | 76 C Major | 1500601 |
| W15_BGM_ROMANCE | romance | 60 s | 58.09 s loop | 70 F Major | 1500602 |
| W15_BGM_SAD | sad | 60 s | 57.97 s loop | 66 A Minor | 1500603 |
| W15_BGM_TENSION | tension | 60 s | 53.21 s loop | 84 D Minor | 1500604 |
| W15_BGM_CLIMAX | emotional climax | 90 s | 90.0 s natural end | 72 D Major | 1500605 |
| W15_BGM_TITLE | main theme | 90 s | 86.77 s loop | 80 G Major | 1500606 |

- Model: `ACE-Music/Ace-Step1.5` rev `19671f406d603126926c1b7e2adc169acbcade22`, package `ace_step 1.5.0`, torch 2.7.1+cu128, int8 weight-only, CPU/DiT offload, bf16, SDPA, no compile, no language model. Model initialized once, six tracks generated serially in one process (load 15.96 s warm cache, 11.06-19.42 s per track).
- All raw WAVs are 48 kHz stereo PCM, exactly 60/90 s, finite samples, no clipping.
- Post-process: trailing near-silent model fade-out trimmed on loop tracks (DAILY 1.35 s, ROMANCE 1.16 s, SAD 1.28 s, TENSION 6.04 s, TITLE 2.48 s), fixed 0.75 s crossfade loop master, peak normalised, integrated loudness aligned to **-20.0 LUFS** for every track, sample peak capped so Opus true peak stays below **-2 dBFS** (-2.8 to -5.5 dBFS actual).
- Loop verification: three consecutive decodes per track, decoded length matches 3x, seam step 0.0003-0.0021, no near-silence gap in loop masters (max 0.074 s). CLIMAX keeps its natural ending (no loop).

## Ren'Py in-engine audition (real playback, not just workflow success)

Independent temporary project (`work/w15-music/renpy/w15_audition`), Ren'Py 8.6.2, interactive menu with six tracks + old S0 daily reference (45 s), play/pause/resume/stop/replay/fade-switch/rain-SFX toggle/quit. Automatic in-engine test (`scripts/w15_renpy_scene_script.rpy`) produced:

- `logs/W15_renpy_autotest_log.jsonl` (29 state events): every track is actually playing on the music channel (`renpy.music.get_playing`), pause/resume observed, stop observed, replay observed, fade switch observed, and the rain SFX plays on the `sound` channel while BGM keeps playing (no mutual overwrite).
- `logs/W15_renpy_endtest_log.jsonl`: CLIMAX natural end - after 92 s `get_playing` is `null`, i.e. the 90 s natural version ends and does not loop.
- 8 real engine screenshots kept locally in `work/w15-music/renpy/w15_audition/screenshots/` (contact sheet in `work/w15-music/previews/W15_renpy_audition_contact_sheet.png`).

Not verified: actual audible quality/listening (no audio capture on this host). Marked `pending_author_review`. Save/load/rollback music persistence is **not exercised** by this single-scene audition menu -> recorded as a missing item, not claimed.

## Reproduction

```
# generation (ACE-Step venv; model initialized once, serial, records each track)
F:\MyGal-AI\ace-env\Scripts\python.exe scripts\w15_generate.py ^
  --design design\W15_music_design.json --checkpoints F:\MyGal-AI\ace-checkpoints ^
  --project-root <ace-source> --out-root F:\MyGal-AI\work\w15-music ^
  --log F:\MyGal-AI\work\w15-music\logs\W15_generation.json

# finalize / metrics (work venv with numpy+soundfile+ffmpeg)
python scripts\w15_finalize.py --design design\W15_music_design.json ^
  --root F:\MyGal-AI\work\w15-music --ffmpeg <ffmpeg.exe> --ffprobe <ffprobe.exe> ^
  --log F:\MyGal-AI\work\w15-music\logs\W15_audio_finalize.json

# Ren'Py audition (author-facing interactive project)
F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\lib\py3-windows-x86_64\python.exe ^
  F:\MyGal-AI\RenPy\renpy-8.6.2-sdk\renpy.py ^
  F:\MyGal-AI\work\w15-music\renpy\w15_audition
```

## Boundaries

- No new model download, no driver/CUDA/torch change, no paid/third-party music service, no vocal/lyrics, no copyrighted reference audio.
- No large audio or model weights are uploaded to public Git; only sanitized metadata/scripts/metrics/logs.
- Aesthetic evaluation, style consistency judgement and release licensing remain with the author; agent does not declare music approved.
- Does not modify the production game or SC001/M24 materials; only `feature/s0-windows-assets` is pushed.

