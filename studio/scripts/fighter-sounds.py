"""Every sound of an IKEMEN fighter, and where her code plays it. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/fighter-sounds.py list <fighter folder> <json to write> [version] [folder for the .wav files]
       python -X utf8 studio/scripts/fighter-sounds.py pages <game folder>     Pulp Fight's lists and the run to listen to them
version: for Ryu's files, which hold three fighters in one: var(1) is 1 for the plain one (Ryo), 2 for Evil, 3 for Master.
pages: writes studio/characters/sounds/list.md (what is King's, Ryu's or ours, with the names in king.json and ryo.json there; it stops
if a sound that is heard has no name) and studio/outputs/pulp-fight/sounds-1, with sounds-1.json for studio-run.py.
The code is followed from state to state, so a sound that only another version plays is listed as never heard. A sound is "heard" when
a state that can be reached plays it, a hit names it, or the engine does (11,0: the knock-out cry).
"""
import hashlib
import io
import json
import re
import struct
import sys
import wave
from collections import defaultdict
from pathlib import Path

HITS = "a hit"
ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "studio/characters/sounds"
KINDS = {"voice": "Voice", "move": "Moves", "hit": "Hits", "system": "Supers, parries and other signals"}


def read_snd(path):
    """{(group, item): the .wav's bytes}, in the file's order"""
    b = Path(path).read_bytes()
    if b[:11] != b"ElecbyteSnd":
        sys.exit(f"{path}: not a .snd file")
    n, at = struct.unpack_from("<2I", b, 16)
    out = {}
    for _ in range(n):
        nxt, ln, g, i = struct.unpack_from("<2I2i", b, at)
        out.setdefault((g, i), b[at + 16:at + 16 + ln])  # the engine uses the first of two with the same number
        if nxt <= at:
            break
        at = nxt
    return out


def seconds(data):
    with wave.open(io.BytesIO(data)) as w:
        return w.getnframes() / w.getframerate()


def fold(s, version):
    """Puts the version's number in, and works out what depends only on it"""
    if version is None:
        return s
    own = r"(?<!enemy, )(?<!p2, )(?<!\w)"
    s = re.sub(own + r"var\(1\)\s*=\s*\[2,\s*3\]", str(int(version in (2, 3))), s, flags=re.I)
    for op, f in (("!=", lambda a: version != a), ("<=", lambda a: version <= a), ("=", lambda a: version == a)):
        s = re.sub(own + rf"var\(1\)\s*{op}\s*(\d)", lambda m, f=f: str(int(f(int(m[1])))), s, flags=re.I)
    return s


def split(s, sep=","):
    """Splits at the separators that are outside brackets"""
    out, depth = [""], 0
    for ch in s:
        depth += (ch in "([") - (ch in ")]")
        if ch == sep and depth == 0:
            out.append("")
        else:
            out[-1] += ch
    return [x.strip() for x in out]


def values(e, known):
    """Every number an expression can give; None when it depends on something else"""
    e = e.strip()
    while e.startswith("(") and e.endswith(")") and len(split(e[1:-1], ")")) == 1:
        e = e[1:-1].strip()
    if re.fullmatch(r"-?\d+", e):
        return {int(e)}
    if m := re.fullmatch(r"(?i)ifelse\s*\((.*)\)", e, re.S):
        cond, a, b = split(m[1])
        cond = cond.strip("() ")
        some = [x for c, x in ((cond != "0", a), (cond != "1", b)) if c]
        got = [values(x, known) for x in some]
        return None if None in got else set().union(*got)
    if m := re.fullmatch(r"(?i)(?:(\d+)\s*\+\s*)?\(?\s*random\s*%\s*(\d+)\s*\)?", e):
        return {int(m[1] or 0) + k for k in range(int(m[2]))}
    if m := re.fullmatch(r"(?i)var\((\d+)\)", e):
        return known.get(int(m[1]))
    return None


def false(cond):
    return "||" not in cond and any(p.strip(" ()") == "0" for p in cond.split("&&"))


def blocks(folder, version):
    """[(state, its title, the block's title, [(key, value)])] of all her code"""
    d = next(p for p in sorted(folder.glob("*.def")) if re.search(r"(?mi)^\s*sound\s*=", p.read_text("latin-1")) and (version is None or "evil" not in p.name))
    text = d.read_text("latin-1")
    files = [x.strip().replace("\\", "/") for x in re.findall(r"(?mi)^\s*(?:st\d*|cns|cmd)\s*=\s*([^;\r\n]+)", text)]
    out, zss = [], ""
    for f in dict.fromkeys(files):
        if f.endswith(".zss"):
            zss += (folder / f).read_text("latin-1")
            continue
        state, title, group, lines = None, "", "", (folder / f).read_text("latin-1").splitlines()
        for n, line in enumerate(lines):
            s = line.strip()
            if m := re.match(r"(?i)\[statedef\s+(-?\d+)", s):
                near = [x.strip() for x in lines[max(0, n - 4):n] if re.match(r"\s*;.*[A-Za-z]{2}", x)]
                own = near[-1].strip(";=-<> ") if near else ""
                group = own if near and "<" in near[-1] else next((x.strip(";=-<> ") for x in near if "<" in x), group)
                state, title = int(m[1]), group if own == group else f"{group}: {own}"
                out.append((state, title, "", []))
            elif m := re.match(r"\[([^\]]*)\]?", s):
                out.append((state, title, m[1].split(",", 1)[-1].strip(), []))
            elif out and (m := re.match(r"([\w.]+)\s*=\s*([^;]*)", s)):
                out[-1][3].append((m[1].lower(), fold(m[2].strip(), version)))
    sound = re.search(r"(?mi)^\s*sound\s*=\s*([^;\r\n]+)", text)[1].strip()
    return folder / sound, out, zss


def live(lines):
    if any(k == "triggerall" and false(v) for k, v in lines):
        return False
    groups = defaultdict(list)
    for k, v in lines:
        if re.fullmatch(r"trigger\d+", k):
            groups[k].append(v)
    return not groups or not all(any(false(v) for v in g) for g in groups.values())


EVILS = {185, 186, 187, 199, 354, 356, 368, 4099, 5982}  # intros, wins and a taunt the code gives to Evil or Master by name or by the move before


def reached(code, only_others):
    """The states the engine starts, and those started from them"""
    by = defaultdict(list)
    for state, _, _, lines in code:
        by[state].append(lines)
    todo = [s for s in by if s is not None and (s < 200 or 5000 <= s < 5950)]
    seen = set()
    while todo:
        s = todo.pop()
        if s in seen or s in only_others:
            continue
        seen.add(s)
        for lines in filter(live, by[s]):
            kind = next((v.lower() for k, v in lines if k == "type"), "")
            for k, v in lines:
                if (k == "value" and kind in ("changestate", "selfstate", "targetstate")) or k in ("stateno", "p1stateno", "p2stateno"):
                    todo += {int(n) for n in re.findall(r"(?<![\w.])\d+", v)} & set(by)
    return seen


def listing(folder, version):
    snd, code, zss = blocks(folder, version)
    sounds = read_snd(snd)
    states = reached(code, EVILS if version == 1 else set())
    known = defaultdict(set)
    for _, _, _, lines in code:
        for _, v in lines:
            for n, x in re.findall(r"var\((\d+)\)\s*:=\s*(\d+)", v):
                known[int(n)].add(int(x))
    uses, loose = defaultdict(list), []

    def use(expr, state, title, what, channel):
        conds = re.findall(r"(?i)ifelse\s*\(\s*(\w+)\s*,", expr)  # one condition that chooses both numbers: each answer apart
        if twice := next((c for c in conds if conds.count(c) > 1 and not c.isdigit()), None):
            for yes in "10":
                use(re.sub(rf"(?i)(ifelse\s*\(\s*){twice}\s*,", rf"\g<1>{yes},", expr), state, title, what, channel)
            return
        pair = split(expr)
        g, i = values(pair[0], known), values(pair[1], known) if len(pair) > 1 else {0}
        if g is None or i is None:
            return loose.append(expr)
        for k in ((a, b) for a in g for b in i):
            u = {"state": state, "move": title, "what": what, "channel": channel, "reached": state is None or state in states}
            if u not in uses[k]:
                uses[k].append(u)
    for state, title, label, lines in code:
        if not live(lines):
            continue
        d = dict(lines)
        if d.get("type", "").lower() == "playsnd" and not re.match(r"(?i)f", d.get("value", "f")):
            use(d["value"], state, title, label, d.get("channel", ""))
        for k in ("hitsound", "guardsound", "sound"):
            v = d.get(k, "")
            if re.match(r"(?i)s\s*\d", v):
                use(v[1:], state, title, HITS if k == "hitsound" else "a guard" if k == "guardsound" else "super pause", "")
    for v in re.findall(r"(?is)playsnd\s*\{\s*value:\s*([^;}]+)", zss):
        if not (version == 1 and v.strip().startswith("15")):  # the other half of "if var(1) != 2"
            use(v, None, "tag team", "", "0")
    if (11, 0) in sounds:
        uses[11, 0].append({"state": None, "move": "knock-out", "what": "the engine plays it", "channel": "0", "reached": True})
    rows = [{"sound": f"{g},{i}", "seconds": round(seconds(b), 2), "sha256": hashlib.sha256(b).hexdigest(),
             "heard": any(u["reached"] for u in uses[g, i]), "uses": uses[g, i]} for (g, i), b in sounds.items()]
    absent = sorted(f"{g},{i}" for (g, i), u in uses.items() if u and (g, i) not in sounds and any(x["reached"] for x in u))
    return sounds, rows, absent, sorted(set(loose))


def table(rows, also):
    out = []
    for kind, title in KINDS.items():
        some = [r for r in rows if r["kind"] == kind]
        out += [f"### {title}: {len(some)}", "", f"| Sound | When it is heard | Seconds | {also[0]} |", "| --- | --- | --- | --- |"]
        out += [f"| {r['sound']} | {r['name']} | {r['seconds']:.2f} | {also[1](r)} |" for r in some] + [""]
    return out


def pages(game):
    chars = game / "chars"
    all_of = {}
    for who, folder, names, version in (("Dalva", "Dalva", "king", None), ("Ryo", "Ryo", "ryo", 1), ("King", "King", "king", None)):
        names = json.loads((HERE / f"{names}.json").read_text("utf-8"))
        sounds, rows, _, _ = listing(chars / folder, version)
        heard = [r for r in rows if r["heard"]]
        if none := [r["sound"] for r in heard if r["sound"] not in names]:
            sys.exit(f"{who}: no name for {none}")
        for r in heard:
            r["kind"], r["name"] = names[r["sound"]]
            r["bytes"] = sounds[tuple(map(int, r["sound"].split(",")))]
        all_of[who] = heard
        print(f"{who}: {len(rows)} in the file, {len(heard)} heard")
    if read_snd(chars / "Dalva/Sound.snd") != read_snd(chars / "Bootleg/Sound.snd"):
        sys.exit("Bootleg's sounds are no longer Dalva's: list her apart")
    king = {r["sha256"] for r in all_of["King"]}
    ryo = {r["sha256"]: r["sound"] for r in all_of["Ryo"]}
    dalva = {r["sha256"]: r["sound"] for r in all_of["Dalva"]}
    lines = ["# Sounds of our fighters", "", "Written by `studio/scripts/fighter-sounds.py pages`; the names are in `king.json` and `ryo.json`. The songs are in `songs.md`.",
             "The numbers are the engine's: group, item. Sounds in the files that nothing plays are left out.", ""]
    for who, title in (("King", "King, by Jmorphman"), ("Dalva", "Dalva and Bootleg Dalva (the same file)"), ("Ryo", "Ryo Nakamura (Ryu's file, plain Ryu's part)")):
        rows = all_of[who]
        other = ("Same as Ryo's", lambda r: ryo.get(r["sha256"], "")) if who != "Ryo" else ("Same as Dalva's", lambda r: dalva.get(r["sha256"], ""))
        if who == "Dalva":
            rows = [r for r in rows if r["sha256"] not in king]
            lines += [f"## {title}: {len(all_of[who])}", "", f"All {len(all_of['King'])} of King's above, plus these {len(rows)}, copied from Ryu with the Hadouken moves.", ""]
        else:
            lines += [f"## {title}: {len(rows)}", ""]
        lines += table(rows, other)
    (HERE / "list.md").write_text("\n".join(lines).rstrip() + "\n", "utf-8", newline="\n")

    both = set(ryo) & set(dalva)
    is_voice = lambda r: r["kind"] == "voice"  # noqa: E731
    groups = {
        "dalva-voice": ("Dalva and Bootleg: voice", [r for r in all_of["Dalva"] if is_voice(r)]),
        "ryo-voice": ("Ryo: voice", [r for r in all_of["Ryo"] if is_voice(r)]),
        "shared": ("Effects all three share", [r for r in all_of["Dalva"] if not is_voice(r) and r["sha256"] in both]),
        "dalva-effects": ("Effects only Dalva and Bootleg have", [r for r in all_of["Dalva"] if not is_voice(r) and r["sha256"] not in both]),
        "ryo-effects": ("Effects only Ryo has", [r for r in all_of["Ryo"] if not is_voice(r) and r["sha256"] not in both]),
    }
    songs = [("jazz-drums.mp3", game / "sound/jazz-drums.mp3", "Jazz Drums: every stage, versus, victory and continue"),
             ("ryuwin.mp3", chars / "Ryo/ryuwin.mp3", "Ryo wins (from Ryu's folder)")]
    out, concepts = ROOT / "studio/outputs/pulp-fight/sounds-1", {}
    order = list(KINDS)
    for g, (title, rows) in groups.items():
        (out / "original" / g).mkdir(parents=True, exist_ok=True)
        names = {}
        for n, r in enumerate(sorted(rows, key=lambda r: order.index(r["kind"])), 1):
            file = f"{n:03}-{r['sound'].replace(',', '-')}.wav"
            (out / "original" / g / file).write_bytes(r["bytes"])
            names[f"original-{file}"] = f"{r['name'][0].upper()}{r['name'][1:]} ({r['sound']})"
        concepts[g] = {"title": title, "names": names}
    (out / "original/songs").mkdir(parents=True, exist_ok=True)
    for file, path, _ in songs:
        (out / "original/songs" / file).write_bytes(path.read_bytes())
    concepts["songs"] = {"title": "Songs", "names": {f"original-{f}": name for f, _, name in songs}}
    (out / "sounds-1.json").write_text(json.dumps({"name": "pulp-fight/sounds-1", "note": "Accept: keep this sound. Reject: replace it with one of ours.",
                                                   "models": {"original": {"label": "In the game now"}}, "concepts": concepts}, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print({c: len(v["names"]) for c, v in concepts.items()}, "->", out)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "pages":
        return pages(Path(sys.argv[2]))
    if len(sys.argv) < 4 or sys.argv[1] != "list":
        sys.exit(__doc__)
    folder, dest = Path(sys.argv[2]), Path(sys.argv[3])
    version = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else None
    sounds, rows, absent, loose = listing(folder, version)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps({"fighter": folder.name, "sounds": rows, "missing_in_file": absent, "not_worked_out": loose}, indent=1) + "\n", "utf-8", newline="\n")
    if len(sys.argv) > 4 and not sys.argv[-1].isdigit():
        out = Path(sys.argv[-1])
        out.mkdir(parents=True, exist_ok=True)
        for (g, i), b in sounds.items():
            (out / f"{g}-{i}.wav").write_bytes(b)
    print(f"{folder.name}: {len(rows)} sounds, {sum(r['heard'] for r in rows)} heard | asked for but not in the file: {absent} | not worked out: {loose}")


if __name__ == "__main__":
    main()
