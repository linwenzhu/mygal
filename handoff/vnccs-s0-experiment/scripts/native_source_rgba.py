"""Produce the native transparent source pose for S0_TEST_B with VNCCSChromaKey.

The VNCCS Step 3 emotion pipeline expects the source pose to be RGBA; the
CharacterCreator preview endpoint returns RGB on a green screen. This graph uses
VNCCS' own VNCCSChromaKey node (no external matte) and writes the RGBA source
that the native emotion run will consume.
"""
import json
import shutil
from pathlib import Path

from comfy_runner import download_output, run_graph

WORK = Path(r"F:\MyGal-AI\work\w11-experiment")
RAW = WORK / "raw"
LOGS = WORK / "logs"
COMFY_INPUT = Path(r"F:\MyGal-AI\ComfyUI_windows_portable\ComfyUI\input")


def main():
    source = RAW / "B_native_base.png"
    shutil.copy2(source, COMFY_INPUT / "w11_B_native_base.png")
    graph = {
        "1": {"class_type": "LoadImage", "inputs": {"image": "w11_B_native_base.png"}},
        "2": {"class_type": "VNCCSChromaKey",
              "inputs": {
                  "image": ["1", 0],
                  "tolerance": 0.15, "softness": 0.12, "despill_strength": 0.65,
                  "edge_width": 3, "matte_cleanup": 0.1, "foreground_recover": 0.35,
                  "edge_decontaminate": 0.75, "edge_choke": 0.08,
                  "matte_method": "screen_matte", "screen_mode": "auto",
                  "output_mode": "straight_rgba", "use_sam3_recovery_mask": False,
              }},
        "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0],
                                                    "filename_prefix": "W11/B_native_base_rgba"}},
    }
    flow = WORK / "workflows" / "B_native_source_rgba.api.json"
    flow.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
    result = run_graph(graph, LOGS / "B_native_source_rgba.log.json", "B-native-source-rgba")
    out = RAW / "B_native_base_rgba.png"
    download_output(result, out)
    print(json.dumps({"output": str(out), "elapsed": result["elapsed_seconds"],
                      "gpu_peak": result["gpu_peak_sampled_mib"],
                      "ram_peak": result["ram_peak_sampled_mib"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
