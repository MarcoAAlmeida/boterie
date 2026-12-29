"""Splits Ryo's list of drawings: those vanilla Ryu shows, and those only Evil or Master Ryu shows (for the gang, later). Local, no GPU.

Usage: python -X utf8 studio/scripts/ryo-poses.py C:/Games/Pulp-Fight/chars/ryu
Follows Ryu's code from state to state once per version (var(1): 1 vanilla, 2 Evil, 3 Master). A drawing leaves the list only when
Evil or Master reaches it and vanilla never does; one that nothing reaches stays. Rewrites characters/ryo/ikemen/poses.json and poses.md.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT.parent / "jaime/research/ikemen"))
from character import actions, text  # noqa: E402

D, OUT = Path(sys.argv[1]), ROOT / "studio/characters/ryo/ikemen"
CODE = ["ryucmd.cmd", "ryucmd.cns", *(f"states/ryu{n}" for n in ("system.st", "normal.st", "special.st", "super.st", "helper.st", "zss.zss"))]
PARTS = [("Basics, jumps, guard", 0, 179), ("Entrances, wins, taunts", 180, 199), ("Normal moves", 200, 299), ("Special entrances and poses", 350, 359),
         ("Dodges, rolls, power charge", 700, 799), ("Throws", 800, 899), ("Special moves", 1000, 2999), ("Super moves", 3000, 4999),
         ("Hit, falling, dizzy", 5000, 5999), ("Other fighters' effects on him", 6000, 99999)]


def fold(s, mode):
    """Puts the version's number in, and works out the comparisons and choices that depend only on it"""
    s = re.sub(r"(?i)(?<![\w,] )(?<!\w)var\(1\)\s*=\s*\[2,\s*3\]", str(int(mode in (2, 3))), s)
    for op, f in (("!=", lambda a: mode != a), ("<=", lambda a: mode <= a), ("=", lambda a: mode == a)):
        s = re.sub(rf"(?i)(?<!\w)(?<!enemy, )(?<!p2, )var\(1\)\s*{op}\s*(\d)", lambda m, f=f: str(int(f(int(m[1])))), s)
    while m := re.search(r"(?i)ifelse\(([01]),\s*([^,()]+),\s*([^,()]+)\)", s):
        s = s[:m.start()] + (m[2] if m[1] == "1" else m[3]) + s[m.end():]
    return s


def false(cond):
    return any(re.fullmatch(r"0", p.strip()) for p in cond.split("&&")) and "||" not in cond


def reach(mode):
    blocks, now = defaultdict(list), None
    for name in CODE:
        for b in re.split(r"(?m)^\s*(?=\[)", re.sub(r"[;#][^\n]*", "", text(D / name).replace("\r", ""))):
            if m := re.match(r"(?i)\[statedef\s+(-?\d+)", b):
                now = int(m[1])
            blocks[now].append(fold(b, mode))
    todo, seen, anims = [s for s in blocks if s is not None and (s < 0 or s < 200 or 5000 <= s < 5900 or s == 5902)], set(), set()
    versions = {185, 186, 187, 199}  # wins and taunt the code hands to Evil or Master by name
    todo = [s for s in todo if s not in versions]
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        for b in blocks.get(s, []):
            lines = [(k.lower(), v) for k, v in re.findall(r"(?mi)^\s*([\w.]+)\s*=\s*([^\n]+)", b)]
            if any(k == "triggerall" and false(v) for k, v in lines):
                continue
            groups = defaultdict(list)
            for k, v in lines:
                if re.fullmatch(r"trigger\d+", k):
                    groups[k].append(v)
            if groups and all(any(false(v) for v in g) for g in groups.values()):
                continue
            kind = next((v.strip().lower() for k, v in lines if k == "type"), "")
            for k, v in lines:
                nums = {int(n) for n in re.findall(r"(?<![\w.])\d+", v)}
                if m := re.search(r"(?i)(\d+)\s*\+\s*\(?\s*random\s*%\s*(\d+)", v):
                    nums |= set(range(int(m[1]), int(m[1]) + int(m[2])))
                if k == "anim" or (k == "value" and "changeanim" in kind):
                    anims |= nums
                if (k == "value" and kind in ("changestate", "selfstate")) or k in ("stateno", "p1stateno"):
                    todo += nums & set(blocks)
            if "zss" in str(CODE) and "{" in b:
                for n in re.findall(r"(?i)(?:changestate|helper)\{[^}]*?(?:value|stateno):\s*(\d+)", b):
                    todo.append(int(n))
                anims |= {int(n) for n in re.findall(r"(?i)(?:changeanim2?\{[^}]*?value|anim):\s*(\d+)", b)}
    return anims


def main():
    air = actions(text(D / "ryuanim.air"))
    data = json.loads((OUT / "poses.json").read_text("utf-8"))
    every = data["draw"] + data.get("gang_only", [])
    mine, others = reach(1), reach(2) | reach(3)
    back = defaultdict(set)
    for a, frames in air.items():
        for f in frames:
            back["%d-%d" % f["sprite"]].add(a)
    copies = defaultdict(set)
    for a, b in data["same"].items():
        copies[b] |= back[a]
    keep, gang = [], []
    for d in every:
        used = back[d["sprite"]] | copies[d["sprite"]]
        (gang if used & others and not used & mine else keep).append(d)
    key = lambda d: tuple(map(int, d["sprite"].split("-")))  # noqa: E731
    keep.sort(key=key), gang.sort(key=key)
    data.update(draw=keep, gang_only=gang)
    (OUT / "poses.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")

    def table(rows):
        out = ""
        for name, a, b in PARTS:
            g = defaultdict(list)
            for d in rows:
                if a <= key(d)[0] <= b:
                    g[key(d)[0]].append(key(d)[1])
            if g:
                out += f"| {name} | {sum(map(len, g.values()))} | {'; '.join(f'{k}: ' + ', '.join(map(str, v)) for k, v in g.items())} |\n"
        return "| Part | Drawings | Numbers in Ryu's file (group: items) |\n| --- | --- | --- |\n" + out

    (OUT / "poses.md").write_text(f"""# Ryo's fighter: every drawing he needs

From vanilla Ryu (`normalryu.def` in `C:/Games/Pulp-Fight/chars/ryu`), 2026-12-28. Every picture in Ryu's own colours was looked at on
contact sheets; pictures with colours of their own (effects) were not. Sizes and animations: `poses.json`.

**{len(keep)} drawings.** Fireballs, lightning and explosions are kept as they are.
Not drawn: {len(data['not_drawn'])} joke pictures (sacks, a cat, the squashed Ryu, a stranger in a red cape): decide at the build.

{table(keep)}
## Only Evil or Master Ryu: {len(gang)}, not for Ryo

Marco (2026-12-28): only vanilla Ryu becomes Ryo; the other versions will be members of the gang, for later issues.
Separated by `studio/scripts/ryo-poses.py`, which follows the code; look at them once more before the full run.

{table(gang)}""", encoding="utf-8", newline="\n")
    print(len(every), "bodies:", len(keep), "for Ryo,", len(gang), "only for the gang:", sorted({key(d)[0] for d in gang}))


main()
