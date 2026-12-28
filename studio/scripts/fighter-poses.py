"""The complete list of drawings a fighter needs, read from her files, not chosen by hand. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/fighter-poses.py <chars folder> <fighter> <json to write> [folder for the pictures]
King's first list (ikemen-shots.py) was chosen by hand and missed 235 drawings. Here a drawing is needed when:
  1. code:     an animation that shows it is named in her own code (.cns, .st, .cmd);
  2. engine:   it is in an animation the engine starts by itself (standing, walking, guarding, being hit...);
  3. thrown:   another fighter in the folder shows it when throwing her (ChangeAnim2 plays the thrower's animation
               with the victim's drawings).
  4. unclear:  it is in any other animation of hers. Nothing seems to start those, but King's guard crush (5920, 5930)
               was missed that way twice, so they are drawn too, marked "unclear".
Animations that nothing starts are also listed apart ("unused"). Drawings with the
fighter's own colours are the body; those with their own colours are effects and are kept as they are.
"""
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "jaime/research/ikemen"))
from character import Character  # noqa: E402

ENGINE = {0, 5, 6, 10, 11, 12, 20, 21, 100, 105, 106, 170, 175, 190, 195, *range(40, 48), *range(120, 123), *range(130, 133),
          *range(140, 143), *range(150, 156), *range(180, 190), *range(5000, 5300), 5300}


def code(c):
    names = re.findall(r"(?mi)^\s*(?:st\d*|cns|cmd)\s*=\s*([^;\r\n]+)", c.source)
    out = ""
    for n in dict.fromkeys(x.strip().replace("\\", "/") for x in names):
        p = c.folder / n
        if p.is_file():
            out += re.sub(r";[^\n]*", "", p.read_bytes().decode("latin-1")) + "\n[end]\n"
    return out


def named(src, controllers):
    """Animation numbers in 'anim = ...' lines and in the value of the given state controllers"""
    found, open_ended = set(), []
    for block in re.split(r"(?m)^\s*\[", src):
        kind = re.search(r"(?mi)^\s*type\s*=\s*(\w+)", block)
        exprs = [] if controllers == {"changeanim2"} else re.findall(r"(?mi)^\s*anim\s*=\s*([^\r\n]+)", block)
        if kind and kind[1].lower() in controllers:
            exprs += re.findall(r"(?mi)^\s*value\s*=\s*([^\r\n]+)", block)
        for e in exprs:
            found |= {int(n) for n in re.findall(r"(?<![\w.])\d+", e)}
            if m := re.search(r"(\d+)\s*\+\s*\(?\s*random\s*%\s*(\d+)", e, re.I):
                found |= set(range(int(m[1]), int(m[1]) + int(m[2])))
            elif re.search(r"(?i)anim\s*\+\s*\d|\d+\s*\+\s*\(?(?:statetype|var|command)", e):
                open_ended.append(e.strip())
    return found, open_ended


def body_v1(path):
    """In an old .sff file: the drawings that use the character's own colours"""
    b = path.read_bytes()
    if b[15] != 1:
        return None
    n, at = struct.unpack_from("<2I", b, 20)
    rows, last = [], None
    for _ in range(n):
        if at + 32 > len(b):
            break
        nxt, ln, _, _, g, i, link, same = struct.unpack_from("<2I2h3HB", b, at)
        data = b[at + 32:nxt if nxt > at else len(b)]
        if ln:
            if len(data) > 769 and data[-769] == 12 and not same:
                last = data[-768:]
            rows.append((g, i, last))
        else:
            rows.append((g, i, rows[link][2] if link < len(rows) else None))
        if nxt <= at:
            break
        at = nxt
    main = next(r[2] for r in rows if r[:2] == (0, 0))
    return {r[:2] for r in rows if r[2] == main}


def main():
    chars, who, dest = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    c = Character(chars / who)
    src = code(c)
    own, loose = named(src, {"changeanim", "explod", "helper"})
    # "Anim+3" and the like: take the neighbours too
    near = {a + k for a in own for k in range(1, 4)} if any(re.search(r"(?i)anim\s*\+", e) for e in loose) else set()
    why = defaultdict(set)
    acts = set(c.actions)
    for a in acts & own: why[a].add("code")
    for a in acts & ENGINE: why[a].add("engine")
    for a in (acts & near) - set(why): why[a].add("code, by calculation")
    need = defaultdict(set)
    for a, w in why.items():
        for f in c.actions[a]:
            if f["sprite"][0] >= 0:
                need[f["sprite"]] |= w
    thrown = defaultdict(set)
    for d in sorted(p for p in chars.iterdir() if p.is_dir()):
        try:
            o = Character(d)
        except Exception as e:  # noqa: BLE001
            print("skipped", d.name, e)
            continue
        for a in named(code(o), {"changeanim2"})[0] & set(o.actions):
            for f in o.actions[a]:
                if 5000 <= f["sprite"][0] < 6000:
                    thrown[f["sprite"]].add(d.name)
    images = c.images()
    for s in thrown:
        if s in images:
            need[s].add("thrown")
    body = body_v1(c.file("sprite"))
    if body is None:
        body = set(images)
    for a in acts - set(why):
        for f in c.actions[a]:
            if f["sprite"] in body and f["sprite"] in images and f["sprite"] not in need:
                need[f["sprite"]].add("unclear")
    absent = sorted(s for s in need if s not in images)
    wanted_absent = sorted(s for s in thrown if s not in images)
    draw = sorted(s for s in need if s in images and s in body)
    effects = sorted(s for s in need if s in images and s not in body)
    seen, same = {}, {}
    for s in draw:
        im, axis = images[s]
        key = (im.size, im.tobytes())
        if key in seen: same[s] = seen[key]
        else: seen[key] = s
    unique = [s for s in draw if s not in same]
    unused = sorted(acts - set(why))
    only_unused = sorted({f["sprite"] for a in unused for f in c.actions[a] if need.get(f["sprite"]) == {"unclear"}})
    t = lambda s: f"{s[0]}-{s[1]}"  # noqa: E731
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps({"fighter": who, "draw": [{"sprite": t(s), "size": list(images[s][0].size), "axis": list(images[s][1]), "why": sorted(need[s]),
        "animations": sorted(a for a in why if any(f["sprite"] == s for f in c.actions[a]))} for s in unique],
        "same": {t(a): t(b) for a, b in same.items()}, "effects": [t(s) for s in effects], "missing_in_file": [t(s) for s in absent],
        "thrown_but_missing": {t(s): sorted(thrown[s]) for s in wanted_absent},
        "unused_animations": unused, "drawings_only_in_unused": [t(s) for s in only_unused], "calculated": sorted(set(loose))}, indent=1) + "\n", encoding="utf-8", newline="\n")
    if len(sys.argv) > 4:
        out = Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
        for s in [*unique, *effects]: images[s][0].save(out / f"{t(s)}.png")
    print(f"{len(acts)} animations: {len(why)} used, {len(unused)} started by nothing")
    print(f"DRAW {len(unique)} | identical copies {len(same)} | effects kept {len(effects)} | missing in her file {len(absent)}")
    print("of these, only in animations nothing seems to start (drawn too):", len(only_unused), "| other fighters' throws ask for", len(thrown), "drawings,", len(wanted_absent), "of them missing")
    print("calculated:", sorted(set(loose)))


if __name__ == "__main__":
    main()
