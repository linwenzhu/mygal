#!/usr/bin/env python
"""Compute SHA256 for the local model/weight files used by S0 Windows production."""
import hashlib
import json
from pathlib import Path

FILES = {
    "illustrious_xl_v0_1": r"F:\MyGal-AI\models\Illustrious-XL-v0.1.safetensors",
    "u2net_onnx": r"F:\MyGal-AI\models\u2net.onnx",
    "acestep_v15_turbo": r"F:\MyGal-AI\ace-checkpoints\acestep-v15-turbo\model.safetensors",
    "acestep_vae": r"F:\MyGal-AI\ace-checkpoints\vae\diffusion_pytorch_model.safetensors",
    "qwen3_embedding_0_6b": r"F:\MyGal-AI\ace-checkpoints\Qwen3-Embedding-0.6B\model.safetensors",
}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

out = {}
for name, path in FILES.items():
    p = Path(path)
    if not p.exists():
        out[name] = {"path": path, "exists": False}
        continue
    size = p.stat().st_size
    print(f"hashing {name} ({size/2**30:.2f} GiB)...", flush=True)
    out[name] = {"path": path, "size": size, "sha256": sha256(p)}
    print(f"  {out[name]['sha256']}", flush=True)

Path(r"F:\MyGal-AI\work\s0-assets\logs\weights_sha256.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("done")
