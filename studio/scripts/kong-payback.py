"""Take 3 for "Tantrum Beam" (2026-11-29): jah gets up, shakes off the daze, has his own tantrum and
roars back a much larger golden-crimson beam that floors the monster. A MiniMax H3 ref2va
continuation anchored on the last 22 frames of the chosen video (seed 1, kong-cont-2/tantrum-s1.mp4),
three seeds. Reuses the graph helpers of kong-continue.py.

Usage: python studio/scripts/kong-payback.py   -> outputs/kong/kong-cont-3/take3-s{1,2,3}.json
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/kong/kong-cont-3"
spec = importlib.util.spec_from_file_location("kc", ROOT / "scripts/kong-continue.py")
kc = importlib.util.module_from_spec(spec); spec.loader.exec_module(kc)
SEEDS = [271828, 314159, 161803]

PROMPT = f"""subject_definitions:
{kc.SUBJECTS}
<Picture 1> is a reference for the top of the stage and <Subject 2>.
<Picture 2> is a reference for <Subject 1> only (his look and size).

summary:
[continuation] Continue the arcade gameplay exactly from the guide clip, fixed camera: <Subject 1>, who was sitting dazed, gets up, shakes off the daze, throws his own tantrum, then roars a golden-crimson energy beam twice as wide as the monster's that knocks <Subject 2> flat.

retention_analysis:
The opening frames continue the guide clip seamlessly: same camera, same positions. <Subject 1> and <Subject 2>: fully_preserved identity and size. The level layout and HUD never change.

detailed_description:
{kc.STYLE}
[00:00.000-00:00.900] Continuing seamlessly from the guide clip: <Subject 1> sitting dazed on the girder just below <Subject 2>, stars circling his head; <Subject 2> with its arms folded, smug.
[00:00.900-00:02.000] <Subject 1> gets up on his feet and shakes his head hard from side to side; his huge crimson mane whips around and the yellow stars scatter away and vanish.
[00:02.000-00:04.000] <Subject 1> throws his own tantrum, standing where he is: he stomps left, right, left and clenches his fists; his huge crimson mane flares up and glows bright gold and crimson like fire. Every stomp shakes the ENTIRE screen. <Subject 2> unfolds its arms and steps back, worried.
[00:04.000-00:05.500] <Subject 1> throws his head back and ROARS: a colossal golden and crimson energy beam, twice as wide as the monster's green beam, blasts from his mouth diagonally up to the left, aimed straight at <Subject 2>, crackling with white-hot edges and sparks; the whole screen glows gold and shakes violently.
[00:05.500-00:07.000] The beam hits <Subject 2> squarely: a huge explosion and a full white screen flash. <Subject 2> is knocked flat on its back on the top girder, smoking, cartoon stars circling its head. <Subject 1> stands tall, brushes his mane back with one hand and grins.

overall_soundscape:
8-bit effects: a dizzy warble as he gets up, heavy stomp thuds with rumble on every shake, a rising heroic charge-up, an enormous 8-bit lion roar blended with a laser blast, a huge explosion, the monster's crash.

non_diegetic_music:
Silence while he gets up, a heroic chiptune that builds during his tantrum, and a short triumphant victory fanfare at the end.
"""


def take3(n, seed):
    g = kc.base(f"take3-s{n}", kc.snap(7), PROMPT, ["c2-k1.png", "c2-jah.png"], seed)
    g["V"] = {"class_type": "LoadVideo", "inputs": {"file": "tail-final-s1.mp4"}}
    g["VC"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["V", 0]}}
    p = kc.guide(g, "G0", ["104", 0], ["VC", 0], 0, audio=["VC", 1])
    g["16"] = {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": p}}
    return g


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, seed in enumerate(SEEDS, 1):
        (OUT / f"take3-s{n}.json").write_text(json.dumps({"prompt": take3(n, seed), "client_id": "boterie"}))
    (ROOT / "workflows/kong-payback-take3.api.json").write_text(json.dumps(take3(1, SEEDS[0]), indent=1))
    print("take3", kc.snap(7), "frames; seeds", SEEDS, "->", OUT)
