"""Fixes the size of thrown fighters in Pulp Fight. Runs locally; safe to run again.

Usage: python -X utf8 studio/scripts/throw-scale.py <character folder> [...]        e.g. ~/pub/pulp-fight/game/chars/Estela
The engine shows a thrown fighter at the scale in the thrower's animation file, and our fighters' drawings are 3.7 times the usual size. The rule for ours:
  - their animations of a thrown opponent have no scale, so an old fighter keeps the usual size;
  - each of ours shrinks themselves whenever they are shown in someone else's animation. Nobody needs to know who the other one is.
"""
import re
import sys
from pathlib import Path

NL = "\r\n"
STATE = NL.join(("[State -4, Our size in a throw]", "type = angledraw", "trigger1 = animplayerno != playerno", "scale = 0.27027, 0.27027", "ignorehitpause = 1")) + NL
SCALE = re.compile(r"(?m)^([^;\r\n]*?),+0\.27027,0\.27027[ \t]*(?=\r?$)")


def thrown(code):
    """The numbers of the animations this code gives to a thrown opponent."""
    out = set()
    for block in re.split(r"(?m)(?=^\[)", code):
        if re.search(r"(?mi)^type\s*=\s*changeanim2", block):
            m = re.search(r"(?mi)^value\s*=\s*(\d+)[ \t]*(?:;.*)?\r?$", block) or sys.exit("a thrown animation that isn't a plain number:\n" + block)
            if int(m[1]) // 1000 != 5:  # a falling animation every fighter has
                out.add(int(m[1]))
    return out


def main():
    for folder in map(Path, sys.argv[1:]):
        d = next(p for p in sorted(folder.glob("*.def")) if re.search(r"(?mi)^\s*anim\s*=", p.read_text("latin-1")))
        text = d.read_text("latin-1")
        value = lambda k: [folder / v.strip().replace("\\", "/") for v in re.findall(rf"(?mi)^\s*{k}\s*=\s*([^;\r\n]+)", text)]
        code = {f: f.read_bytes().decode("latin-1") for f in dict.fromkeys(value(r"(?:cns|st\d*)"))}
        numbers = set().union(*map(thrown, code.values()))
        added = not any(re.search(r"(?i)animplayerno\s*!=\s*playerno", s) for s in code.values())
        if added:
            home = next(iter(code))
            if any(re.search(r"(?mi)^\[statedef\s+-4\]", s) for s in code.values()):
                sys.exit(f"{folder.name} has a state -4 already: add the rule to it")
            home.write_bytes((code[home].rstrip() + NL * 2 + "[Statedef -4]" + NL * 2 + STATE).encode("latin-1"))
        air = value("anim")[0]
        parts, done, changed = re.split(r"(?mi)^(?=[ \t]*\[begin action)", air.read_bytes().decode("latin-1")), set(), 0
        for i, b in enumerate(parts):
            m = re.match(r"(?i)\s*\[begin action\s+(\d+)", b)
            if m and int(m[1]) in numbers:
                done.add(int(m[1]))
                parts[i], n = SCALE.subn(r"\1", b)
                changed += n
        if done != numbers:
            sys.exit(f"{folder.name}: animations missing: {numbers - done}")
        if changed:
            air.write_bytes("".join(parts).encode("latin-1"))
        print(folder.name, "thrown animations:", sorted(numbers), "| pictures set to the usual size:", changed, "| rule added:", added)


if __name__ == "__main__":
    main()
