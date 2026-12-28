"""Puts Bootleg Dalva's accepted pictures on Pulp Fight's screens: her own stage, her arcade intro and ending, and the start menu's slideshow,
continue and game over screens. Runs locally. Run bootleg-build.py first.

Usage: python -X utf8 studio/scripts/bootleg-screens.py <game folder>
Safe to run again. The settings it changes are kept once as system.before-bootleg.def and select.before-bootleg.def.
"""
import re
import shutil
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

bootleg = import_module("bootleg-build")
skin = import_module("pulp_fight_skin")
sff = skin.sff
GAME = Path(sys.argv[1])
W, H = 1280, 720
ENERGY = (3400, 3450)  # the super moves that throw energy
# scene: ticks, and whether the picture pans up (+1) or down (-1)
INTRO = [("mask", 200, 1), ("taxi", 200, -1), ("guard-door", 200, 1), ("knee-rooftop", 200, 1), ("kick-alley", 160, -1)]
ENDING = [("guard-ring", 200, 1), ("kick-bar", 200, -1), ("spin-stairs", 200, 1), ("ending-bar", 260, 1), ("ending-door", 300, 1)]

# the start menu's slideshow: picture, its width on the screen, how far it is moved left and up
SLIDES = [("title", 1000, 0, 70), ("TAXI", 1500, 500, 60), ("windup-docks", 960, 140, 30), ("knee-rooftop", 900, 60, 10), ("taxi", 960, 170, 20),
          ("blast-street", 960, 0, 30), ("kick-alley", 900, 60, 30), ("guard-door", 960, 130, 40), ("ending-door", 960, 150, 40), ("guard-ring", 900, 60, 10)]
HOLD, FADE = 270, 45  # ticks, 60 a second


def load(p):
    return p.read_bytes().decode("utf-8")


def save(p, s):
    p.write_bytes(s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


def wide(name, top):
    """The screen-shaped part of a square picture that starts at this height (0 to 1)"""
    im = bootleg.picture(name)
    h = round(im.width * H / W)
    y = round((im.height - h) * top)
    return im.crop((0, y, im.width, y + h)).resize((W, H), Image.LANCZOS)


def slide(name, width, left, up):
    """A picture on the left of the screen that fades to black on the right, under the menu"""
    im = Image.open(skin.ART["taxi"]).convert("RGB") if name == "TAXI" else bootleg.picture(name)
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = Image.new("RGB", (W, H), (10, 8, 14))
    out.paste(im, (-left, -up))
    end = min(W, width - left)
    fade = Image.new("L", (W, 1))
    fade.putdata([round(255 * min(1, max(0, (end - 4 - x) / 330))) for x in range(W)])
    return Image.composite(out, Image.new("RGB", (W, H), (10, 8, 14)), fade.resize((W, H))).convert("RGBA")


def show():
    """Two layers: the picture that stays, and the next one fading in over it"""
    n = len(SLIDES)
    under = "".join(f"100,{i}, 0,0, {HOLD + FADE + 1}\n" for i in range(n))
    over = ""
    for i in range(n):
        k = (i + 1) % n
        over += f"100,{k}, 0,0, {HOLD}, , AS0D256\n100,{k}, 0,0, {FADE}, , AS0D256\nInterpolate Blend\n100,{k}, 0,0, 1, , AS256D0\n"
    layer = "[TitleBG Slides {0}]\ntype = anim\nactionno = {0}\nlayerno = 0\nstart = -640,0\n\n"
    return f"[Begin Action 9100]\n{under}\n[Begin Action 9101]\n{over}\n" + layer.format(9100) + layer.format(9101)


def story(path, scenes):
    pictures = {(0, i): bootleg.picture(n).resize((W, W), Image.LANCZOS) for i, (n, _, _) in enumerate(scenes)}
    path.with_suffix(".sff").write_bytes(sff(pictures))
    out = f"[Info]\nlocalcoord = {W},{H}\n\n[SceneDef]\nspr = {path.stem}.sff\nstartscene = 0\n"
    for i, (_, ticks, way) in enumerate(scenes):
        far = W - H
        start, speed = (-far, far / ticks) if way > 0 else (0, -far / ticks)
        out += (f"\n[Scene {i}]\nfadein.time = 15\nfadeout.time = 15\nclearcolor = 0,0,0\nend.time = {ticks}\nbg.name = S{i}\n"
                f"\n[S{i}Def]\n\n[S{i} Picture]\ntype = normal\nspriteno = 0,{i}\nstart = -640,{start}\nvelocity = 0,{speed:.4f}\n")
    save(path, out)


def one_picture(path, im, ticks):
    path.with_suffix(".sff").write_bytes(sff({(0, 0): im}))
    save(path, f"[Info]\nlocalcoord = {W},{H}\n\n[SceneDef]\nspr = {path.stem}.sff\nstartscene = 0\n\n[Scene 0]\nfadein.time = 30\nfadeout.time = 60\n"
               f"clearcolor = 0,0,0\nend.time = {ticks}\nbg.name = S0\n\n[S0Def]\n\n[S0 Picture]\ntype = normal\nspriteno = 0,0\nstart = -640,0\n")


def alley():
    """Her stage: the empty alley, a little wider than the screen so that the camera can move; the neon's garbled letters go dark"""
    im = bootleg.picture("stage-alley").resize((1600, 1600), Image.LANCZOS).crop((0, 330, 1600, 1330))
    (GAME / "stages/bootleg-alley.sff").write_bytes(sff({(0, 0): im, (9000, 0): im.resize((480, 300), Image.LANCZOS), (9000, 1): im.resize((960, 600), Image.LANCZOS)}))
    s = load(GAME / "stages/pulp-roof.def")
    for key, value in {"name": '"Behind the club"', "boundhigh": str(H - im.height), "spr": "stages/bootleg-alley.sff", "start": f"-800,{H - im.height}", "bgmusic": "", "zoffset": "640"}.items():
        s, n = re.subn(rf"(?m)^{key} = [^\r\n]*", f"{key} = {value}", s)
        assert n == 1, key
    save(GAME / "stages/bootleg-alley.def", s)


def logo():
    """PULP FIGHT, in the place of the engine's own logo"""
    im = Image.new("RGBA", (620, 150))
    d = ImageDraw.Draw(im)
    f = skin.font(92)
    d.text((316, 82), "PULP FIGHT", font=f, fill=(18, 14, 20), stroke_width=8, stroke_fill=(18, 14, 20), anchor="mm")
    d.text((308, 72), "PULP FIGHT", font=f, fill=(250, 204, 40), stroke_width=5, stroke_fill=(150, 20, 24), anchor="mm")
    return im


def cut_ins(her):
    """An accepted picture slides in behind her when a super move starts: the blue one for thrown energy, the red one for kicks"""
    sheet = ikemen_sff.read(her / "Sprite.sff")
    for i, (name, top) in enumerate((("super-cut-in", .02), ("super-kick", .03))):
        im = bootleg.picture(name)
        h = im.width * 9 // 16
        y = round(im.height * top)
        im = im.crop((0, y, im.width, y + h)).resize((800, 450), Image.LANCZOS)
        framed = Image.new("RGBA", (816, 466), (18, 14, 20, 255))
        framed.paste(im, (8, 8))
        sheet[9200, i] = (framed, (0, 0))
    import_module("ikemen-build").write_sff(her / "Sprite.sff", sheet)
    air = her / "Anim.air"
    text = air.read_bytes().decode("latin-1")
    if "[Begin Action 9200]" not in text:
        text += "".join(f"\r\n\r\n[Begin Action {9200 + i}]\r\n9200,{i}, 0,0, 44,,,0.25,0.25\r\n" for i in range(2))
        air.write_bytes(text.encode("latin-1"))
    p = her / "States/Super.st"
    out, state, n = [], 0, 0
    text = p.read_bytes().decode("latin-1")
    if "Cut-in" in text:
        return
    for block in re.split(r"(?m)(?=^\[)", text):
        if m := re.match(r"(?i)\[statedef\s+(\d+)", block):
            state = int(m[1])
        if re.search(r"(?mi)^type\s*=\s*superpause", block):
            when = "\r\n".join(x.rstrip() for x in block.splitlines() if re.match(r"(?i)trigger", x))
            anim = 9200 if state in ENERGY else 9201
            out.append(f"[State {state}, Cut-in]\r\ntype = Explod\r\n{when}\r\nanim = {anim}\r\nID = 9200\r\nposType = Back\r\npos = -66, 44\r\n"
                       "vel = 1.5, 0\r\nsprPriority = -5\r\nremoveTime = 44\r\nsuperMoveTime = -1\r\npauseMoveTime = -1\r\nownPal = 1\r\n\r\n")
            n += 1
        out.append(block)
    p.write_bytes("".join(out).encode("latin-1"))
    print(n, "super moves with a cut-in")


def big_figures():
    """portraitscale also shrinks the animated figures on the select and versus screens; for sharp portraits, undo that"""
    p = GAME / "external/script/start.lua"
    s = load(p)
    old = "\t\t\t\t\tyscale = yscale * (charData.cns_scale[2] or 1)"
    new = old + "\n\t\t\t\t\tif charData.portraitscale < 0.5 then -- sharp portraits (Bootleg Dalva)\n\t\t\t\t\t\txscale, yscale = xscale / charData.portraitscale, yscale / charData.portraitscale\n\t\t\t\t\tend"
    if "sharp portraits" not in s:
        raw = p.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        assert raw.count(old) == 1
        p.write_bytes(raw.replace(old, new.replace("\n", nl)).encode("utf-8"))


def section(s, name):
    a = re.search(rf"(?mi)^\[{re.escape(name)}\]", s).start()
    return a


def main():
    alley()
    big_figures()
    her = GAME / "chars/Bootleg"
    cut_ins(her)
    story(her / "intro.def", INTRO)
    story(her / "ending.def", ENDING)
    d = load(her / "Bootleg.def")
    d = re.sub(r"(?m)^;?\[Arcade\]", "[Arcade]", d)
    d = re.sub(r"(?m)^;?(intro|ending)\.storyBoard", r"\1.storyboard", d)
    save(her / "Bootleg.def", d)

    system, select = GAME / "data/ikemen1/system.def", GAME / "data/select.def"
    for p in (system, select):
        keep = p.with_name(p.stem + ".before-bootleg.def")
        if not keep.exists():
            shutil.copy2(p, keep)
    old = ikemen_sff.read(GAME / "data/ikemen1/system.sff")
    s = load(system.with_name("system.before-bootleg.def")).replace("\r\n", "\n")
    # title: the poster in place of the sky and clouds; its own picture file
    logos = {k: old[k][0] for k in [(98, 0)]}
    sheet = {(100, i): (slide(*x), (0, 0)) for i, x in enumerate(SLIDES)} | {(0, 0): (logo(), (0, 0))} | {k: (im.convert("RGBA"), old[k][1]) for k, im in logos.items()}
    import_module("ikemen-build").write_sff(GAME / "data/ikemen1/bootleg-title.sff", sheet)
    a, b = section(s, "TitleBGdef"), section(s, "Infobox")
    t = s[a:b]
    t = t.replace("[TitleBGdef]\n", "[TitleBGdef]\nspr = ikemen1/bootleg-title.sff\n", 1)
    for name in ("Background Sky", "Background Clouds Top", "Background Clouds Bottom", "Background Black Bars", "Title LogoShadow", "Title Logo 2"):
        t = re.sub(rf"\[TitleBG {name}\]\n(?:(?!\n\[).)*?(?=\n\[)", "", t, flags=re.S)
    t, n = re.subn(r"(\[TitleBG Title Logo\]\n(?:(?!\n\[).)*?start = )-250,155", r"\g<1>10,70", t, flags=re.S)
    assert n == 1
    t = t.replace("[TitleBG Background Black Menu Bars]", show() + "[TitleBG Background Black Menu Bars]", 1)
    s = s[:a] + t + s[b:]
    # the engine's demo fight starts when the whole show has played once
    s, n = re.subn(r"(?m)^title\.waittime = \d+", f"title.waittime = {len(SLIDES) * (HOLD + FADE + 1)}", s)
    assert n == 1, "title.waittime"
    # continue: her picture behind the count
    (GAME / "data/ikemen1/bootleg-continue.sff").write_bytes(sff({(0, 0): wide("continue", .35)}))
    a, b = section(s, "Continuebgdef"), section(s, "Game Over Screen")
    s = s[:a] + ("[Continuebgdef]\nspr = ikemen1/bootleg-continue.sff\n\n[ContinueBG Picture]\ntype = normal\nspriteno = 0,0\nstart = -640,0\n\n"
                 ";-------------------------------------------------------------------\n;Game over screen definition\n") + s[b:]
    s, n = re.subn(r"(?m)^gameover\.enabled = 0", "gameover.enabled = 1", s)
    assert n == 1
    s, n = re.subn(r"(?m)^storyboard = gameover\.def", "storyboard = ikemen1/bootleg-gameover.def", s)
    assert n == 1
    one_picture(GAME / "data/ikemen1/bootleg-gameover.def", wide("game-over", .3), 420)
    save(system, s)
    q = load(select).replace("\r\n", "\n")
    q, n = re.subn(r"(?m)^Bootleg/Bootleg\.def, stages/[^,\n]*", "Bootleg/Bootleg.def, stages/bootleg-alley.def", q)
    assert n == 1
    if "\nstages/bootleg-alley.def" not in q:
        q = q.replace("\nstages/stage1.def", "\nstages/bootleg-alley.def\nstages/stage1.def", 1)
    save(select, q)
    print("stage, intro, ending, title, continue and game over ->", GAME)


if __name__ == "__main__":
    main()
