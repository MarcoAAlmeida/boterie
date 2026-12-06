"""Take 4 for "Tantrum Beam" (2026-11-29), version B: a slow close-up on jah, who blows on his
fingertips, winks and gives a thumbs-up; afterwards a speech bubble "THAT WAS JUST MY WARM-UP!" is
overlaid in post (drawn here in Press Start 2P, so the text is exact). MiniMax H3 ref2va continuation
anchored on the last 22 frames of payback seed 3 (kong-cont-4/payback-s3.mp4, 533 frames), 3 seeds.

Usage: python studio/scripts/kong-finale.py   -> outputs/kong/kong-cont-4/take4-s{1,2,3}.json, bubble.png
"""
import importlib.util
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/kong/kong-cont-4"
spec = importlib.util.spec_from_file_location("kc", ROOT / "scripts/kong-continue.py")
kc = importlib.util.module_from_spec(spec); spec.loader.exec_module(kc)
SEEDS = [11235, 58132, 13455]
FONT = next((ROOT / "hub/node_modules/.pnpm").glob(
    "@fontsource+press-start-2p@*/node_modules/@fontsource/press-start-2p/files/press-start-2p-latin-400-normal.woff2"))

PROMPT = f"""subject_definitions:
{kc.SUBJECTS}
<Picture 1> is a reference for <Subject 1> only (his look and size).

summary:
[continuation] Continue exactly from the guide clip, then a slow camera push-in to a close-up of <Subject 1>'s face: he blows on his fingertips like a gunslinger, winks at the viewer and gives a big thumbs-up with a sparkle on his grin. The victory ending of a retro arcade game.

retention_analysis:
The opening frames continue the guide clip seamlessly. <Subject 1>: fully_preserved identity: huge fluffy crimson red mane, orange fur, light blue denim jacket, white t-shirt. Everything stays chunky low-resolution pixel art; when the camera moves closer the pixels simply get bigger, no new fine detail.

detailed_description:
Authentic low-resolution 8-bit pixel art, crisp square pixels, flat colours, black background.
[00:00.000-00:00.900] Continuing seamlessly from the guide clip: <Subject 1> standing on his girder, <Subject 2> knocked out on the top girder in the background.
[00:00.900-00:03.000] The camera slowly and smoothly pushes in toward <Subject 1>, centring on him, until his head and shoulders fill the lower right part of the screen; the upper left part of the screen stays empty black. <Subject 1> turns to face the viewer and blows on his fingertips like a gunslinger.
[00:03.000-00:05.000] Close-up: <Subject 1> winks at the viewer, grins, and raises a big thumbs-up beside his face; a small white pixel sparkle twinkles on his grin. He holds the pose.

overall_soundscape:
A soft whoosh as the camera moves in, a playful 8-bit blow sound, a bright "ting" on the sparkle. No voices.

non_diegetic_music:
A short cheerful chiptune outro that ends on a final chord.
"""


def take4(n, seed):
    g = kc.base(f"take4-s{n}", kc.snap(5), PROMPT, ["c2-jah.png"], seed)
    g["V"] = {"class_type": "LoadVideo", "inputs": {"file": "tail-payback-s3.mp4"}}
    g["VC"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["V", 0]}}
    p = kc.guide(g, "G0", ["104", 0], ["VC", 0], 0, audio=["VC", 1])
    g["16"] = {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": p}}
    return g


def bubble():
    """A pixel speech bubble at 3x (logical 256x192 screen), transparent outside, tail pointing down-right."""
    f = ImageFont.truetype(str(FONT), 8)
    lines = ["THAT WAS JUST", "MY WARM-UP!"]
    w = max(f.getbbox(t)[2] for t in lines) + 12
    h = 8 * len(lines) + 4 * (len(lines) - 1) + 12
    img = Image.new("RGBA", (w + 2, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((1, 1, w, h), fill="white", outline="black")
    d.rectangle((0, 2, w + 1, h - 1), outline="black")                  # chunky pixel border
    d.polygon([(w - 22, h), (w - 10, h), (w - 6, h + 8)], fill="white", outline="black")
    d.line((w - 21, h, w - 11, h), fill="white")
    for i, t in enumerate(lines):
        d.text((6, 6 + i * 12), t, font=f, fill="black")
    big = img.resize((img.width * 3, img.height * 3), Image.NEAREST)
    big.save(OUT / "bubble.png")
    return big.size


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, seed in enumerate(SEEDS, 1):
        (OUT / f"take4-s{n}.json").write_text(json.dumps({"prompt": take4(n, seed), "client_id": "boterie"}))
    (ROOT / "workflows/kong-finale-take4.api.json").write_text(json.dumps(take4(1, SEEDS[0]), indent=1))
    print("take4", kc.snap(5), "frames; bubble", bubble(), "->", OUT)
