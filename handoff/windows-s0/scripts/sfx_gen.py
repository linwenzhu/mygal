#!/usr/bin/env python
"""Synthesize S0 SFX: cassette tape button click (WAV PCM16) and recorded light rain (Opus).

Deterministic numpy/FFT synthesis (no external samples), documented in the acceptance report.
- SFX_TEST_TAPE: 48 kHz mono, <=0.25 s neutral mechanical button click.
- SFX_TEST_RAIN: 48 kHz mono, ~2.5 s tape hiss -> fine rain with slight variation, pre-mixed
  quiet like a nearby small speaker, no thunder/voice/music/keys.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000

def _band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    m = (f >= lo) & (f <= hi)
    return np.fft.irfft(X * m, n=len(x))

def _lp(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    m = f <= cutoff
    return np.fft.irfft(X * m, n=len(x))

def env_exp(n, attack=0.002, decay=0.05):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-6), 0, 1)
    d = np.exp(-t / max(decay, 1e-6))
    return a * d

def tape_click(seed=21):
    rng = np.random.default_rng(seed)
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    click = _band(noise, 1800, 6000) * env_exp(n, 0.001, 0.018)
    clack = _band(noise, 2200, 3600) * env_exp(n, 0.0015, 0.03)
    thump = (np.sin(2 * np.pi * 160 * t) * 0.6 + np.sin(2 * np.pi * 95 * t) * 0.4) * env_exp(n, 0.002, 0.045)
    sig = 0.55 * click + 0.35 * clack + 0.45 * thump
    sig *= np.clip(1.0 - (t - 0.18) / 0.04, 0, 1)
    sig = _lp(sig, 9000)
    peak = np.max(np.abs(sig))
    sig = sig / max(peak, 1e-9) * 0.86
    return sig.astype(np.float32)

def rain(seed=7, duration=2.5):
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    t = np.arange(n) / SR
    hiss = _band(rng.standard_normal(n), 3500, 9000) * 0.10
    hiss *= np.clip(1.0 - t / 0.35, 0, 1)
    rain_body = _band(rng.standard_normal(n), 700, 7000)
    mod = 0.85 + 0.15 * np.sin(2 * np.pi * 0.7 * t + 0.3) + 0.06 * np.sin(2 * np.pi * 1.9 * t + 1.1)
    rain_body *= mod
    sparkle = _band(rng.standard_normal(n), 5000, 11000) * 0.08
    rain_body += sparkle
    rain_body *= np.clip((t - 0.12) / 0.28, 0, 1)
    mix = hiss + rain_body
    mix = _lp(mix, 11000)
    mix *= np.clip(t / 0.02, 0, 1) * np.clip((duration - t) / 0.06, 0, 1)
    peak = np.max(np.abs(mix))
    mix = mix / max(peak, 1e-9) * 0.28
    return mix[:n].astype(np.float32)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--log", required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log = {}

    tape = tape_click()
    tape_path = out / "tape.wav"
    sf.write(tape_path, tape, SR, subtype="PCM_16", format="WAV")
    log["SFX_TEST_TAPE"] = {"path": str(tape_path), "duration": round(len(tape) / SR, 4),
                            "peak": float(np.max(np.abs(tape))), "format": "wav PCM_16", "channels": 1}

    r = rain()
    rain_path = out / "rain.opus"
    sf.write(rain_path, r, SR, format="OGG", subtype="OPUS")
    log["SFX_TEST_RAIN"] = {"path": str(rain_path), "duration": round(len(r) / SR, 4),
                            "peak": float(np.max(np.abs(r))), "format": "opus (ogg container)",
                            "channels": 1, "sample_rate": SR}
    Path(a.log).write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(log, ensure_ascii=False))

if __name__ == "__main__":
    main()
