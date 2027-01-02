"""A fighter's sounds sorted by how we would make them, to plan their replacement. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/sound-classes.py <game folder>
Reads characters/sounds/classes.json (the classes, in order, and each sound's class) and king.json (the names).
Writes characters/sounds/oscar.md and studio/outputs/pulp-fight/oscar-sounds-1, with oscar-sounds-1.json for studio-run.py.
Stops if a sound that is heard has no class, or has two. The falls (SHARED) are in the game's common.snd, which every fighter uses.
"""
import json
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
made, sounds = import_module("made"), import_module("fighter-sounds")
SHARED = {"7,0": "falls to the floor: light", "7,1": "falls to the floor: medium", "7,2": "falls to the floor: heavy"}
OUT = sounds.ROOT / "studio/outputs/pulp-fight/oscar-sounds-1"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    chars = Path(sys.argv[1]) / "chars"
    names = json.loads((sounds.HERE / "king.json").read_text("utf-8"))
    classes = json.loads((sounds.HERE / "classes.json").read_text("utf-8"))
    data, rows, absent, loose = sounds.listing(chars / "King", None)
    if loose:
        sys.exit(f"sound calls that could not be worked out: {loose}")
    heard = {r["sound"]: r for r in rows if r["heard"]}
    placed = [s for c in classes for s in c["sounds"]]
    if sorted(placed) != sorted(heard):
        sys.exit(f"no class: {sorted(set(heard) - set(placed))}, not heard: {sorted(set(placed) - set(heard))}, or one is there twice")
    others = {who: {r["sha256"] for r in sounds.listing(chars / who, v)[1] if r["heard"]} for who, v in (("Dalva", None), ("Ryo", 1))}
    common = sounds.read_snd(chars.parent / "data/common.snd")
    lines = ["# Sounds to replace for Óscar", "", "Written by `studio/scripts/sound-classes.py` from King's file; the classes are in `classes.json`.",
             "Moves: how many different moves or states in King's code play the sound. Also in: who has the very same recording.", "",
             f"{len(rows)} sounds in the file, {len(heard)} heard.", "", "| Class | Sounds | Seconds in all |", "| --- | --- | --- |"]
    lines += [f"| {c['id']}. {c['title']} | {len(c['sounds'])} | {sum(heard[s]['seconds'] for s in c['sounds']):.1f} |" for c in classes]
    concepts = {}
    for c in classes:
        lines += ["", f"## {c['id']}. {c['title']}: {len(c['sounds'])}", "", c["about"], "", "| Sound | When it is heard | Seconds | Moves | Also in |", "| --- | --- | --- | --- | --- |"]
        group, titles = f"{c['id'].lower()}-{c['slug']}", {}
        (OUT / "king" / group).mkdir(parents=True, exist_ok=True)
        for n, s in enumerate(c["sounds"], 1):
            r, name = heard[s], names[s][1]
            moves = len({(u["state"], u["move"]) for u in r["uses"] if u["reached"]})
            also = ", ".join(w for w, has in others.items() if r["sha256"] in has)
            lines.append(f"| {s} | {name} | {r['seconds']:.2f} | {moves} | {also} |")
            file = OUT / "king" / group / f"{n:02}-{s.replace(',', '-')}.wav"
            file.write_bytes(data[tuple(map(int, s.split(",")))])
            made.note(file, meta={"From": f"King's sound file, {s}", "Made by": "King by Jmorphman; not ours"})
            titles[f"king-{file.name}"] = f"{name[0].upper()}{name[1:]} ({s})"
        concepts[group] = {"title": f"{c['id']}. {c['title']} ({len(c['sounds'])})", "note": c["about"], "names": titles}
    about = "Not in King's file: every fighter uses these, so changing them changes the whole game, unless Óscar gets his own."
    lines += ["", f"## J. Shared falls: {len(SHARED)}", "", about, "", "| Sound | When it is heard | Seconds |", "| --- | --- | --- |"]
    (OUT / "king/j-falls").mkdir(parents=True, exist_ok=True)
    titles = {}
    for n, (s, name) in enumerate(SHARED.items(), 1):
        wav = common[tuple(map(int, s.split(",")))]
        lines.append(f"| F{s} | {name} | {sounds.seconds(wav):.2f} |")
        file = OUT / "king/j-falls" / f"{n:02}-{s.replace(',', '-')}.wav"
        file.write_bytes(wav)
        made.note(file, meta={"From": f"common.snd, {s}", "Made by": "IKEMEN GO; not ours"})
        titles[f"king-{file.name}"] = f"{name[0].upper()}{name[1:]} (F{s})"
    concepts["j-falls"] = {"title": f"J. Shared falls ({len(SHARED)})", "note": about, "names": titles}
    lines += ["", "## Gaps", "", f"- Called by King's code but missing from his file, so silent today: {', '.join(absent) or 'none'}. 1,459 is the slide of state 459."]
    lines += ["- In his file but never played: " + ", ".join(r["sound"] for r in rows if not r["heard"]) + "."]
    (sounds.HERE / "oscar.md").write_text("\n".join(lines) + "\n", "utf-8", newline="\n")
    (OUT / "oscar-sounds-1.json").write_text(json.dumps({"name": "pulp-fight/oscar-sounds-1", "tags": ["pulp-fight", "voices", "fighting", "ikemen"], "characters": ["oscar", "king"],
                                                         "models": {"king": {"label": "King's, in the game now"}}, "concepts": concepts}, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(len(rows), "in the file,", len(heard), "heard ->", OUT)


if __name__ == "__main__":
    main()
