"""Option C, round 2, for "Tantrum Beam" (2026-11-29): two MiniMax H3 ref2va takes joined by
continuation, three seeds each (seed n of take 2 continues seed n of take 1).

Fixes after round 1 (jah flew several stories; the beam missed him):
- short distance: jah starts two levels below the boss, climbs ONE ladder;
- explicit game moves: small hops that just clear a drum, rung-by-rung climbing, slow camera;
- take 1 is pinned at its first frame (K1) AND its last frame (K3: jah on the girder just below the
  boss, facing it), so take 2 starts with jah exactly where the beam must hit;
- the beam is aimed at jah wherever he stands, not in a direction;
- references: a clean jah sprite (no props), the boss, the dazed pose; no picture with stray objects.

Take 2 is anchored on the last 22 frames of take 1 (clip guide at frame 0); the join drops them.
Usage: python studio/scripts/kong-continue.py   -> outputs/kong/kong-cont-2/take{1,2}-s{1,2,3}.json
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/kong/kong-cont-2"
SEEDS = [627367481, 104729, 7919]
snap = lambda s: (lambda n: n + (5 - n % 17) % 17)(max(5, round(s * 24)))   # 17k+5 frames
STYLE = ("Authentic low-resolution 8-bit pixel art, sprite-based animation with limited frames, crisp square pixels, "
         "flat colours, black background. The jaime.stream title and the score HUD stay fixed at the top. "
         "Arcade game rules: characters move at game speed, a hop is only as high as one drum, levels are changed "
         "only by climbing ladders. One continuous shot, no cuts.")
SUBJECTS = ("<Subject 1> is the lion in <Picture 2>: a small chibi pixel-art sprite with a huge fluffy crimson red mane, "
            "orange fur, a light blue denim jacket, white t-shirt, dark jeans and red sneakers, about as tall as the gap "
            "between two girders.\n"
            "<Subject 2> is the giant green muscular monster with a dark red tuft on its head, on the top girder.\n"
            "The drums are short red cylinders with white rims, stacked beside <Subject 2>; rolling, they stay red drums.")

TAKE1 = f"""subject_definitions:
{SUBJECTS}
<Picture 1> is the first frame: the top of the stage, <Subject 2> on the top girder beside its stack of red drums.
<Picture 2> is a reference for <Subject 1> only (his look and size), not a frame.
<Picture 3> is the last frame: the same top view, <Subject 1> standing on the girder just below <Subject 2>, at the right, facing it.

summary:
One continuous 10-second shot of retro 8-bit arcade platformer gameplay from <Picture 1> to <Picture 3>: <Subject 2> throws two red drums; the camera scrolls down a little to <Subject 1> two levels below; he hops over each drum as it rolls by, then climbs ONE ladder up one level, the camera scrolling back up with him, ending exactly on <Picture 3>.

retention_analysis:
<Picture 1> (first frame): fully_preserved. <Picture 3> (last frame): fully_preserved.
<Subject 1> and <Subject 2>: fully_preserved identity, size and colours. The level layout never changes.

detailed_description:
{STYLE}
[00:00.000-00:03.000] From <Picture 1>. <Subject 2> bends down, grabs a red drum from its stack with both hands, lifts it over its head and hurls it down onto the girder below; then a second one. Both drums roll along the girders.
[00:03.000-00:04.500] The camera scrolls slowly down about one level, until the girder two levels below <Subject 2> is in view, where <Subject 1> stands at the right.
[00:04.500-00:07.000] The first red drum rolls toward <Subject 1>: he makes a small hop, just high enough to clear it, and lands on the same girder; the drum rolls on under him and away. The second drum comes; another small hop, same girder.
[00:07.000-00:10.000] <Subject 1> walks to the ladder at the right and climbs it rung by rung, arms alternating, one level up. The camera scrolls slowly up with him. He steps off onto the girder just below <Subject 2> and turns to face it, as in <Picture 3>.

overall_soundscape:
8-bit effects: a grunt as the monster lifts, drum crashes, rolling rumble, two small hop blips, ladder-climbing blips. No voices.

non_diegetic_music:
Energetic retro chiptune.
"""

TAKE2 = f"""subject_definitions:
{SUBJECTS}
<Picture 1> is a reference for the top of the stage and <Subject 2>.
<Picture 2> is a reference for <Subject 1> only (his look and size).
<Picture 3> is a reference for how <Subject 1> looks at the end: knocked down, sitting dazed with yellow stars circling his head.

summary:
[continuation] Continue the arcade gameplay exactly from the guide clip, fixed camera: <Subject 2> throws a huge tantrum that shakes the whole screen, then blasts <Subject 1> point-blank with an enormous green energy beam aimed right at him; the beam hits him squarely and he ends up sitting dazed with stars circling his head.

retention_analysis:
The opening frames continue the guide clip seamlessly: same camera, same positions. <Subject 1> stays where he is when the beam fires. <Subject 1> and <Subject 2>: fully_preserved identity. The level layout and HUD never change.

detailed_description:
{STYLE}
[00:00.000-00:00.900] Continuing seamlessly from the guide clip: <Subject 1> on the girder just below <Subject 2>, facing it.
[00:00.900-00:03.000] <Subject 2> throws a furious tantrum: it stomps left, right, left, pounding its fists on its chest and roaring. Every stomp shakes the ENTIRE screen violently up and down; dust pixels fall from the girders. <Subject 1> stays where he is, flinches and covers his head with both hands.
[00:03.000-00:03.800] <Subject 2> turns its face toward <Subject 1>; its mouth glows brighter and brighter green, the screen trembling.
[00:03.800-00:05.000] It fires an ENORMOUS, thick, blinding green energy beam from its mouth, aimed straight at <Subject 1> wherever he stands; the beam hits <Subject 1> squarely in the chest and engulfs him; white-hot edges, the whole screen flashes white and shakes hard, sparks fly from <Subject 1>.
[00:05.000-00:06.500] The beam fades. <Subject 1>, scorched and smoking, sits down dazed on the same girder with a goofy grin, yellow cartoon stars circling his head, as in <Picture 3>. <Subject 2> folds its arms, smug.

overall_soundscape:
Heavy 8-bit stomp thuds with deep rumble on every shake, a roar, a rising charge-up whine, a huge laser blast with crackle, an explosion on impact, a comedic descending wah-wah.

non_diegetic_music:
The chiptune cuts out at the tantrum; a short game-over jingle at the very end.
"""


def base(prefix, length, prompt, refs, seed):
    g = {
        "13": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
                                                       "type": "minimax", "device": "default"}},
        "6": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
                                                     "weight_dtype": "default"}},
        "11": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
        "24": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
        "15": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "17": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["6", 0], "scheduler": "simple", "steps": 20, "denoise": 1.0}},
        "14": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["15", 0], "guider": ["16", 0], "sampler": ["17", 0],
                                                                 "sigmas": ["9", 0], "latent_image": ["104", 1]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["11", 0]}},
        "23": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["14", 0], "vae": ["24", 0]}},
        "91": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "audio": ["23", 0], "fps": 24.0}},
        "92": {"class_type": "SaveVideo", "inputs": {"video": ["91", 0], "filename_prefix": f"video/{prefix}",
                                                     "format": "auto", "format.codec": "auto"}},
    }
    r = {}
    for i, name in enumerate(refs):
        g[f"L{i}"] = {"class_type": "LoadImage", "inputs": {"image": name}}
        r[f"ref_images.ref_image_{i}"] = [f"L{i}", 0]
    g["104"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {
        "clip": ["13", 0], "vae": ["11", 0], "audio_vae": ["24", 0], "prompt": prompt,
        "width": 768, "height": 576, "length": length, "ref_image_size": "match", **r}}
    return g


def guide(g, key, prev, image, idx, audio=None):
    inp = {"positive": prev, "latent": ["104", 1], "vae": ["11", 0], "audio_vae": ["24", 0], "image": image, "frame_idx": idx}
    if audio:
        inp["audio"] = audio
    g[key] = {"class_type": "MiniMaxH3AddGuide", "inputs": inp}
    return [key, 0]


def take1(n, seed):
    g = base(f"take1-s{n}", snap(10), TAKE1, ["c2-k1.png", "c2-jah.png", "c2-k3.png"], seed)
    p = guide(g, "G0", ["104", 0], ["L0", 0], 0)            # first frame: K1
    p = guide(g, "G1", p, ["L2", 0], -1)                     # last frame: K3 (jah below the boss)
    g["16"] = {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": p}}
    return g


def take2(n, seed):
    g = base(f"take2-s{n}", snap(6.5), TAKE2, ["c2-k1.png", "c2-jah.png", "c2-k4.png"], seed + 1)
    g["V"] = {"class_type": "LoadVideo", "inputs": {"file": f"tail-s{n}.mp4"}}
    g["VC"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["V", 0]}}
    p = guide(g, "G0", ["104", 0], ["VC", 0], 0, audio=["VC", 1])
    g["16"] = {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": p}}
    return g


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, seed in enumerate(SEEDS, 1):
        for name, g in [("take1", take1(n, seed)), ("take2", take2(n, seed))]:
            (OUT / f"{name}-s{n}.json").write_text(json.dumps({"prompt": g, "client_id": "boterie"}))
    (ROOT / "workflows/kong-cont2-take1.api.json").write_text(json.dumps(take1(1, SEEDS[0]), indent=1))
    (ROOT / "workflows/kong-cont2-take2.api.json").write_text(json.dumps(take2(1, SEEDS[0]), indent=1))
    print("take1", snap(10), "frames; take2", snap(6.5), "frames; seeds", SEEDS, "->", OUT)
