"""Scene 1 of Bootleg Dalva's training film (characters/nina/bootleg/training-film.md): MiniMax H3, reference to video, 15 s in one take.

Usage: python -X utf8 studio/scripts/bootleg-film.py <marks.json>     marks of the studio run bootleg-gym (studio-run.py marks)
Writes outputs/last-fare/bootleg-film/in/*.png and one ComfyUI job per seed, outputs/last-fare/bootleg-film/take-s<n>.json.
The opening still is pinned to frame 0; the others are references. Sizes: 864x480, 362 frames at 24 fps (17k+5).
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/outputs/last-fare/bootleg-film"
STILLS = ROOT / "studio/outputs/last-fare/bootleg-gym"
FACE = ROOT / "studio/outputs/last-fare/bootleg-art-references/bust-guard.png"
W, H, FRAMES, SEEDS = 864, 480, 362, [627367481, 104729, 7919]
ORDER = ["open-gloves", "her-front", "her-side", "her-three-quarter-back", "her-back", "gym-front", "gym-side", "open-kick"]

PROMPT = """subject_definitions:
<Subject 1> is the woman in <Picture 1>, whose face comes from <Picture 2> and whose clothes and hair, seen from the front, side, three-quarter back and back, come from <Picture 3>, <Picture 4>, <Picture 5> and <Picture 6>: jet-black 1950s waves to the shoulder, a plain matte black mask band with almond eyeholes, a belted black leather jacket over a charcoal turtleneck, dark oxblood-red leather gloves, slim charcoal trousers, tall shiny black boots.
<Subject 2> is the abandoned warehouse gym in <Picture 1>, seen from other sides in <Picture 7> and <Picture 8>: a heavy leather punching bag on a chain, an old boxing ring, crates, cracked concrete, tall broken skylights with shafts of pale yellow light and dust.
<Subject 3> is the drawing style of all the pictures: a hand-inked 1950s pulp crime comic, bold black ink outlines, flat colours, solid black shadows.
<Picture 1> is the first frame of [Shot 1].
<Picture 9> shows the kick near the end of [Shot 1], for its pose and energy.

summary:
[keyframe completion + reference generation] One continuous 15-second shot in the inked comic style of <Subject 3>, starting on <Picture 1>: <Subject 1> trains alone in <Subject 2>, tightening her gloves, punching the heavy bag and ending with kicks, while the camera travels in one slow half circle around her.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - the same face, mask, hair, jacket, belt, gloves, trousers and boots from every side, in every frame.
<Subject 2> (appears in [Shot 1]): fully_preserved - the same bag, ring, crates and skylights, staying in their places as the camera moves.
<Subject 3> (appears in [Shot 1]): fully_preserved - the whole film is a moving comic drawing, with ink outlines, flat colours and solid blacks; never a photograph, never 3D.
<Picture 1> ([Shot 1] first frame): fully_preserved - composition, light and drawing.
<Picture 9> ([Shot 1] kick): weak_reference - the pose of the kick.

detailed_description:
The whole video is a hand-inked 1950s pulp crime comic in motion: bold black outlines of varying weight, flat blue-grey and pale yellow colours, deep solid black shadows, a little print grain. It is fluid traditional animation, one unbroken shot with no cuts, no text and no other people.
[Shot 1] The shot begins from <Picture 1>. <Subject 1> stands beside the heavy bag in <Subject 2>, her whole body in the frame, a shaft of pale yellow light falling on her from a broken skylight, dust drifting in it. From the first second to 00:03.000 she looks down and pulls her oxblood-red gloves tight, one, then the other, closes her fists and lifts her eyes to the bag, calm and dangerous. The camera is at chest height, close enough to keep her large in the frame, and starts to travel slowly to the right around her at a constant distance.
From 00:03.000 to 00:08.000 she raises her guard, steps in and works the bag with short, sharp boxing: jab, jab, a hard cross, a hook to the side of the bag. Every punch starts from her hips and feet; her fist lands on the leather, the bag jolts and swings on its chain, dust jumps off it, and she moves her head and feet between punches with her guard back up. The camera keeps circling: her profile, then her back at three quarters, showing the back of the leather jacket, the belt, the waves of her hair and the knot of the mask, with the boxing ring and the tall windows passing behind.
From 00:08.000 to 00:13.000 the bag swings back to her. She steps off its line, pivots on her left boot and drives a high side kick into it, her leg fully extended as in <Picture 9>; the bag flies away on its chain. She sets her foot down with control, turns with it and lands a second, spinning kick; the chain rattles and dust bursts in the light. Her body keeps its proportions, and her boots meet the floor firmly with no sliding.
From 00:13.000 to the end the camera finishes its half circle in front of her at the other side. She settles into her guard, breathing, the bag still swinging behind her, and looks straight past the camera with a small, confident half smile. The camera stops.

overall_soundscape:
A large empty hall with a long echo. Leather creaks as the gloves are pulled tight. Dull, heavy thuds as each punch lands, sharp breaths out with each strike, boots scraping and stepping on concrete, the chain rattling as the bag swings, two deep impacts for the kicks, then her slow breathing and the chain creaking to rest.

non_diegetic_music:
No music.
"""


def load(marks):
    picks = {}
    for m in json.loads(Path(marks).read_text("utf-8")):
        if m["verdict"] == "accept" and m["item"].startswith("picture/"):
            _, group, name = m["item"].split("/")
            picks.setdefault(group, []).append(STILLS / "s10" / group / name.removeprefix("s10-"))
    if missing := [g for g in ORDER if g not in picks]:
        sys.exit("no accepted picture for: " + ", ".join(missing))
    return picks


def job(seed, names):
    ref = {f"ref_images.ref_image_{i}": [f"L{i}", 0] for i in range(len(names))}
    return {
        "13": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
        "6": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_ref2va_pruned_int8_convrot.safetensors", "weight_dtype": "default"}},
        "11": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
        "24": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
        **{f"L{i}": {"class_type": "LoadImage", "inputs": {"image": n}} for i, n in enumerate(names)},
        "104": {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {"clip": ["13", 0], "vae": ["11", 0], "audio_vae": ["24", 0], "prompt": PROMPT,
                "width": W, "height": H, "length": FRAMES, "ref_image_size": "match", **ref}},
        "G0": {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["104", 0], "latent": ["104", 1], "vae": ["11", 0], "image": ["L0", 0], "frame_idx": 0}},
        "16": {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": ["G0", 0]}},
        "15": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "17": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["6", 0], "scheduler": "simple", "steps": 20, "denoise": 1.0}},
        "14": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["15", 0], "guider": ["16", 0], "sampler": ["17", 0], "sigmas": ["9", 0], "latent_image": ["104", 1]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["11", 0]}},
        "23": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["14", 0], "vae": ["24", 0]}},
        "91": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "audio": ["23", 0], "fps": 24.0}},
        "92": {"class_type": "SaveVideo", "inputs": {"video": ["91", 0], "filename_prefix": f"video/gym-s{seed}", "format": "auto", "format.codec": "auto"}},
    }


if __name__ == "__main__":
    picks = load(sys.argv[1])
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    names = []
    for i, (group, src) in enumerate([(ORDER[0], picks[ORDER[0]][0]), ("face", FACE)] + [(g, picks[g][0]) for g in ORDER[1:]]):
        im = Image.open(src).convert("RGB")
        if group == ORDER[0]:  # the pinned frame has to have the film's exact shape
            w = min(im.width, round(im.height * W / H))
            h = min(im.height, round(im.width * H / W))
            im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width + w) // 2, (im.height + h) // 2)).resize((W, H), Image.LANCZOS)
        if group == "open-kick":  # the stills have a second, still bag at the left: keep her and the bag she kicks
            im = im.crop((round(im.width * .25), 0, im.width, im.height))
        names.append(f"gym-{i}-{group}.png")
        im.save(OUT / "in" / names[-1])
    for n, seed in enumerate(SEEDS, 1):
        (OUT / f"take-s{n}.json").write_text(json.dumps(job(seed, names), indent=1), "utf-8", newline="\n")
    print(len(names), "references,", len(SEEDS), "takes ->", OUT)
