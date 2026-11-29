"""Queues 16 image-to-image stills on a pod's ComfyUI: LumaRift's arcade screen repainted with the
jah band (4 castings x 4 denoise levels), NoobAI XL 1.0 eps. Private learning test (2026-11-28).

Usage: python studio/scripts/kong-stills.py <comfy-url> [first-number]   (prints prompt ids; files land in output/kong/)
"""
import json
import sys
import urllib.request

URL = sys.argv[1].rstrip("/")
FIRST = int(sys.argv[2]) if len(sys.argv) > 2 else 1  # resume from this number
PREFIX = "masterpiece, best quality, newest, absurdres, highres, safe, "  # profiles/sfw.md, NoobAI
# jah/anthro variant of the SFW negative (drops mammal, anthro, furry, feral), plus style guards
NEG = ("nsfw, worst quality, old, early, low quality, lowres, signature, username, logo, bad hands, "
       "mutated hands, ambiguous form, semi-anthro, photorealistic, 3d, blurry")
SCENE = ("pixel art, 8-bit, retro arcade game screenshot, single-screen platformer, sloped red steel girders, "
         "white ladders, black background, score counters at the top, ")
JAH = "chibi anthro lion with a huge crimson red fluffy mane, light blue denim jacket, red sneakers"
CASTS = {
    "A": f"giant chibi anthro brown bear on the top girder throwing drums, drums rolling down the girders, "
         f"small {JAH} running on the bottom girder",
    "B": f"giant {JAH} on the top girder throwing vinyl records, vinyl records rolling down the girders, "
         f"small chibi anthro raccoon running on the bottom girder",
    "C": f"giant chibi anthro brown bear on the top girder throwing guitar amplifiers, small girl with long brown "
         f"hair climbing a ladder, small {JAH} holding a pink party hat on the top platform",
    "D": f"giant chibi anthro raccoon on the top girder throwing barrels, barrels rolling down the girders, "
         f"small {JAH} climbing a ladder",
}
DENOISE = [0.55, 0.62, 0.70, 0.78]
SEEDS = {"A": 101, "B": 202, "C": 303, "D": 404}


def graph(pos, denoise, seed, name):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "NoobAI-XL-v1.0.safetensors"}},
        "2": {"class_type": "LoadImage", "inputs": {"image": "start-jaime.png"}},
        "3": {"class_type": "ImageScale", "inputs": {"image": ["2", 0], "upscale_method": "lanczos",
                                                      "width": 1152, "height": 864, "crop": "disabled"}},
        "4": {"class_type": "VAEEncode", "inputs": {"pixels": ["3", 0], "vae": ["1", 2]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["1", 1]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["1", 1]}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["5", 0], "negative": ["6", 0],
                                                    "latent_image": ["4", 0], "seed": seed, "steps": 28, "cfg": 5.5,
                                                    "sampler_name": "euler_ancestral", "scheduler": "normal",
                                                    "denoise": denoise}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["1", 2]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": f"kong/{name}"}},
    }


n = 0
for cast, desc in CASTS.items():
    for d in DENOISE:
        n += 1
        if n < FIRST:
            continue
        name = f"{n:02d}-{cast}-d{int(d * 100)}"
        body = json.dumps({"prompt": graph(PREFIX + SCENE + desc, d, SEEDS[cast], name), "client_id": "boterie"})
        req = urllib.request.Request(f"{URL}/prompt", data=body.encode(), headers={
            "Content-Type": "application/json", "User-Agent": "curl/8.0"})
        print(name, json.loads(urllib.request.urlopen(req).read())["prompt_id"])
