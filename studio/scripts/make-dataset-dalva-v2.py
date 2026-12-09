"""Builds Dalva's LoRA v2 training set (runs locally).

Usage: python studio/scripts/make-dataset-dalva-v2.py
Writes studio/outputs/last-fare/lora-dalva-v2/{targets,control}/NNN.png + targets/NNN.txt.
Picks from lora-v2-gallery.html (2026-12-09): 9 sheet pictures + 15 story scenes + 5 sitting.
Changes from v1 (make-dataset-dalva.py):
- story scenes where she is busy, so the trigger stops meaning "stares at the camera";
- every caption states where she looks and what she feels (v1 never did);
- no mirrored copies (Marco, 2026-12-09): a mirror moves the steering wheel, flips text and
  her asymmetric features;
- 5 sitting/driving pictures added from lora-v2-sitting.html; light-cab vetoed.
Captions name her outfit ("in her yellow cab uniform and peaked cap") so the trigger carries only
her face and hair, and prompts can dress her differently (newsroom flashback, newspaper photos).
They never describe her face or hair.
The control image is the same face crop for every target, as in v1.
"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHEET = ROOT / "studio/characters/nina/dataset"
OUTS = ROOT / "studio/outputs/last-fare"
FACE = ROOT / "studio/characters/nina/face/face-roadblock.png"
OUT = OUTS / "lora-dalva-v2"

# (source, caption)
PICKS = [
    (SHEET / "34-right.png", "standing, full body, three-quarter view turned to the right, looking ahead past the viewer, calm, plain light grey background"),
    (SHEET / "back.png", "standing, full body, seen from behind, face hidden, plain light grey background"),
    (SHEET / "close-34-3.png", "head and shoulders, three-quarter view turned to the left, looking down and away from the viewer, sad and worried, plain light grey background"),
    (SHEET / "close-profile-3.png", "head and shoulders, side profile facing left, looking ahead, pensive, plain light grey background"),
    (SHEET / "close-sly-2.png", "head and shoulders, front view, glancing sideways, sly half-smile, plain light grey background"),
    (SHEET / "close-startled-2.png", "head and shoulders, front view, looking at the viewer, startled, eyes wide, plain light grey background"),
    (SHEET / "close-wary-2.png", "head and shoulders, front view, glancing sideways away from the viewer, wary, plain light grey background"),
    (SHEET / "front.png", "standing, full body, front view, looking at the viewer, calm, plain light grey background"),
    (SHEET / "light-glow.png", "full body, seen from above, looking down, face lit from below by a warm golden glow, dark background"),
    (OUTS / "last-fare-lora-test-1/lora/rank/rank_00003_.png",
     "sitting at the wheel of a yellow taxi at night, seen through the side window, side profile, holding a cigarette, looking ahead out of the windshield, not at the viewer, tired and calm, foggy street with a lamp"),
    (OUTS / "last-fare-lora-test-1/nolora/roadblock/roadblock_00004_.png",
     "sitting at the wheel of a yellow taxi, a police officer leans at her window and shines a flashlight on her face, she looks ahead and avoids his eyes, tense and worried, foggy night"),
    (OUTS / "last-fare-lora-test-1/nolora/throw/throw_00002_.png",
     "standing at the railing of a steel bridge, lifting a brown suitcase above her head with both hands to throw it into the river, looking to the side, determined and scared, foggy night, full body"),
    (OUTS / "last-fare-lora-test-1/lora/glow/glow_00003_.png",
     "sitting in the back seat of a taxi with an open brown suitcase on her lap, looking down into it, not at the viewer, cautious, dim light"),
    (OUTS / "last-fare-lora-test-1/nolora/getaway/getaway_00003_.png",
     "seen from behind over her shoulder, driving a taxi through a foggy city street at night, looking ahead through the windshield, headlights in the rear-view mirror"),
    (OUTS / "last-fare-redo-dalva-1/lora/rank/rank_00004_.png",
     "sitting at the wheel of a parked taxi at night, smoking, side profile, looking out of the side window, not at the viewer, tired, foggy street with a lamp"),
    (OUTS / "last-fare-redo-dalva-1/nolora/cab-back/cab-back_00002_.png",
     "driving a taxi at night, seen from the front inside the cab, a man in a hat holds a suitcase on the back seat, she looks ahead at the road, not at the viewer, wary"),
    (OUTS / "last-fare-redo-dalva-1/lora/handoff/handoff_00003_.png",
     "sitting at the wheel of a taxi, looking down at a brown suitcase that a man's hand places on the passenger seat, a neon sign outside, foggy night"),
    (OUTS / "last-fare-redo-dalva-1/nolora/red-light/red-light_00002_.png",
     "at the wheel of a yellow taxi stopped at a red light next to a police car, side profile, looking ahead at the light, not at the viewer, tense, foggy night"),
    (OUTS / "last-fare-redo-dalva-1/lora/bridge/bridge_00004_.png",
     "standing on a steel bridge at grey dawn holding a brown suitcase, looking down at the river, a yellow taxi parked behind her, full body, seen from a distance"),
    (OUTS / "last-fare-redo-dalva-1/nolora/getaway/getaway_00001_.png",
     "seen from behind, driving a taxi through an empty foggy street, looking ahead through the windshield, headlights in the rear-view mirror"),
    (OUTS / "last-fare-redo-dalva-1/lora/garage-in/garage-in_00002_.png",
     "sitting in the back seat of a taxi, prying the lock of a brown suitcase with a screwdriver, looking down at the lock, not at the viewer, focused and nervous, lit by a bare bulb"),
    (OUTS / "last-fare-redo-dalva-1/lora/glow/glow_00004_.png",
     "sitting in the back seat of a taxi with an open brown suitcase on her lap, looking down into it, face lit by a warm golden glow from inside, worried"),
    (OUTS / "last-fare-redo-dalva-2/nolora/glow/glow_00003_.png",
     "sitting in the back seat of a taxi, recoiling from an open brown suitcase that glows gold inside, hands raised, looking down into it, frightened and fascinated"),
    (OUTS / "last-fare-redo-dalva-2/nolora/headlights-first/headlights-first_00001_.png",
     "seen from behind, walking along a foggy bridge carrying a brown suitcase, a yellow taxi parked beside her, full body, grey daylight"),
    (OUTS / "last-fare-dalva-dataset-1/qwen/driving/driving_00002_.png",
     "sitting on a driver's seat with both hands on a steering wheel, full body, three-quarter view, looking at the viewer, weary frown, painted background"),
    (OUTS / "last-fare-dalva-dataset-2/qwen/light-cab/light-cab_00003_.png",
     "sitting at the wheel of a dark taxi at night, both hands on the steering wheel, three-quarter view, looking at the viewer, serious, city lights through the windows"),
    (OUTS / "last-fare-sheet-dalva-1/qwen/dal-driving/dal-driving_00002_.png",
     "sitting on a driver's seat with both hands on a steering wheel, full body, side profile facing right, looking ahead, not at the viewer, calm, plain light grey background"),
    (OUTS / "last-fare-sheet-dalva-1/qwen/dal-driving/dal-driving_00004_.png",
     "sitting on a driver's seat with both hands on a steering wheel, full body, side profile facing left, looking ahead, not at the viewer, faint smile, plain light grey background"),
    (OUTS / "last-fare-redo-dalva-1/lora/rank/rank_00002_.png",
     "sitting at the wheel of a parked taxi at night, holding a cigarette, side profile, looking out of the windshield, not at the viewer, pensive, foggy street with a lamp"),
]


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "targets").mkdir(parents=True)
    (OUT / "control").mkdir()
    n = 0
    for src, cap in PICKS:
        n += 1
        name = f"{n:03d}"
        Image.open(src).convert("RGB").save(OUT / "targets" / f"{name}.png")
        (OUT / "targets" / f"{name}.txt").write_text(f"Show dalvanina in her yellow cab uniform and peaked cap, {cap}.", encoding="utf8")
        shutil.copy(FACE, OUT / "control" / f"{name}.png")
    print(f"{n} targets from {len(PICKS)} pictures in {OUT}")


main()
