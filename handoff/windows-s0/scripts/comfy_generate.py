"""Submit a reproducible API graph, retain server history and sample total GPU use.

Run with ComfyUI portable Python. Graph may contain only built-in nodes or explicit
versioned custom nodes. No automatic model or node downloads.
"""
import argparse
import json
import pathlib
import subprocess
import threading
import time
import urllib.request


def request(base, path, data=None):
    payload = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(base + path, payload, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def run(graph_path, log_path, base="http://127.0.0.1:8188", timeout=1800):
    graph = json.loads(pathlib.Path(graph_path).read_text(encoding="utf-8-sig"))
    samples = []
    stop = threading.Event()

    def monitor():
        while not stop.is_set():
            try:
                value = subprocess.check_output([
                    "nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"
                ], text=True, creationflags=0x08000000, timeout=5)
                samples.append({"elapsed": round(time.perf_counter()-start, 3), "total_gpu_mib": int(value.strip())})
            except (OSError, ValueError, subprocess.SubprocessError):
                pass
            stop.wait(0.5)

    start = time.perf_counter()
    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    result = {"workflow": str(graph_path), "status": "failed"}
    try:
        submitted = request(base, "/prompt", {"prompt": graph, "client_id": "mygal-windows-s0"})
        result["submission"] = submitted
        prompt_id = submitted["prompt_id"]
        while time.perf_counter()-start < timeout:
            history = request(base, "/history/" + prompt_id)
            if prompt_id in history:
                result["history"] = history[prompt_id]
                status = history[prompt_id].get("status", {})
                result["status"] = status.get("status_str", "unknown")
                break
            time.sleep(1)
        else:
            raise TimeoutError("ComfyUI generation timeout; inspect /queue before retrying")
    except Exception as exc:
        result["error"] = repr(exc)
        raise
    finally:
        stop.set()
        thread.join(timeout=6)
        result["elapsed_seconds"] = round(time.perf_counter()-start, 3)
        result["gpu_peak_sampled_total_mib"] = max((s["total_gpu_mib"] for s in samples), default=None)
        result["gpu_measurement"] = "0.5s sampling, whole-device allocation including other apps; not torch peak"
        result["gpu_samples"] = samples
        pathlib.Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(log_path).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k:v for k,v in result.items() if k not in ("history", "gpu_samples")}, ensure_ascii=False))
    if result["status"] != "success":
        raise RuntimeError("Server did not report success; see recorded history")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("graph")
    parser.add_argument("log")
    parser.add_argument("--base", default="http://127.0.0.1:8188")
    args = parser.parse_args()
    run(args.graph, args.log, args.base)
