"""W11 dependency due diligence: measure download and installed sizes without installing.

Reads the pip dry-run report for the checked package set, then (if wheels were
downloaded by the companion command) sums wheel archive sizes and uncompressed
sizes. Also sums the Impact Pack checkout size from the GitHub tree JSON.
"""
import json
import zipfile
from pathlib import Path

DEPS = Path(r"F:\MyGal-AI\work\w11-deps")
WHEELS = DEPS / "wheels"


def wheels_report():
    files = sorted(WHEELS.glob("*.whl")) if WHEELS.is_dir() else []
    rows = []
    total_archive = 0
    total_unpacked = 0
    for path in files:
        with zipfile.ZipFile(path) as archive:
            unpacked = sum(info.file_size for info in archive.infolist())
        total_archive += path.stat().st_size
        total_unpacked += unpacked
        rows.append({
            "file": path.name,
            "bytes_downloaded": path.stat().st_size,
            "bytes_unpacked": unpacked,
        })
    return {
        "wheel_count": len(files),
        "download_mib": round(total_archive / 1048576, 1),
        "installed_mib": round(total_unpacked / 1048576, 1),
        "wheels": rows,
    }


def impact_pack_tree():
    spill = Path(
        r"C:\Users\86155\AppData\Local\Temp\dsh-spill-9k1uJB\session-20707851a6b1\3ecbef76bc9b-web_fetch.txt"
    )
    if not spill.exists():
        return None
    text = spill.read_text(encoding="utf-8", errors="replace")
    start = text.find('{"sha":"7185cc')
    if start < 0:
        start = text.find("{")
    end = text.rfind("}")
    payload = json.loads(text[start:end + 1])
    blobs = [entry for entry in payload["tree"] if entry["type"] == "blob"]
    total = sum(entry["size"] for entry in blobs)
    by_top = {}
    for entry in blobs:
        top = entry["path"].split("/")[0] if "/" in entry["path"] else "(root)"
        by_top[top] = by_top.get(top, 0) + entry["size"]
    return {
        "tree_sha": payload["sha"],
        "blob_count": len(blobs),
        "checkout_mib": round(total / 1048576, 1),
        "checkout_bytes": total,
        "largest_dirs_mib": {key: round(value / 1048576, 1) for key, value in sorted(
            by_top.items(), key=lambda item: -item[1])[:12]},
    }


def dry_run_report():
    report = json.loads((DEPS / "report_minimal.json").read_text(encoding="utf-8"))
    return [
        {"name": item["metadata"]["name"], "version": item["metadata"]["version"]}
        for item in report["install"]
    ]


def main():
    result = {
        "dry_run_would_install": dry_run_report(),
        "pip_wheels": wheels_report(),
        "impact_pack_checkout": impact_pack_tree(),
    }
    (DEPS / "size_analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "pip_wheels"}, ensure_ascii=False, indent=2))
    print(json.dumps({key: value for key, value in result["pip_wheels"].items() if key != "wheels"}, indent=2))
    for row in result["pip_wheels"]["wheels"]:
        print(row["file"], row["bytes_downloaded"], row["bytes_unpacked"])


if __name__ == "__main__":
    main()
