#!/usr/bin/env python
"""Build handoff manifest.yaml + licenses.yaml for the MyGal S0 Windows delivery.

Computes SHA256 and dimensions/duration from the actual delivered files.
All entries are test_only with quality_status=generated and license_status=pending
per the Windows task: no self-approval of author review or rights.
"""
import hashlib
import json
from pathlib import Path
import soundfile as sf
import yaml
from PIL import Image

HANDOFF = Path(r"F:\MyGal-AI\mygal-repo\handoff\windows-s0")

# (relative_path, asset_id, type, character_id, source, model_version, license_terms, license_evidence)
ENTRIES = [
    ("characters/lin-neutral.png", "SPR_TEST_A_CASUAL_NEUTRAL", "sprite", "CHR_TEST_A",
     "ComfyUI + Illustrious-XL-v0.1 txt2img (same seed 77001), u2net background removal, LANCZOS resize",
     "Illustrious-XL-v0.1.safetensors; u2net.onnx",
     "Illustrious-XL-v0.1 输出；模型许可 Fair AI Public License 1.0-SD，输出权利/发行条件待作者与许可复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("characters/lin-smile.png", "SPR_TEST_A_CASUAL_SMILE", "sprite", "CHR_TEST_A",
     "ComfyUI + Illustrious-XL-v0.1 txt2img (same seed 77001, expression tag), shared neutral alpha, resize",
     "Illustrious-XL-v0.1.safetensors; u2net.onnx",
     "Illustrious-XL-v0.1 输出，许可条件同上待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("characters/zhou-neutral.png", "SPR_TEST_B_CASUAL_NEUTRAL", "sprite", "CHR_TEST_B",
     "ComfyUI + Illustrious-XL-v0.1 txt2img (same seed 77002), u2net background removal, resize",
     "Illustrious-XL-v0.1.safetensors; u2net.onnx",
     "Illustrious-XL-v0.1 输出，许可条件待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("characters/zhou-uneasy.png", "SPR_TEST_B_CASUAL_UNEASY", "sprite", "CHR_TEST_B",
     "ComfyUI + Illustrious-XL-v0.1 txt2img (same seed 77002, uneasy tag), shared neutral alpha, resize",
     "Illustrious-XL-v0.1.safetensors; u2net.onnx",
     "Illustrious-XL-v0.1 输出，许可条件待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("characters/zhou-smile.png", "SPR_TEST_B_CASUAL_SMILE", "sprite", "CHR_TEST_B",
     "ComfyUI + Illustrious-XL-v0.1 txt2img (same seed 77002, smile tag), shared neutral alpha, resize",
     "Illustrious-XL-v0.1.safetensors; u2net.onnx",
     "Illustrious-XL-v0.1 输出，许可条件待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("backgrounds/room-day.webp", "BG_TEST_ROOM_DAY", "background", None,
     "ComfyUI + Illustrious-XL-v0.1 txt2img (seed 12042028), LANCZOS upscale to 1920x1080, webp q92",
     "Illustrious-XL-v0.1.safetensors",
     "Illustrious-XL-v0.1 输出，许可条件待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("backgrounds/room-night.webp", "BG_TEST_ROOM_NIGHT", "background", None,
     "room-day img2img night conversion (seed 12042032, denoise 0.82) + deterministic night grade, 1920x1080 webp",
     "Illustrious-XL-v0.1.safetensors",
     "Illustrious-XL-v0.1 输出，许可条件待复核 (pending_commercial_review)",
     "docs/windows/licenses/Illustrious-TERM_OF_USE.txt"),
    ("audio/daily.opus", "BGM_TEST_DAILY", "bgm", None,
     "ACE-Step 1.5 DiT turbo text2music (instrumental, seed 12042026), 48 kHz stereo, opus",
     "ACE-Step 1.5 acestep-v15-turbo (int8 weight-only)",
     "ACE-Step 1.5 生成（MIT），输出可商用但待作者复核 (pending_author_review)",
     "docs/windows/licenses/ACE-Step-MIT.txt"),
    ("audio/tape.wav", "SFX_TEST_TAPE", "sfx", None,
     "Deterministic numpy synthesis (mechanical button click), 48 kHz mono PCM16",
     "manual (numpy synthesis)",
     "自制合成音效，无第三方样本，可随 S0 内部测试包分发",
     "docs/windows/W05_W06_asset_log.md"),
    ("audio/rain.opus", "SFX_TEST_RAIN", "sfx", None,
     "Deterministic numpy synthesis (tape hiss + fine rain), 48 kHz mono opus",
     "manual (numpy synthesis)",
     "自制合成音效，无第三方样本，可随 S0 内部测试包分发",
     "docs/windows/W05_W06_asset_log.md"),
]


def sha256(p: Path) -> str:
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build():
    HANDOFF.mkdir(parents=True, exist_ok=True)
    assets, licenses = [], []
    for rel, aid, typ, chr_id, source, model, terms, evidence in ENTRIES:
        p = HANDOFF / rel
        if not p.exists():
            print(f"SKIP missing: {rel}")
            continue
        row = {"asset_id": aid, "type": typ, "relative_path": rel,
               "source": source, "model_version": model,
               "quality_status": "generated", "license_status": "pending",
               "test_only": True, "sha256": sha256(p)}
        if typ in ("sprite", "background"):
            with Image.open(p) as im:
                row["dimensions"] = list(im.size)
        if chr_id:
            row["character_id"] = chr_id
        if typ in ("bgm", "sfx"):
            info = sf.info(str(p))
            row["duration"] = round(float(info.duration), 4)
        assets.append(row)
        licenses.append({"asset_id": aid, "status": "pending", "terms": terms, "evidence": evidence})
        print(f"OK {aid}: {rel} sha={row['sha256'][:16]}...")
    (HANDOFF / "manifest.yaml").write_text(
        yaml.safe_dump({"assets": assets}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (HANDOFF / "licenses.yaml").write_text(
        yaml.safe_dump({"licenses": licenses}, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"wrote {len(assets)} assets + licenses")


if __name__ == "__main__":
    build()
