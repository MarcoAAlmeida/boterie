"""King watches Bootleg Dalva train: the scene after "The comic page" in the training film. MiniMax H3, reference to video, 10 s.

Usage: python -X utf8 studio/scripts/king-film.py
Seen through King's eyes; King is only heard. Continues take 1 and take 2 of outputs/last-fare/bootleg-film/take/cuts (read only), each from its
last 22 frames, so the first 22 frames of a new take repeat the old one: drop them, and their sound, when joining.
Writes outputs/last-fare/king-film/in/tail-s<n>.mp4, copies of the references, and one ComfyUI job per take: after<n>-s<seed>.json.
film-run.sh copies only in/*.png to ComfyUI's input: copy in/*.mp4 there by hand.
"""
import json
import shutil
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av

film = import_module("bootleg-film")
OUT = film.ROOT / "studio/outputs/last-fare/king-film"
TAIL, FRAMES = 22, 243
LINE = "Hummm... você chuta como uma garota. Problema é... soca como uma garota."
STILLS = ["gym-1-face", "gym-2-her-front", "gym-3-her-side", "gym-4-her-three-quarter-back", "gym-5-her-back"]

PROMPT = f"""subject_definitions:
<Subject 1> is the woman whose face comes from <Picture 1> and whose clothes and hair come from <Picture 2>, <Picture 3>, <Picture 4> and <Picture 5>: jet-black 1950s waves to the shoulder, a plain matte black mask band with almond eyeholes, a belted black leather jacket over a charcoal turtleneck, thin fitted dark oxblood-red leather gloves, slim charcoal trousers, tall shiny black boots.
<Subject 2> is the unseen watcher whose eyes are the camera: a woman with a low, husky, amused voice, only heard, never in the picture.

summary:
[video continuation + reference generation] One continuous first-person shot in the same hand-inked comic style and the same warehouse gym: <Subject 2> watches <Subject 1> after her training, walks slowly closer and mocks her in Portuguese; <Subject 1> stops smiling and turns to face her.

retention_analysis:
<Subject 1>: fully_preserved - the same face, mask, hair, jacket, gloves, trousers and boots in every frame.
The gym, its ring, bag, crates and light: fully_preserved - as in the opening frames, staying in their places.
The drawing style: fully_preserved - a moving comic drawing with ink outlines, flat colours and solid blacks; never a photograph, never 3D.

detailed_description:
The whole video is a hand-inked 1950s pulp crime comic in motion: bold black outlines, flat blue-grey and pale yellow colours, deep solid black shadows. It is fluid traditional animation, with no text and no other people in the picture.
It is one unbroken shot with no cuts, seen through the eyes of <Subject 2>, at standing eye height, with the slight sway of breathing.
[Shot 1] It continues from the opening frames: <Subject 1> stands in her guard, looking back over her shoulder at us with a half smile, the bag swinging to rest. Until 00:02.000 nobody speaks; we only watch her.
From 00:02.000 the view moves towards her in slow, unhurried steps, swaying a little with each one. <Subject 2> (S1) says, off screen, low and teasing: <d>[Portuguese] {LINE}</d> She pauses in the middle, before the last words. The lips of <Subject 1> stay closed: she only listens.
As the last words are heard, the half smile of <Subject 1> fades. Her eyes narrow behind the mask. She turns round on her boots to face us, squares her shoulders and raises her red gloved fists, looking straight into our eyes. The view stops two steps from her and holds. Her body keeps its proportions, and her boots meet the floor firmly with no sliding.

overall_soundscape:
A large empty hall with a long echo. The chain creaks as the bag comes to rest; slow heels on concrete, close to us; the voice of <Subject 2>, near and clear; then the creak of leather as fists are raised.

non_diegetic_music:
No music.
"""

# In the first takes her lips moved with King's words. Here she has her back to us while King speaks.
a = PROMPT.index("[Shot 1] It continues")
b = PROMPT.index("overall_soundscape:")
BACK = PROMPT[:a] + f"""[Shot 1] It continues from the opening frames: <Subject 1> looks back over her shoulder at us with a half smile. By 00:01.500 she dismisses us: her smile closes, she turns her head away and faces the heavy bag, her back to us, so that we see only the black waves of her hair, the knot of the mask and the back of the leather jacket. She rests one red glove on the bag to still it.
From 00:02.000 to 00:07.500 she stays with her back to us and her face is not visible at all. The view moves towards her in slow, unhurried steps, swaying a little with each one. <Subject 2> (S1), the only person who speaks, says off screen, close to us, low and teasing: <d>[Portuguese] {LINE}</d> At the first words the shoulders of <Subject 1> stiffen; at the pause her glove slowly closes into a fist on the leather.
From 00:07.500, when the voice has finished and there is silence, she turns round on her boots to face us, squares her shoulders and raises her red gloved fists. Her mouth is firmly shut, jaw set, not smiling, eyes narrow behind the mask, looking straight into our eyes. The view stops two steps from her and holds. She never says a word. Her body keeps its proportions, and her boots meet the floor firmly with no sliding.

""" + PROMPT[b:]
BACK = BACK.replace("<Subject 1> stops smiling and turns to face her.", "<Subject 1>, silent, has her back turned, then turns to face her with raised fists.")


def tail(n):
    """The last frames of an accepted take, as a small film of its own"""
    src = film.ROOT / f"studio/outputs/last-fare/bootleg-film/take/cuts/s{n}.mp4"
    frames = [f.to_image() for f in av.open(str(src)).decode(video=0)][-TAIL:]
    with av.open(str(OUT / f"in/tail-s{n}.mp4"), "w") as c:
        v = c.add_stream("libx264", rate=24, options={"crf": "8"})
        v.width, v.height, v.pix_fmt = film.W, film.H, "yuv420p"
        for i, im in enumerate(frames):
            f = av.VideoFrame.from_image(im)
            f.pts, f.time_base = i, Fraction(1, 24)
            c.mux(v.encode(f))
        c.mux(v.encode())


def job(n, seed, prompt):
    names = [f"{s}.png" for s in STILLS]
    g = film.job("behind", seed, names)
    g["104"]["inputs"] |= {"prompt": prompt, "length": FRAMES}
    g["V"] = {"class_type": "LoadVideo", "inputs": {"file": f"tail-s{n}.mp4"}}
    g["VC"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["V", 0]}}
    g["G0"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["104", 0], "latent": ["104", 1], "vae": ["11", 0], "image": ["VC", 0], "frame_idx": 0}}
    g["16"]["inputs"]["conditioning"] = ["G0", 0]
    g["92"]["inputs"]["filename_prefix"] = f"video/king-after{n}-{seed}"
    return g


if __name__ == "__main__":
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    for s in STILLS:
        shutil.copy(film.OUT / "in" / f"{s}.png", OUT / "in")
    for n in (1, 2):
        tail(n)
        for k, seed in enumerate(film.SEEDS, 1):
            (OUT / f"after{n}-s{k}.json").write_text(json.dumps(job(n, seed, PROMPT if k == 1 else BACK), indent=1, ensure_ascii=False), "utf-8", newline="\n")
    print("4 takes ->", OUT)
