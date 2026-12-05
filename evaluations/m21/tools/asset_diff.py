"""Measure pixel differences between fixed sprite expressions and each neutral."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops
import yaml


def compare(root):
    manifest = yaml.safe_load((root / "assets/manifest.yaml").read_text(encoding="utf-8"))
    sprites = {item["asset_id"]: item for item in manifest["assets"] if item["type"] == "sprite"}
    output = []
    for asset, item in sprites.items():
        suffix = asset.rsplit("_", 1)[-1]
        base_id = asset.removesuffix(suffix) + "NEUTRAL"
        if asset == base_id or base_id not in sprites:
            continue
        paths = [(root / sprites[key]["relative_path"]).resolve() for key in (asset, base_id)]
        if not all(path.is_relative_to(root) for path in paths):
            raise ValueError("asset path escapes the fixed runtime")
        with Image.open(paths[0]) as image, Image.open(paths[1]) as original:
            rendered, baseline = image.convert("RGBA"), original.convert("RGBA")
        alpha, base_alpha = rendered.getchannel("A"), baseline.getchannel("A")
        if rendered.size != baseline.size:
            raise ValueError(f"{asset}: dimensions differ from {base_id}")
        rgb = ImageChops.difference(rendered.convert("RGB"), baseline.convert("RGB"))
        changed = sum(value != (0, 0, 0) and opacity > 0
                      for value, opacity in zip(rgb.get_flattened_data(), alpha.get_flattened_data(), strict=True))
        output.append({
            "base": base_id, "asset": asset, "canvas": rendered.size, "alpha_bbox": alpha.getbbox(),
            "alpha_mask_identical": ImageChops.difference(alpha, base_alpha).getbbox() is None,
            "changed_visible_rgb_pixels": changed,
        })
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.runtime.resolve()), indent=2))
