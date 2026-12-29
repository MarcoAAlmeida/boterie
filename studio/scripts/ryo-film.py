"""The opening of issue 2 as a film: ten clips, each between a first and a last picture, one take each. MiniMax H3, with sound.

Usage: python -X utf8 studio/scripts/ryo-film.py jobs     writes in/*.png and one ComfyUI job per clip, and the batch for the studio page
       python -X utf8 studio/scripts/ryo-film.py join     joins the takes in take/<clip>/s1.mp4 into film/opening.mp4, and its sound into opening.wav
Plan: characters/ryo/opening-film-plan.md. Pictures: characters/ryo/art/opening-<name>.png.
CUT says which part of each take is used, in seconds: set it after watching the takes.
"""
import json
import sys
import wave
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "studio/characters/ryo/art"
OUT = ROOT / "studio/outputs/last-fare/ryo-film"
W, H, FRAMES, SEED = 1344, 768, 124, 20261229   # 124 frames, 5.2 s: the shortest length the model was trained on

LOOK = ("Animate between the supplied first and last frames: a 1950s pulp magazine painting in motion, rich gouache brushstrokes, inked contours, deep night shadows, blue moonlight against warm lamplight. "
        "Painted look throughout, no photorealism, no 3D, no text. One unbroken shot, no cuts. Faces, clothes, hands and background stay exactly as in the pictures, and nobody else appears. ")
RYO = "The man is Japanese, about fifty, lean and wiry, with a moustache and a white headband, in a white tank top. "
DALVA = "The woman is a taxi driver with black wavy hair, a yellow cap and a yellow jacket. "
# The first kata take came with music although the prompt said "No music" (Marco wants it out).
DRY = "Only dry natural sounds recorded on the spot, with quiet between them: no score, no instruments, no strings, no drums, no drone, no melody, no humming."
HUSH = " Nobody speaks. No music."

CLIPS = {
    "c1": ("1-start", "1a", "The taxi arrives",
           "The dock in front of a brick warehouse at night, empty. A yellow 1950s taxi rolls in slowly from the left, its headlights sweeping over the wet cobbles, brakes gently and stops at its place by the fourth second. Then it stands still.",
           "Harbour at night: water, a far ship's horn. A car engine comes closer, tyres on wet stone, a soft brake." + HUSH),
    "c2": ("1a", "1b", "Dalva gets out",
           DALVA + "The taxi stands with its headlights on. The door on its far side opens, she rises out of the car behind it, closes the door and stands still, looking at the lit gap in the warehouse gate. Her size stays natural beside the car.",
           "The engine stops, a car door opens and shuts, two steps on wet stone, water." + HUSH),
    "c3": ("2a", "2b-soft", "The glow",
           DALVA + "Seen from behind her shoulder, she looks at the warehouse gate and hardly moves, only her hair and breath. For two seconds nothing happens. Then the warm light in the gap of the gate flickers and turns blue; the blue swells softly like a lantern being turned up, "
           "the high windows glow blue from inside, and a thin blue strip of light reaches over the cobbles to her. No explosion, no white glare. She tilts her head a little, curious.",
           "Water dripping, distant harbour. Then, muffled behind the wooden gate, a soft rising electric hum and a gentle whoosh of air, as quiet as a gas flame being lit. No bang, no explosion, no thunder, no boom." + HUSH),
    "c4": ("3a", "4-end", "The kata",
           RYO + "Alone in the warehouse he practises a slow karate kata: from the punch he draws his arm back slowly, with control, breathing out, and settles into a low wide stance with both closed fists at his sides. Bare feet firm on the boards, no sliding. The lamps hardly swing.",
           "A large wooden hall. One slow, strong breath out, the creak of floorboards, cloth moving." + HUSH),
    "c4b": ("4-end", "5-start", "From the kata into the Hadouken",
            RYO + "One continuous karate movement: from the low wide stance with closed fists he breathes in, turns his body to the right, shifts his weight, opens his hands, and draws both of them in a circle back to his side, one above the other. Between his palms a small blue spark lights up. Slow, controlled, precise; bare feet on the boards.",
            "A slow breath in, cloth moving, a foot turning on wooden boards, then a faint electric crackle." + HUSH),
    "c5": ("5-start", "3b", "The Hadouken",
           RYO + "He holds both open hands drawn back beside his body. Between them a small blue-white glow grows into a bright ball for two seconds and lights the room blue. Then he steps forward and thrusts both open hands to the right with a shout, and the ball blazes in front of his palms. His feet stay on the floor.",
           "A low electric hum that rises; then the man's short fierce shout, <d>[Japanese] ハッ!</d>, and one deep blast that echoes in the hall. No other words. No music."),
    "c5b": ("5-face-start", "5-face-end", "His face, before the throw",
            RYO + "Close-up of his face, lit from below by a blue-white light that grows and flickers. Teeth clenched, he gathers his strength, trembling a little, sweat shining, hair and headband stirring in the energy. The light swells until, at the very end, his mouth opens in a fierce shout.",
            "An electric hum that rises and trembles, his breath through clenched teeth, and at the very end the man's shout begins, <d>[Japanese] ハッ!</d>. No other words. No music."),
    "c6": ("3c", "6-end", "Someone is there",
           RYO + "Close-up. Startled, hands half raised, he holds his breath; his eyes search and find someone outside the picture. His hands sink slowly out of the picture and his face closes: surprise turns into a frown. His mouth ends closed.",
           "A heavy wooden gate creaks. A caught breath, then silence." + HUSH),
    "c7": ("4a", "4b-sly", "Dalva speaks",
           DALVA + "She stands in the open gate, amazed. She says, in Brazilian Portuguese with a warm, low, slightly husky voice and a southern Brazilian accent: <d>[Portuguese] Bah, que luz é essa nas tuas mãos?</d> "
           "The first word is short, low and dry, almost under her breath, with her mouth barely open, never drawn out or shouted. She speaks calmly, with small, natural lip movements. While she speaks her amazement cools into curiosity and she puts both hands on her waist. "
           "She says it once. Then her lips close into a sly, knowing half-smile, one corner of the mouth up, one eyebrow raised, and she holds his gaze.",
           "A large hall with a soft echo, water behind her. Her voice is quiet, clear and close, amused but restrained. No other voice, no laughter, no music."),
    "c8": ("5a", "8-end", "Annoyed",
           RYO + "He looks at someone outside the picture on the left. His open hands sink to his sides and slowly close into fists, he raises his chin a little and breathes out through his nose, annoyed. His mouth stays closed.",
           "Quiet hall; a short breath through the nose, cloth moving." + HUSH),
    "c9": ("5b", "9-end-still", "Ryo answers",
           RYO + "Close-up. Annoyed, he stares at one person outside the picture on the left. His head stays still and his eyes stay fixed on that one point the whole time; he never looks around. He waits a moment and then says, curtly and quietly, once: <d>[Japanese] ナォン・エ・ダ・スア・コンタ。</d> "
           "His lips move with the words. Then his mouth closes and he keeps staring. The speaker is a native Japanese man from Osaka, fifty years old, who learned Portuguese late: a slightly hoarse, dry tenor voice, not deep, with Japanese rhythm, every syllable short and equally long, flat intonation, clipped at the end. Never an American or Brazilian voice, never a deep film-hero voice; dignified, never comic.",
           "Quiet hall with a soft echo. His voice is clear and close. No other voice."),
}
# The camera (Marco: "less like a slideshow"): which part of the first and of the last picture is used, as (left, top, width) in fractions, and the move in words.
# Clip 4 begins on the wide shot and ends on 4-end, drawn with the closer camera of clip 5: that place in the wide shot is NEAR.
FULL, NEAR = (0, 0, 1), (450 / 1792, 400 / 1024, 1000 / 1792)
MOVES = {
    "c1": ((0, 0, .72), FULL, "The camera starts high on the harbour cranes and sinks back and down in one smooth crane move until it shows the whole dock, as the car arrives."),
    "c2": (FULL, (.2, .16, .72), "The camera tracks slowly forward and to the right, past the front of the car, towards her and the lit gate, with depth between car and wall."),
    "c3": (FULL, (.12, .06, .86), "The camera creeps slowly and steadily forward over her shoulder towards the gate, without any shake."),
    "c4": (FULL, FULL, "One long smooth dolly forward across the floor of the warehouse, low, from the wide view of the hall up to him; beams, lamps and crates slide past with real depth."),
    "c4b": (FULL, (.06, .26, .72), "The camera glides slowly forward to him while he turns, without a cut."),
    "c5": ((.06, .26, .72), FULL, "The camera holds close on him while the light grows, then pulls back fast as he throws, with one short shake at the blast."),
    "c5b": (FULL, (.12, .02, .78), "The camera pushes in on his eyes, slowly at first and then faster, with a slight tremble as the light grows."),
    "c6": (FULL, (.16, .02, .74), "A quick push in to his eyes, then it holds."),
    "c7": (FULL, (.14, .1, .74), "A slow steady push in towards her while she speaks, the gate sliding past on both sides."),
    "c8": ((0, 0, .86), (.14, 0, .86), "The camera glides slowly sideways around him, a little from below, the crates behind him shifting."),
    "c9": ((0, 0, .95), (.2, 0, .74), "A very slow push in on his face, with the slight sway of a hand-held camera."),
}
TAKE = {"c3": 2, "c7": 2, "c9": 2}   # which take of a clip is used and written, when not the first; each take has its own seed
NO_MUSIC = {"c4": (2, 400, 5), "c4b": (2, 400, 5)}   # clips whose music is taken out by film-dry.py: strength, lowest pitch in Hz, then how many times louder
# The film: (clip, from, to) in seconds, None for the end of the take. Clip 5 is cut in two around the close-up. Set the times after watching the takes.
CUT = [("c1", 0, 4.7), ("c2", 0, None), ("c3", 0, 4.6), ("c4", 0, 4.6), ("c4b", .6, None), ("c5", 0, 2.4), ("c5b", 1.5, None), ("c5", 3.6, None), ("c6", 0, 4.4), ("c7", 0, None), ("c8", .8, 3.4), ("c9", 0, None)]
HOLD = {"c7": .7, "c9": 2.4}   # seconds the last picture stays, still moving in slowly: Dalva's smile, and Ryo's stare during the fade-out


def framed(im, part):
    im, (x, y, w) = im.convert("RGB"), part
    assert x + w <= 1.0001 and y + w <= 1.0001, part
    return im.resize((W, H), Image.LANCZOS, box=(x * im.width, y * im.height, min(im.width, (x + w) * im.width), min(im.height, (y + w) * im.height)))


def jobs():
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    base = json.loads((ROOT / "studio/workflows/minimax-h3-fl2v-headlights.api.json").read_text("utf8"))
    missing = [n for a, b, *_ in CLIPS.values() for n in (a, b) if not (ART / f"opening-{n}.png").exists()]
    concepts = {}
    for i, (c, (a, b, title, picture, sound)) in enumerate(CLIPS.items()):
        g = json.loads(json.dumps(base))
        start, end, move = MOVES[c]
        again = f"-{TAKE[c]}" if c in TAKE else ""
        for node, n, part, side in (("1", a, start, "first"), ("2", b, end, "last")):
            if n not in missing:
                framed(Image.open(ART / f"opening-{n}.png"), part).save(OUT / f"in/ryo-{c}{again}-{side}.png")
            g[node]["inputs"]["image"] = f"ryo-{c}{again}-{side}.png"
        g["104"]["inputs"].update(width=W, height=H, length=FRAMES, prompt=f"{LOOK}\nCamera: {move}\n{picture}\n\nAudio: {sound} {DRY}")
        g["15"]["inputs"]["noise_seed"] = SEED + i + 100 * (TAKE.get(c, 1) - 1)
        g["92"]["inputs"]["filename_prefix"] = f"video/ryo-{c}"
        (OUT / f"{c}-s{TAKE.get(c, 1)}.json").write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
        concepts[c] = {"title": f"Clip {c[1:]}: {title}", "reference": f"studio/characters/ryo/art/opening-{b if b not in missing else '3b'}.png", "text": picture}
    concepts["whole"] = {"title": "The whole scene, joined", "reference": "studio/characters/ryo/art/opening-1a.png", "text": "-"}
    batch = {"name": "last-fare/ryo-film", "note": "The opening of issue 2, one take per clip.", "batches_per_cell": 1, "batch_size": 1, "steps": 20, "sampler": "res_multistep", "scheduler": "simple",
             "width": W, "height": H, "seed_base": SEED, "prefix": "", "negative": "", "models": {"take": {"ckpt": "-", "cfg": 1.0, "label": "take"}}, "concepts": concepts}
    (ROOT / "studio/batches/ryo-film.json").write_text(json.dumps(batch, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
    print(len(CLIPS), "jobs; pictures still missing:", missing or "none")


def take(c):
    film = import_module("film-join")
    f, s = film.read(str(OUT / f"take/{c}/s{TAKE.get(c, 1)}.mp4"), 0)
    if c in NO_MUSIC:
        strength, low, louder = NO_MUSIC[c]
        s = (np.stack([import_module("film-dry").dry(x, strength, low) for x in s]) * louder).clip(-.9, .9).astype(np.float32)
    return f, s


def join():
    film = import_module("film-join")
    frames, sounds = [], []
    for c, a, b in CUT:
        f, s = take(c)
        i, j = round(a * film.FPS), min(len(f), round(b * film.FPS)) if b else len(f)
        s = s[:, i * film.RATE // film.FPS:j * film.RATE // film.FPS].copy()
        n = round(film.SOFT * film.RATE)
        s[:, :n] *= np.linspace(0, 1, n)
        s[:, -n:] *= np.linspace(1, 0, n)
        print(f"{c}: from {len(frames) / film.FPS:.2f} s, {(j - i) / film.FPS:.2f} s, loudest {abs(s).max():.2f}")
        frames += f[i:j]
        sounds.append(s)
        if c in HOLD:
            last, n = Image.fromarray(f[j - 1]), round(HOLD[c] * film.FPS)
            for k in range(1, n + 1):
                m = .0004 * k
                frames.append(np.asarray(last.resize((W, H), Image.LANCZOS, box=(W * m, H * m, W * (1 - m), H * (1 - m)))))
            sounds.append(np.zeros((2, n * film.RATE // film.FPS), np.float32))
    sound = np.concatenate(sounds, 1)
    film.write(str(OUT / "film/opening.mp4"), frames, sound)
    with wave.open(str(OUT / "film/opening.wav"), "wb") as w:   # for remixing: the joined sound without the fades
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(film.RATE)
        w.writeframes((sound.clip(-1, 1).T * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    {"jobs": jobs, "join": join}[sys.argv[1]]()
