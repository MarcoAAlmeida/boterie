"""New voice lines for Pulp Fight's fighters, recorded on jaime.stream/voxscope/callouts. Runs locally.

Usage: python -X utf8 studio/scripts/callouts.py setup <game folder>               puts the originals, faces, moves and list on the page; takes stay
       python -X utf8 studio/scripts/callouts.py get                               downloads the takes, whole, to studio/outputs/pulp-fight/callouts/takes
       python -X utf8 studio/scripts/callouts.py build <game folder> <voice> [raw] fits them to the originals' time and puts them in the fighter's sound file
voice: dalva, bootleg or king-pt. The sounds to record are in characters/sounds/callouts.json, each with its "act":
the animations it goes with ("own": other ones for a voice), and when the game starts the sound: at a drawing ("elem") or a "tick" (0 unless given).
Needs jaime beside this repo, for research/ikemen/moves.py.
build: cuts the silence before the voice first, then the silence after it. What still passes the original's length is cut with a short fade, and
reported. A shorter one is filled with silence. The first build keeps the fighter's file in callouts/original-<fighter>.snd, and every build
starts from it, so it can be repeated. Lines without a take keep the original's voice. Loudness isn't changed.
With raw, the takes go in exactly as recorded, longer than the originals.
STUDIO_URL and STUDIO_SECRET as in studio-run.py.
"""
import io
import json
import struct
import sys
import urllib.error
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
run, sounds, sff = import_module("studio-run"), import_module("fighter-sounds"), import_module("ikemen_sff")
LIST = run.ROOT / "studio/characters/sounds/callouts.json"
OUT = run.ROOT / "studio/outputs/pulp-fight/callouts"
MOVES = {"dalva": ("Dalva", "Sprite.sff", "Anim.air"), "bootleg": ("Bootleg", "Sprite.sff", "Anim.air"), "king": ("King", "Sprite.sff", "Anim.air", "Palettes/Default.act"),
         "ryu": ("ryu", "ryusprite.sff", "ryuanim.air", "ryupalettes/default.act")}
HEIGHT, WIDEST, STANDING, COLUMNS = 220, 380, 175, 8  # of a drawing in a sheet, in pixels
FIGHTERS = {"dalva": "Dalva", "bootleg": "Bootleg", "king-pt": "King"}


def call(method, path, body=None, kind="application/octet-stream"):
    r = urllib.request.Request(f"{run.URL}/api/voxscope/callouts{path}", body, method=method,
                               headers={"Authorization": f"Bearer {run.token('manage', 'callouts')}", "Content-Type": kind, "User-Agent": "callouts/1"})
    try:
        with urllib.request.urlopen(r, timeout=60) as a:
            return a.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path}: HTTP {e.code}")


def key(sound):
    return tuple(map(int, sound.split("-")))


def sheet(fighter, anims):
    """(the sheet as webp, its entry for the page, the steps): the animations one after the other, each drawing once in a row"""
    reach = [fighter.reach(a) for a in anims]
    left, top = min(r[0] for r in reach), min(r[1] for r in reach)
    wide, high = max(r[2] for r in reach) - left, max(r[3] for r in reach) - top
    stand = fighter.reach(0)
    zoom = min(STANDING / (stand[3] - stand[1]), HEIGHT / high, WIDEST / wide)
    w, h = max(round(wide * zoom), 1), HEIGHT
    steps, cells, ends, ticks = [s for a in anims for s in fighter.steps(a, 24)], [], [], 0
    for frame, t in steps:
        im = Image.new("RGB", (w, h), "#2b2f3a")
        fighter.draw(im, frame, -left * zoom, h - (top + high) * zoom, zoom)
        ticks += t
        if cells and cells[-1].tobytes() == im.tobytes():
            ends[-1] = round(ticks / 60, 3)
        else:
            cells.append(im)
            ends.append(round(ticks / 60, 3))
    columns = min(COLUMNS, len(cells))
    whole = Image.new("RGB", (w * columns, h * -(-len(cells) // columns)), "#2b2f3a")
    for i, im in enumerate(cells):
        whole.paste(im, (i % columns * w, i // columns * h))
    out = io.BytesIO()
    whole.save(out, "WEBP", quality=80, method=6)
    return out.getvalue(), {"width": w, "height": h, "columns": columns, "ends": ends}, steps


def acts(game, todo):
    """Draws every move once, and says in the list which move each sound goes with, and when it is said"""
    sys.path.insert(0, str(run.ROOT.parent / "jaime/research/ikemen"))
    moves = import_module("moves")
    moves.CHARS = game / "chars"
    fighters, made = {}, {}
    for s in todo["sounds"]:
        act, s["acts"] = s.pop("act"), {}
        for voice in {s["from"], *s["slots"]}:
            who = voice.removesuffix("-pt")
            anims = act.get("own", {}).get(who, act["anims"])
            name = f"{who}-{anims[0]}"
            if name not in made:
                fighters[who] = fighters.get(who) or moves.Fighter(*MOVES[who])
                data, entry, steps = sheet(fighters[who], anims)
                made[name] = {"file": f"{name}.webp", **entry}, steps, data
            ticks = act.get("tick", 0) or sum(t for _, t in made[name][1][:act.get("elem", 1) - 1])
            s["acts"][voice] = {"move": name, "cue": round(ticks / 60, 3)}
    todo["moves"] = {name: entry for name, (entry, _, _) in made.items()}
    return {entry["file"]: data for entry, _, data in made.values()}


def setup(game):
    todo = json.loads(LIST.read_text("utf-8"))
    kept = OUT / "original-Dalva.snd"  # the game's own may already have new lines
    originals = sounds.read_snd(kept if kept.is_file() else game / "chars/Dalva/Sound.snd")
    for v in todo["voices"]:
        im = sff.read(game / "chars" / v.pop("portrait"), {(9000, 1)})[9000, 1][0].convert("RGBA")
        back = Image.new("RGBA", im.size, "#2b2f3a")
        back.alpha_composite(im)
        side, x, y = v.pop("crop")  # the face: its side, left and top, in portrait widths
        w, left, top = round(side * im.width), round(x * im.width), round(y * im.width)
        out = io.BytesIO()
        back.crop((left, top, left + w, top + w)).convert("RGB").resize((192, 192), Image.LANCZOS).save(out, "WEBP", quality=90)
        call("PUT", f"/files/{v['face']}", out.getvalue())
    for s in todo["sounds"]:
        data = originals[key(s["id"])]
        s["seconds"], s["ref"] = round(sounds.seconds(data), 3), f"{s['id']}.wav"
        call("PUT", f"/files/{s['ref']}", data)
    pictures = acts(game, todo)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda f: call("PUT", f"/files/{f[0]}", f[1]), pictures.items()))
    print(len(pictures), "moves,", sum(map(len, pictures.values())) // 1024, "KB")
    call("PUT", "", json.dumps(todo).encode(), "application/json")
    print(len(todo["sounds"]), "sounds to record ->", run.URL + "/voxscope/callouts")


def get():
    takes = json.loads(call("GET", ""))["takes"]
    for name in takes:
        sound, voice = name.split("/")
        (OUT / "takes" / voice).mkdir(parents=True, exist_ok=True)
        (OUT / "takes" / voice / f"{sound}.wav").write_bytes(call("GET", f"/takes/{name}"))
    print(len(takes), "takes ->", OUT / "takes")


def samples(data):
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2:
            raise ValueError("not 16-bit")
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768, w.getframerate()


def resample(x, rate, to):
    """Through the spectrum, so nothing above the new rate's limit folds back"""
    whole = len(x) // rate + 2  # in seconds, with silence after it, so both lengths are exact and the end doesn't wrap around
    wide = np.fft.rfft(np.append(x, np.zeros(whole * rate - len(x))))
    low = np.zeros(whole * to // 2 + 1, complex)
    n = min(len(wide), len(low))
    low[:n] = wide[:n]
    return np.fft.irfft(low, whole * to)[:round(len(x) * to / rate)] * to / rate


def voice_part(x, rate):
    """(first, last) sample of the voice: where it stands out from the room's noise for 30 ms or more. None if it never does."""
    n = rate // 100
    level = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    floor, top = np.percentile(level, 10), level.max()
    if top < 0.003:
        return None
    limit = max(top * 0.03, min(floor * 3, top * 0.25))  # 30 dB under the loudest, or above the noise
    runs = np.flatnonzero(np.convolve(level > limit, np.ones(3), "valid") == 3)
    if not len(runs):
        return None
    return max(0, runs[0] * n - rate // 100), min(len(x), (runs[-1] + 3) * n + rate // 25)


def fit(take, original):
    """The take as a wav exactly as long as the original, and how many seconds of voice had to be cut"""
    x, rate = samples(take)
    with wave.open(io.BytesIO(original)) as w:
        length, to = w.getnframes(), w.getframerate()
    part = voice_part(x, rate)
    if part is None:
        return None, 0
    y = resample(x[part[0]:part[1]], rate, to)
    said, over = min(length, len(y)), max(0, len(y) - length)
    y = np.append(y[:length], np.zeros(length - said))
    a, b = to // 500, min(said, to // 50)  # 2 ms in, 20 ms out
    y[:a] *= np.linspace(0, 1, a)
    y[said - b:said] *= np.linspace(1, 0, b)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(to)
        w.writeframes((np.clip(y, -1, 1) * 32767).round().astype("<i2").tobytes())
    return out.getvalue(), over / to


def write_snd(source, new):
    """The .snd file's bytes with some of its sounds replaced; everything else as it was"""
    count, at = struct.unpack_from("<2I", source, 16)
    out, left = bytearray(source[:at]), dict(new)
    for _ in range(count):
        nxt, length, group, item = struct.unpack_from("<2I2i", source, at)
        data = left.pop((group, item), None) or source[at + 16:at + 16 + length]
        last = nxt <= at
        out += struct.pack("<2I2i", nxt if last else len(out) + 16 + len(data), len(data), group, item) + data
        if last:
            break
        at = nxt
    if left:
        sys.exit(f"not in the sound file: {sorted(left)}")
    return bytes(out)


def build(game, voice, raw=False):
    fighter = FIGHTERS.get(voice) or sys.exit(f"voice: {', '.join(FIGHTERS)}")
    file, kept = game / "chars" / fighter / "Sound.snd", OUT / f"original-{fighter}.snd"
    if not kept.is_file():
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_bytes(file.read_bytes())
    originals, new = sounds.read_snd(kept), {}
    for t in sorted((OUT / "takes" / voice).glob("*.wav"), key=lambda t: key(t.stem)):
        data, cut = (t.read_bytes(), 0) if raw else fit(t.read_bytes(), originals[key(t.stem)])
        if data is None:
            print(f"{t.stem}: no voice in it, the original stays")
            continue
        new[key(t.stem)] = data
        print(f"{t.stem}: {sounds.seconds(data):.2f} s" + (f", TOO LONG: the last {cut:.2f} s were cut" if cut > 0.03 else ""))
    file.write_bytes(write_snd(kept.read_bytes(), new))
    print(len(new), "new lines in", file)


def main():
    if sys.argv[1:] == ["get"]:
        get()
    elif len(sys.argv) == 3 and sys.argv[1] == "setup":
        setup(Path(sys.argv[2]))
    elif sys.argv[1:2] == ["build"] and (len(sys.argv) == 4 or sys.argv[4:] == ["raw"]):
        build(Path(sys.argv[2]), sys.argv[3], len(sys.argv) == 5)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
