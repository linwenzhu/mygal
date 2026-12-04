"""Build minimal Illustrious text-to-image or masked-expression API workflows."""
import argparse
import json
from pathlib import Path


def graph(prompt, prefix, seed=12042026, width=640, height=960, image=None, mask=None, denoise=1.0):
    g = {
        "1": {"class_type":"CheckpointLoaderSimple", "inputs":{"ckpt_name":"Illustrious-XL-v0.1.safetensors"}},
        "2": {"class_type":"CLIPTextEncode", "inputs":{"clip":["1",1], "text":prompt}},
        "3": {"class_type":"CLIPTextEncode", "inputs":{"clip":["1",1], "text":"worst quality, low quality, watermark, text, signature, logo, multiple views, extra fingers, bad hands, cropped head, child"}},
        "4": {"class_type":"EmptyLatentImage", "inputs":{"width":width,"height":height,"batch_size":1}},
        "5": {"class_type":"KSampler", "inputs":{"model":["1",0],"positive":["2",0],"negative":["3",0],"latent_image":["4",0],"seed":seed,"steps":26,"cfg":5.5,"sampler_name":"euler_ancestral","scheduler":"normal","denoise":denoise}},
        "6": {"class_type":"VAEDecode", "inputs":{"samples":["5",0],"vae":["1",2]}},
        "7": {"class_type":"SaveImage", "inputs":{"images":["6",0],"filename_prefix":prefix}},
    }
    if image:
        if not mask:
            raise ValueError("masked edit requires a mask image")
        g["8"] = {"class_type":"LoadImage", "inputs":{"image":image}}
        g["9"] = {"class_type":"LoadImage", "inputs":{"image":mask}}
        g["10"] = {"class_type":"ImageToMask", "inputs":{"image":["9",0],"channel":"red"}}
        g["4"] = {"class_type":"VAEEncodeForInpaint", "inputs":{"pixels":["8",0],"vae":["1",2],"mask":["10",0],"grow_mask_by":6}}
        # Final pixel composite guarantees preservation outside the supplied mask.
        g["11"] = {"class_type":"ImageCompositeMasked", "inputs":{"destination":["8",0],"source":["6",0],"mask":["10",0],"x":0,"y":0,"resize_source":False}}
        g["7"]["inputs"]["images"] = ["11",0]
    return g


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--prompt",required=True)
    p.add_argument("--prefix",required=True)
    p.add_argument("--seed",type=int,default=12042026)
    p.add_argument("--width",type=int,default=640)
    p.add_argument("--height",type=int,default=960)
    p.add_argument("--image")
    p.add_argument("--mask")
    p.add_argument("--denoise",type=float,default=1.0)
    a=p.parse_args()
    target=Path(a.out)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(graph(a.prompt,a.prefix,a.seed,a.width,a.height,a.image,a.mask,a.denoise),indent=2),encoding="utf-8")
