"""Scene 1 of Bootleg Dalva's training film (characters/nina/bootleg/training-film.md): MiniMax H3, reference to video, 15 s in one take.

Usage: python -X utf8 studio/scripts/bootleg-film.py <marks.json>     marks of the studio run bootleg-gym (studio-run.py marks)
Writes outputs/last-fare/bootleg-film/in/*.png and one ComfyUI job per take, outputs/last-fare/bootleg-film/<plan>-s<n>.json.
Two camera plans (Marco: less obvious angles, follow her punches from behind, circle round her): "behind" starts over her shoulder,
"cuts" is six shots (above, below, her straining face) and starts on the opening still, pinned to frame 0. The other pictures are references. Sizes: 864x480, 362 frames at 24 fps (17k+5).
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio/outputs/last-fare/bootleg-film"
STILLS = ROOT / "studio/outputs/last-fare/bootleg-gym"
FACE = ROOT / "studio/outputs/last-fare/bootleg-art-references/bust-guard.png"
W, H, FRAMES, SEEDS = 864, 480, 362, [627367481, 104729]
ORDER = ["open-gloves", "her-front", "her-side", "her-three-quarter-back", "her-back", "gym-front", "gym-side", "open-kick"]

SUBJECTS = """subject_definitions:
<Subject 1> is the woman whose face comes from <Picture 2> and whose clothes and hair, seen from the front, side, three-quarter back and back, come from <Picture 3>, <Picture 4>, <Picture 5> and <Picture 6>: jet-black 1950s waves to the shoulder, a plain matte black mask band with almond eyeholes, knotted behind her head, a belted black leather jacket over a charcoal turtleneck, dark oxblood-red leather gloves, slim charcoal trousers, tall shiny black boots.
<Subject 2> is the abandoned warehouse gym in <Picture 1>, <Picture 7> and <Picture 8>: one heavy leather punching bag on a chain, an old boxing ring, crates, cracked concrete, tall broken skylights with shafts of pale yellow light and dust.
<Subject 3> is the drawing style of all the pictures: a hand-inked 1950s pulp crime comic, bold black ink outlines, flat colours, solid black shadows.
<Picture 9> shows the pose and energy of the kick near the end of [Shot 1].
"""
KEEP = """
retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - the same face, mask, hair, jacket, belt, gloves, trousers and boots from every side, in every frame.
<Subject 2> (appears in [Shot 1]): fully_preserved - the same single bag, ring, crates and skylights, staying in their places as the camera moves round.
<Subject 3> (appears in [Shot 1]): fully_preserved - the whole film is a moving comic drawing, with ink outlines, flat colours and solid blacks; never a photograph, never 3D.
<Picture 9> ([Shot 1] kick): weak_reference - the pose of the kick.
"""
STYLE = """
detailed_description:
The whole video is a hand-inked 1950s pulp crime comic in motion: bold black outlines of varying weight, flat blue-grey and pale yellow colours, deep solid black shadows, a little print grain. It is fluid traditional animation, with no text and no other people. """
SOUND = """
overall_soundscape:
A large empty hall with a long echo. Leather creaks as the gloves are pulled tight. Dull, heavy thuds as each punch lands, sharp breaths out with each strike, boots scraping and stepping on concrete, the chain rattling as the bag swings, two deep impacts for the kicks, then her slow breathing and the chain creaking to rest.

non_diegetic_music:
No music.
"""
BODY = "Every punch starts from her hips and feet. Her body keeps its proportions, and her boots meet the floor firmly with no sliding. "
# plan: (is the opening still the first frame?, summary, shot)
PLANS = {
    "behind": (False, """
summary:
[reference generation] One continuous 15-second shot in the inked comic style of <Subject 3>: the camera starts behind the shoulder of <Subject 1> as she trains alone in <Subject 2>, follows her punches from behind into the heavy bag, and circles all the way round her through her kicks, back to where it began.
""", """It is one unbroken shot with no cuts: the camera prowls round her in one full circle, always moving the same way, counter-clockwise, close to her body.
[Shot 1] The scene opens directly behind <Subject 1>, close over her right shoulder and a little below it. The back of her head fills the left of the frame: black waves, the knot of the mask, the turned-up collar of the leather jacket. Beyond her, in a shaft of pale yellow light in <Subject 2>, hangs the heavy bag. Until 00:02.500 she raises her oxblood-red gloves into view and pulls one tight; her shoulders rise and settle.
From 00:02.500 to 00:07.000 she punches, and the camera follows each punch from behind, travelling forward along her arm with it: jab, the red glove shoots away from us and lands on the leather, the bag jolts; jab again; then a hard cross, her back and shoulders twisting, the jacket creasing, dust bursting off the bag towards the light. Between punches the camera sinks to hip height and slides to the left behind her back, the ring and tall windows sweeping past.
From 00:07.000 to 00:10.000 the camera comes round her left side, low, looking up at her profile against the broken skylights, as she throws a hook; then it passes behind the swinging bag, which wipes the frame black for an instant, and pushes in on her masked face: teeth clenched, brow tight, a drop of sweat on her cheek, a hard breath out as she strikes.
From 00:10.000 to 00:13.000 the camera drops almost to the floor and keeps circling to her right side. She pivots on her left boot and drives a high side kick over the camera into the bag, her leg fully extended as in <Picture 9>, the shiny boot large in the foreground; the bag flies away on its chain.
From 00:13.000 to the end the camera rises high above her, looking down at her long shadow in the pool of light, and closes the circle behind her. She lands, back in her guard, breathing, and turns her head over her shoulder towards us with a small, confident half smile, the bag still swinging beyond her. """ + BODY),
    "cuts": (True, """
summary:
[keyframe completion + reference generation] A 15-second training sequence in six shots in the inked comic style of <Subject 3>, starting on <Picture 1>: <Subject 1> tightens her gloves and works the heavy bag in <Subject 2>, seen from behind, from above, from below and in a close-up of her straining face, ending on a high kick.
""", """Six shots with hard cuts on the impacts, like the panels of a comic page; every shot has a bold, unusual angle and a moving camera that keeps circling her in the same direction.
[Shot 1] The shot begins from <Picture 1>. <Subject 1> stands beside the heavy bag in <Subject 2>, eyes down, pulling her oxblood-red gloves tight. The camera slides quickly round her side towards her back.
[Shot 2] At 00:02.500, the shot cuts to directly behind her, close over her right shoulder: the knot of the mask, the black waves of her hair and the collar of the leather jacket in the foreground, the bag beyond her in a shaft of pale yellow light. She punches, and the camera follows each punch from behind, travelling forward along her arm: jab, jab, a hard cross. The glove lands on the leather, the bag jolts, dust bursts off it.
[Shot 3] At 00:06.000, the shot cuts to a view from high above, looking straight down from the steel beam past the chain: <Subject 1> and the bag in a round pool of light on the cracked floor, her long black shadow turning with her as she circles the bag and hooks it from the side. The camera turns slowly overhead.
[Shot 4] At 00:08.500, the shot cuts to an extreme close-up of her masked face, filling the frame, three-quarter view: teeth clenched, brow tight, eyes burning through the almond eyeholes, sweat on her cheek, a lock of black hair falling loose. Her face jolts with the effort of each blow and she breathes out hard; the red glove flashes past the camera.
[Shot 5] At 00:10.500, the shot cuts to a view from floor level, looking steeply up at her against the broken skylights. She pivots on her left boot and drives a high side kick over the camera into the bag, her leg fully extended as in <Picture 9>, the shiny boot large in the foreground; the bag flies away on its chain, dust pouring through the light.
[Shot 6] At 00:13.000, the shot cuts to behind her at three quarters, at hip height. She lowers her leg with control and settles into her guard, breathing, the bag still swinging beyond her. She turns her head over her shoulder towards us with a small, confident half smile as the camera comes to rest. """ + BODY),
    "intro": (False, """
summary:
[reference generation] A 10-second introduction in the inked comic style of <Subject 3>, one unbroken shot: from close behind the head of <Subject 1>, the camera follows a run of brutally strong punches into the heavy bag in <Subject 2>, then swings round to her face, sweat pouring from her brow.
""", """It is one unbroken shot with no cuts; the camera is handheld-close and shakes with every impact.
[Shot 1] The scene opens close behind the head of <Subject 1>, in <Subject 2>: the knot of the mask, the damp black waves of her hair and the shoulders of the leather jacket fill the foreground, the heavy bag waits beyond her in a shaft of pale yellow light. Until 00:01.500 she rolls her shoulders, lifts her fists and sinks her weight into her legs. Her gloves are her own thin, fitted oxblood-red leather gloves, with separate fingers and visible knuckles, never boxing gloves.
From 00:01.500 to 00:05.500 she hits with her full weight, and every punch is a heavy, violent blow: her back foot drives off the floor, hips and shoulders whip round, and the fist sinks deep into the leather. A right cross folds the bag in the middle and throws it back on its chain; a left hook stops it dead and bends it sideways; another cross, harder, bursts a seam and sand sprays into the light. The camera follows each punch from behind along her arm and jolts at the impact; thick black impact lines flash round the fist, dust jumps off the bag, drops of sweat fly from her hair.
From 00:05.500 to 00:08.500 the camera swings fast round her left side without stopping, past her shoulder and along her arm, and pushes in to a close-up of her masked face while she keeps punching: teeth clenched, nostrils wide, brow deeply furrowed above the mask. Sweat runs from her brow and hairline in big, shining inked drops, down over the black mask and along her cheek and jaw; at each blow her head snaps and the drops are flung off into the yellow light.
From 00:08.500 to the end she lands one last enormous right, the hardest of all: the red glove crosses the picture, the chain cracks and the bag flies out of the frame. She holds the punch, breathing hard, one drop of sweat falling from her brow past her burning eyes. The camera comes to rest on her face. """ + BODY),
}
FRAMES_OF = {"intro": 243}  # 10 s; the others FRAMES
TAKES = [("behind", SEEDS[0]), ("behind", SEEDS[1]), ("cuts", SEEDS[0]), ("cuts", SEEDS[1]), ("intro", SEEDS[0]), ("intro", SEEDS[1])]


def prompt(plan):
    pinned, summary, shot = PLANS[plan]
    subjects, keep = SUBJECTS, KEEP
    if plan == "intro":  # no kick in it
        subjects = "\n".join(x for x in subjects.split("\n") if "<Picture 9>" not in x)
        keep = "\n".join(x for x in keep.split("\n") if "<Picture 9>" not in x)
    if plan == "cuts":
        subjects = subjects.replace("near the end of [Shot 1]", "in [Shot 5]")
        keep = keep.replace("(appears in [Shot 1])", "(appears in [Shot 1], [Shot 2], [Shot 3], [Shot 4], [Shot 5], [Shot 6])").replace("([Shot 1] kick)", "([Shot 5] kick)")
    if pinned:
        subjects += "<Picture 1> is the first frame of [Shot 1].\n"
        keep += "<Picture 1> ([Shot 1] first frame): fully_preserved - composition, light and drawing.\n"
    return subjects + summary + keep + STYLE + shot.strip() + "\n" + (SOUND.replace("Leather creaks as the gloves are pulled tight. Dull, heavy thuds as each punch lands, sharp breaths out with each strike", "Deep, crushing thuds as each punch lands, fierce breaths out with each strike").replace("two deep impacts for the kicks, then", "one last huge impact, then") if plan == "intro" else SOUND)


def load(marks):
    picks = {}
    for m in json.loads(Path(marks).read_text("utf-8")):
        if m["verdict"] == "accept" and m["item"].startswith("picture/"):
            _, group, name = m["item"].split("/")
            picks.setdefault(group, []).append(STILLS / "s10" / group / name.removeprefix("s10-"))
    if missing := [g for g in ORDER if g not in picks]:
        sys.exit("no accepted picture for: " + ", ".join(missing))
    return picks


def job(plan, seed, names):
    ref = {f"ref_images.ref_image_{i}": [f"L{i}", 0] for i in range(len(names))}
    pin = {"G0": {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["104", 0], "latent": ["104", 1], "vae": ["11", 0], "image": ["L0", 0], "frame_idx": 0}}}
    return {
        "13": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
        "6": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_ref2va_pruned_int8_convrot.safetensors", "weight_dtype": "default"}},
        "11": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
        "24": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
        **{f"L{i}": {"class_type": "LoadImage", "inputs": {"image": n}} for i, n in enumerate(names)},
        "104": {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {"clip": ["13", 0], "vae": ["11", 0], "audio_vae": ["24", 0], "prompt": prompt(plan),
                "width": W, "height": H, "length": FRAMES_OF.get(plan, FRAMES), "ref_image_size": "match", **ref}},
        **(pin if PLANS[plan][0] else {}),
        "16": {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": ["G0" if PLANS[plan][0] else "104", 0]}},
        "15": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "17": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["6", 0], "scheduler": "simple", "steps": 20, "denoise": 1.0}},
        "14": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["15", 0], "guider": ["16", 0], "sampler": ["17", 0], "sigmas": ["9", 0], "latent_image": ["104", 1]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["11", 0]}},
        "23": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["14", 0], "vae": ["24", 0]}},
        "91": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "audio": ["23", 0], "fps": 24.0}},
        "92": {"class_type": "SaveVideo", "inputs": {"video": ["91", 0], "filename_prefix": f"video/{plan}-s{seed}", "format": "auto", "format.codec": "auto"}},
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
    for plan, seed in TAKES:
        (OUT / f"{plan}-s{SEEDS.index(seed) + 1}.json").write_text(json.dumps(job(plan, seed, names[:8] if plan == "intro" else names), indent=1), "utf-8", newline="\n")
    print(len(names), "references,", len(TAKES), "takes ->", OUT)
