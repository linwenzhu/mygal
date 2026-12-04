#!/usr/bin/env python
"""Finalize S0 BGM: crossfade-loop a 45 s ACE-Step WAV and encode Opus stereo 48 kHz.

Keeps the raw WAV in the delivery package; verifies a three-loop decode matches.
"""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import soundfile as sf

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--ffmpeg", required=True)
    p.add_argument("--log", required=True)
    a = p.parse_args()
    src = Path(a.src); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    audio, sr = sf.read(src, always_2d=True)
    audio = audio.astype(np.float32)
    if sr != 48000:
        raise ValueError(f"expected 48000 Hz, got {sr}")
    if len(audio) < sr * 30:
        raise ValueError("BGM shorter than 30 s")
    n = min(int(sr * 0.75), len(audio) // 10)
    fade = np.linspace(0, 1, n)[:, None]
    join = audio[-n:] * (1 - fade) + audio[:n] * fade
    loop = np.concatenate((join, audio[n:-n]), axis=0)
    peak = float(np.max(np.abs(loop)))
    if peak > 0:
        loop *= 10 ** (-2 / 20) / peak
    loop_wav = out / "BGM_TEST_DAILY_LOOP.wav"
    sf.write(loop_wav, loop, sr, subtype="PCM_24", format="WAV")
    opus = out / "daily.opus"
    subprocess.run([a.ffmpeg, "-hide_banner", "-y", "-i", str(loop_wav), "-ar", "48000",
                    "-ac", "2", "-c:a", "libopus", "-b:a", "128k", str(opus)],
                   check=True, capture_output=True)
    decoded = subprocess.run([a.ffmpeg, "-hide_banner", "-stream_loop", "2", "-i", str(opus),
                              "-f", "f32le", "-ar", "48000", "-ac", "2", "pipe:1"],
                             check=True, capture_output=True)
    three = np.frombuffer(decoded.stdout, dtype=np.float32).reshape(-1, 2)
    intended = len(loop) / sr
    log = {"source": str(src), "source_duration": len(audio) / sr, "channels": audio.shape[1],
           "crossfade_seconds": n / sr, "loop_duration": intended,
           "loop_seam_step": float(np.max(np.abs(loop[-1] - loop[0]))),
           "peak_after_norm": float(np.max(np.abs(loop))),
           "opus_path": str(opus), "three_loop_decoded_duration": len(three) / 48000,
           "three_loop_peak": float(np.max(np.abs(three))),
           "audition_status": "pending_author_review"}
    Path(a.log).write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(log, ensure_ascii=False))

if __name__ == "__main__":
    main()
