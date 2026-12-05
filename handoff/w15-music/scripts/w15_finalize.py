"""W15 finalize: loop masters, Opus 48k stereo, ffprobe/ebur128/løop-seam metrics, 3-loop decode.

Loop method: fixed 0.75 s equal-power crossfade (old S0 reference, recorded per track).
Climax keeps the natural full-length ending (no loop) as the primary deliverable.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

CROSSFADE = 0.75
# Sample peak target leaves >=2 dB true-peak headroom after lossy Opus encoding.
PEAK_DBFS = -3.0
# Loudness alignment target for dialogue-friendly BGM; sample peak capped after gain.
TARGET_LUFS = -20.0
PEAK_CAP_DBFS = -3.0
# Loop tracks: trim a near-silent model fade-out tail so the loop has no dead air.
TRIM_THRESH = 0.01  # about -40 dBFS
TRIM_MARGIN_S = 0.30


def shape_master(ffmpeg, audio, sr, master_path):
    """Peak-normalize, align integrated loudness to TARGET_LUFS, cap sample peak, write master."""
    peak = float(np.max(np.abs(audio)))
    if peak > 0:
        audio = audio * (10 ** (PEAK_DBFS / 20) / peak)
    tmp = Path(str(master_path) + ".pre.wav")
    sf.write(tmp, audio, sr, subtype="PCM_24", format="WAV")
    lufs = ebur128(ffmpeg, str(tmp))["integrated_lufs"]
    gain_db = 0.0
    if lufs is not None:
        gain_db = TARGET_LUFS - lufs
        audio = audio * (10 ** (gain_db / 20))
        peak = float(np.max(np.abs(audio)))
        cap = 10 ** (PEAK_CAP_DBFS / 20)
        if peak > cap:
            audio = audio * (cap / peak)
            gain_db -= 20 * math.log10(peak / cap)
    sf.write(master_path, audio, sr, subtype="PCM_24", format="WAV")
    try:
        tmp.unlink()
    except Exception:
        pass
    return audio, round(gain_db, 3), ebur128(ffmpeg, str(master_path))["integrated_lufs"]


def trim_trailing_silence(audio, sr):
    amp = np.max(np.abs(audio), axis=1)
    idx = np.nonzero(amp > TRIM_THRESH)[0]
    if not len(idx):
        return audio, 0.0
    end = min(len(audio), idx[-1] + 1 + int(sr * TRIM_MARGIN_S))
    trimmed = len(audio) - end
    return audio[:end], round(trimmed / sr, 4)


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, errors="replace")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ffprobe(ffprobe, path):
    out = run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]).stdout
    return json.loads(out)


def ebur128(ffmpeg, path):
    p = run([ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = p.stderr
    summary = text.split("Summary:")[-1] if "Summary:" in text else text
    def grab(pat):
        m = re.search(pat, summary)
        return float(m.group(1)) if m else None
    return {
        "integrated_lufs": grab(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU"),
        "true_peak_db": grab(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS"),
    }


def decode(ffmpeg, path, loops=1):
    cmd = [ffmpeg, "-hide_banner", "-v", "error"]
    if loops > 1:
        cmd += ["-stream_loop", str(loops - 1)]
    cmd += ["-i", str(path), "-f", "f32le", "-ar", "48000", "-ac", "2", "pipe:1"]
    raw = run(cmd).stdout.encode("latin-1", "ignore") if False else subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def analyze_loop(arr, sr=48000):
    loop_len = len(arr) // 1
    seam = float(np.max(np.abs(arr[-1] - arr[0])))
    peak = float(np.max(np.abs(arr)))
    finite = bool(np.isfinite(arr).all())
    # longest near-silence run (> -60 dBFS for both channels), in seconds
    amp = np.max(np.abs(arr), axis=1)
    silent = amp < 3e-3  # about -50 dBFS
    longest = cur = 0
    for s in silent:
        cur = cur + 1 if s else 0
        longest = max(longest, cur)
    return {"samples": int(len(arr)), "duration": round(len(arr) / sr, 4), "seam_step": seam,
            "peak": peak, "finite": finite, "longest_near_silence_s": round(longest / sr, 3),
            "dc_offset": float(np.mean(arr))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--ffmpeg", required=True)
    ap.add_argument("--ffprobe", required=True)
    ap.add_argument("--log", required=True)
    a = ap.parse_args()

    design = json.loads(Path(a.design).read_text(encoding="utf-8"))
    root = Path(a.root)
    final_dir = root / "final" / "audio"
    loop_dir = root / "loop_masters"
    final_dir.mkdir(parents=True, exist_ok=True)
    loop_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for t in design["tracks"]:
        tid = t["id"]
        wav = next(iter(sorted((root / "raw" / tid).rglob("*.wav"))), None)
        if not wav:
            results.append({"id": tid, "status": "missing_raw", "wav": None})
            continue
        audio, sr = sf.read(wav, always_2d=True)
        audio = audio.astype(np.float32)
        rec = {"id": tid, "function": t["function"], "raw_wav": str(wav), "raw_sha256": sha256(wav),
               "raw_duration": round(len(audio) / sr, 4), "sample_rate": sr, "channels": audio.shape[1],
               "raw_peak": float(np.max(np.abs(audio))), "raw_finite": bool(np.isfinite(audio).all())}

        is_climax = tid == "W15_BGM_CLIMAX"
        if is_climax:
            # natural full-length ending, peak to the shared headroom target
            out = audio.copy()
            peak = float(np.max(np.abs(out)))
            if peak > 0:
                out *= 10 ** (PEAK_DBFS / 20) / peak
            master = loop_dir / f"{tid}_NATURAL.wav"
            _, gain_db, master_lufs = shape_master(a.ffmpeg, out, sr, master)
            opus = final_dir / f"{tid}.opus"
            run([a.ffmpeg, "-hide_banner", "-y", "-i", str(master), "-ar", "48000", "-ac", "2",
                 "-c:a", "libopus", "-b:a", "128k", str(opus)])
            rec.update({"mode": "natural_end", "master_wav": str(master),
                        "master_sha256": sha256(master), "master_duration": round(len(out) / sr, 4),
                        "loudness_gain_db": gain_db, "master_lufs": master_lufs,
                        "opus_path": str(opus), "opus_sha256": sha256(opus), "crossfade_seconds": None})
        else:
            audio_loop, tail_trimmed = trim_trailing_silence(audio, sr)
            n = min(int(sr * CROSSFADE), len(audio_loop) // 10)
            fade = np.linspace(0, 1, n)[:, None]
            join = audio_loop[-n:] * (1 - fade) + audio_loop[:n] * fade
            loop = np.concatenate((join, audio_loop[n:-n]), axis=0)
            peak = float(np.max(np.abs(loop)))
            if peak > 0:
                loop *= 10 ** (PEAK_DBFS / 20) / peak
            master = loop_dir / f"{tid}_LOOP.wav"
            _, gain_db, master_lufs = shape_master(a.ffmpeg, loop, sr, master)
            opus = final_dir / f"{tid}.opus"
            run([a.ffmpeg, "-hide_banner", "-y", "-i", str(master), "-ar", "48000", "-ac", "2",
                 "-c:a", "libopus", "-b:a", "128k", str(opus)])
            rec.update({"mode": "crossfade_loop", "crossfade_seconds": round(n / sr, 4),
                        "tail_trimmed_seconds": tail_trimmed,
                        "loop_source_duration": round(len(audio_loop) / sr, 4),
                        "loudness_gain_db": gain_db, "master_lufs": master_lufs,
                        "master_wav": str(master), "master_sha256": sha256(master),
                        "master_duration": round(len(loop) / sr, 4),
                        "opus_path": str(opus), "opus_sha256": sha256(opus)})

        # probe + loudness
        probe = ffprobe(a.ffprobe, rec["opus_path"])
        fmt = probe.get("format", {})
        st = probe.get("streams", [{}])[0]
        rec["ffprobe"] = {"duration": float(fmt.get("duration", 0)), "size": int(fmt.get("size", 0)),
                          "codec": st.get("codec_name"), "sample_rate": int(st.get("sample_rate", 0)),
                          "channels": int(st.get("channels", 0)), "channel_layout": st.get("channel_layout")}
        rec["loudness"] = ebur128(a.ffmpeg, rec["opus_path"])

        # three-loop decode + seam metrics (loop tracks) / single decode (natural)
        loops = 1 if is_climax else 3
        arr = decode(a.ffmpeg, rec["opus_path"], loops)
        rec["decoded"] = analyze_loop(arr)
        if not is_climax:
            one = decode(a.ffmpeg, rec["opus_path"], 1)
            one_len = len(one)
            seams = []
            for k in range(1, loops):
                i = one_len * k
                if i < len(arr):
                    seams.append(float(np.max(np.abs(arr[i] - arr[i - 1]))))
            rec["loop_seams"] = {"boundaries": seams, "max_boundary_step": max(seams) if seams else None}
            rec["three_loop_decode_ok"] = abs(len(arr) / 48000 - loops * len(one) / 48000) < 0.05
        rec["status"] = "success"
        results.append(rec)

    Path(a.log).parent.mkdir(parents=True, exist_ok=True)
    Path(a.log).write_text(json.dumps({"tracks": results}, ensure_ascii=False, indent=2), encoding="utf-8")

    # CSV summary
    csv = ["id,mode,raw_duration,master_duration,crossfade_s,opus_codec,sample_rate,channels,integrated_lufs,true_peak_db,three_loop_decode_ok,seam_step,lower_status"]
    for r in results:
        d = r.get("decoded", {})
        csv.append(",".join(str(x) for x in [
            r["id"], r.get("mode", ""), r.get("raw_duration", ""), r.get("master_duration", ""),
            r.get("crossfade_seconds", ""), r.get("ffprobe", {}).get("codec", ""),
            r.get("ffprobe", {}).get("sample_rate", ""), r.get("ffprobe", {}).get("channels", ""),
            r.get("loudness", {}).get("integrated_lufs", ""), r.get("loudness", {}).get("true_peak_db", ""),
            r.get("three_loop_decode_ok", ""), d.get("seam_step", ""), r.get("status", ""),
        ]))
    (root / "metrics" / "W15_audio_metrics.csv").parent.mkdir(parents=True, exist_ok=True)
    (root / "metrics" / "W15_audio_metrics.csv").write_text("\n".join(csv) + "\n", encoding="utf-8")
    print(json.dumps({"tracks": [{"id": r["id"], "status": r.get("status"), "mode": r.get("mode"),
                                  "integrated_lufs": r.get("loudness", {}).get("integrated_lufs"),
                                  "true_peak_db": r.get("loudness", {}).get("true_peak_db")} for r in results]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

