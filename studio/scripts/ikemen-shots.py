"""Lists the drawings Dalva needs for IKEMEN GO, taken from King's moves. Runs locally, no GPU.

Usage: python studio/scripts/ikemen-shots.py C:/Games/Ikemen_GO-2/chars/King
Writes studio/characters/nina/ikemen/shots.json (move, drawing number, size and axis of each) and, in
studio/outputs/last-fare/ikemen-king/, the pose guides (one PNG each) and a page to look through them.
Needs the sibling jaime clone (research/ikemen/character.py).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "jaime/research/ikemen"))
from character import Character  # noqa: E402

STAGES = [
    ("1 First test", [("Stand", [0]), ("Walk", [20]), ("Heavy kick", [250])]),
    ("2 Basics", [("Turn", [5, 6]), ("Crouch", [10, 11, 12]), ("Walk back", [21]), ("Jump", [40, 41, 42, 43, 47]),
                  ("Run and dash", [100, 101, 105, 106]), ("Guard", range(120, 153)),
                  ("Hit", range(5000, 5036)), ("Fall and get up", range(5040, 5211)), ("Dizzy", [5300])]),
    ("3 Normal moves", [("Light punch", [200]), ("Heavy punch", [220]), ("Light kick", [230]), ("Crouching light punch", [400]),
                        ("Crouching light kick", [430]), ("Sweep", [450]), ("Jumping light punch", [600]), ("Jumping heavy kick", [650])]),
    ("4 Character", [("Throw", [800, 820]), ("Entrance", [190]), ("Win", [181]), ("Lose", [170])]),
    ("5 Specials", [("Venom Strike", [1000]), ("Tornado Kick", [1300, 1301]), ("Trap Shot", [1200, 1201]),
                    ("Silent Flash", [3100, 3101, 3110])]),
]


def main():
    king = Character(sys.argv[1])
    out, seen, shots = ROOT / "studio/outputs/last-fare/ikemen-king", set(), []
    out.mkdir(parents=True, exist_ok=True)
    page = ['<!doctype html><meta charset="utf-8"><title>Dalva: drawings to make</title><style>body{background:#1e1e24;color:#eee;'
            "font:15px sans-serif;margin:24px}.m{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px;margin:6px 0 22px}"
            "figure{margin:0;text-align:center;font-size:12px;color:#aaa}img{image-rendering:pixelated;zoom:1.4}</style>"
            "<h1>Drawings to make, posed by King</h1>"]
    for stage, moves in STAGES:
        rows, count = [], 0
        for move, actions in moves:
            new = []
            for a in actions:
                for f in king.actions.get(a, []):
                    if f["sprite"][0] >= 0 and f["sprite"] not in seen:
                        seen.add(f["sprite"])
                        new.append(f["sprite"])
            pics = king.images(set(new)) if new else {}
            for g, i in new:
                if (g, i) not in pics:
                    print("missing in the sprite file:", g, i)
                    continue
                pic, axis = pics[g, i]
                pic.save(out / f"{g}-{i}.png")
                shots.append({"stage": stage, "move": move, "sprite": [g, i], "size": list(pic.size), "axis": list(axis)})
            count += len(new)
            rows.append(f"<h3>{move} ({len(new)})</h3><div class=m>" + "".join(
                f'<figure><img src="ikemen-king/{g}-{i}.png"><br>{g},{i}</figure>' for g, i in new) + "</div>")
            print(f"{stage:16} {move:22} {len(new)}")
        page += [f"<h2>{stage}: {count} drawings</h2>", *rows]
    dest = ROOT / "studio/characters/nina/ikemen/shots.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("[\n" + ",\n".join(json.dumps(s) for s in shots) + "\n]\n", encoding="utf-8")
    (out.parent / "ikemen-king.html").write_text("".join(page), encoding="utf-8")
    print(len(shots), "drawings")


if __name__ == "__main__":
    main()
