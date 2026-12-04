"""Shared ComfyUI API runner with wall time, GPU and RAM peak sampling.

Node graphs are submitted verbatim; the full /history response and the produced
file are retained. No automatic model or custom-node downloads are performed by
this runner.
"""
import ctypes
import json
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def ram_used_mib():
    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    return round((status.ullTotalPhys - status.ullAvailPhys) / (1024 * 1024))


def gpu_used_mib():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True,
            creationflags=0x08000000,
            timeout=5,
        )
        return int(out.strip().splitlines()[0])
    except (OSError, ValueError, subprocess.SubprocessError, IndexError):
        return None


def request(path, data=None, timeout=120):
    payload = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(BASE + path, payload, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def run_graph(graph, log_path, label, timeout=1800, poll=1.0):
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    samples = []
    stop = threading.Event()

    def monitor():
        while not stop.is_set():
            samples.append({
                "t": round(time.perf_counter() - start, 2),
                "gpu_mib": gpu_used_mib(),
                "ram_mib": ram_used_mib(),
            })
            stop.wait(0.5)

    start = time.perf_counter()
    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    result = {"label": label, "status": "failed", "graph": graph}
    try:
        submitted = request("/prompt", {"prompt": graph, "client_id": "mygal-w11"})
        result["submission"] = submitted
        prompt_id = submitted["prompt_id"]
        history = {}
        while time.perf_counter() - start < timeout:
            history = request("/history/" + prompt_id)
            if prompt_id in history:
                break
            time.sleep(poll)
        if prompt_id not in history:
            raise TimeoutError("ComfyUI generation timeout")
        result["history"] = history[prompt_id]
        status = history[prompt_id].get("status") or {}
        result["server_status"] = status.get("status_str")
        result["completed"] = status.get("completed")
        outputs = history[prompt_id].get("outputs") or {}
        images = []
        for node_out in outputs.values():
            images.extend(node_out.get("images") or [])
        result["images"] = images
        if images:
            image = images[0]
            query = urllib.parse.urlencode({
                "filename": image["filename"],
                "subfolder": image.get("subfolder", ""),
                "type": image.get("type", "output"),
            })
            with urllib.request.urlopen(BASE + "/view?" + query, timeout=120) as response:
                result["image_bytes"] = len(response.read())
        result["status"] = "success" if result["server_status"] == "success" else "failed"
    except Exception as exc:
        result["error"] = repr(exc)
    finally:
        stop.set()
        thread.join(timeout=6)
        result["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        gpus = [s["gpu_mib"] for s in samples if s["gpu_mib"] is not None]
        rams = [s["ram_mib"] for s in samples if s["ram_mib"] is not None]
        result["gpu_peak_sampled_mib"] = max(gpus) if gpus else None
        result["ram_peak_sampled_mib"] = max(rams) if rams else None
        result["gpu_idle_before_mib"] = samples[0]["gpu_mib"] if samples else None
        result["gpu_measurement"] = "0.5s nvidia-smi whole-device sampling; includes desktop/other apps"
        result["ram_measurement"] = "0.5s GlobalMemoryStatusEx whole-system sampling"
        result["samples"] = samples
        payload = {key: value for key, value in result.items() if key not in ("samples", "graph")}
        log_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        result["log_path"] = str(log_path)
    if result["status"] != "success":
        raise RuntimeError(f"{label}: {result.get('server_status')} {result.get('error', '')}")
    return result


def download_output(result, destination):
    image = result["images"][0]
    query = urllib.parse.urlencode({
        "filename": image["filename"],
        "subfolder": image.get("subfolder", ""),
        "type": image.get("type", "output"),
    })
    with urllib.request.urlopen(BASE + "/view?" + query, timeout=120) as response:
        data = response.read()
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    Path(destination).write_bytes(data)
    return destination
