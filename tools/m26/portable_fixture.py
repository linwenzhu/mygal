"""Materialize the fixed CC0 golden package without importing either engine."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2] / "handoff/m26"


def main(out):
    protocol = ROOT / "protocol"
    for name, sha in json.loads((protocol / "lock.json").read_bytes()).items():
        if sha256((protocol / name).read_bytes()).hexdigest() != sha:
            raise ValueError("protocol snapshot differs")
    golden = ROOT / "golden"
    raw = (golden / "manifest.json").read_bytes()
    expected = (ROOT / "golden-manifest.sha256").read_text().strip()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("golden manifest differs")
    inventory = json.loads(raw)["files"]
    data = {"manifest.json": raw}
    for name, row in inventory.items():
        blob = (golden / name).read_bytes()
        if sha256(blob).hexdigest() != row["sha256"] or len(blob) != row["size"]:
            raise ValueError(f"golden file differs: {name}")
        data[name] = blob
    with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_STORED) as archive:
        for name, blob in sorted(data.items()):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, blob)
    print(sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
