"""Puts Estela's pictures on Pulp Fight's screens: her stage, her arcade intro and ending, and her slides in the start menu's slideshow.

Usage: python -X utf8 studio/scripts/estela-screens.py <game folder>
Run estela-build.py first; run this again after bootleg-screens.py, which writes the slideshow without her. Safe to run again.
Which try is used is in studio/characters/estela/pictures.json.
"""
import re
import shutil
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402

picture = import_module("estela-build").picture
show = import_module("bootleg-screens")  # reads the game folder from the same place
GAME, W, H, load, save = show.GAME, show.W, show.H, show.load, show.save
ROOT = Path(__file__).resolve().parents[2]
LF = ROOT / "studio/outputs/last-fare"
# scene: ticks, and whether the picture pans to the right (+1) or to the left (-1)
INTRO = [("newsroom", 220, 1), ("typewriter", 240, -1), ("presses", 220, 1), ("roof-door", 260, -1)]
ENDING = [("front-page", 260, 1), ("toast", 280, -1), ("window", 340, 1)]
# her slides: picture, its width on the screen, how far it is moved left and up
SLIDES = [("title", 1180, 0, 0), ("typewriter", 1100, 130, 0), ("roof-door", 1100, 60, 0), ("newsroom", 1100, 60, 0), ("presses", 1100, 60, 0), ("window", 1100, 60, 0)]


def story(path, scenes):
    """Each picture is a little larger than the screen and moves slowly sideways"""
    big = 1400
    pictures = {(0, i): (p := picture(n)).resize((big, round(p.height * big / p.width)), Image.LANCZOS) for i, (n, _, _) in enumerate(scenes)}
    path.with_suffix(".sff").write_bytes(show.sff(pictures))
    out = f"[Info]\nlocalcoord = {W},{H}\n\n[SceneDef]\nspr = {path.stem}.sff\nstartscene = 0\n"
    for i, (_, ticks, way) in enumerate(scenes):
        far, up = big - W, 8  # from the top: her head is there
        out += (f"\n[Scene {i}]\nfadein.time = 20\nfadeout.time = 20\nclearcolor = 0,0,0\nend.time = {ticks}\nbg.name = S{i}\n"
                f"\n[S{i}Def]\n\n[S{i} Picture]\ntype = normal\nspriteno = 0,{i}\nstart = {-W // 2 - (0 if way > 0 else far)},{-up}\nvelocity = {-way * far / ticks:.4f},0\n")
    save(path, out)


def slide(name, width, left, up):
    im = picture(name)
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = Image.new("RGB", (W, H), (10, 8, 14))
    out.paste(im, (-left, -up))
    end = min(W, width - left)
    fade = Image.new("L", (W, 1))
    fade.putdata([round(255 * min(1, max(0, (end - 4 - x) / 330))) for x in range(W)])
    return Image.composite(out, Image.new("RGB", (W, H), (10, 8, 14)), fade.resize((W, H))).convert("RGBA")


def slideshow():
    """Her slides between Dalva's and Bootleg Dalva's"""
    old, hers = [("old", s) for s in show.SLIDES], [("new", s) for s in SLIDES]
    mixed = []
    while old or hers:
        mixed += old[:1] + hers[:1]
        old, hers = old[1:], hers[1:]
    p, system = GAME / "data/ikemen1/bootleg-title.sff", GAME / "data/ikemen1/system.def"
    keep = system.with_name("system.before-estela.def")
    if not keep.exists():
        shutil.copy2(system, keep)
    sheet = {k: v for k, v in ikemen_sff.read(p).items() if k[0] != 100}
    sheet |= {(100, i): ((slide if who == "new" else show.slide)(*s), (0, 0)) for i, (who, s) in enumerate(mixed)}
    import_module("ikemen-build").write_sff(p, sheet)
    show.SLIDES = [s for _, s in mixed]
    s = load(system).replace("\r\n", "\n")
    a, b = s.index("[Begin Action 9100]"), s.index("[TitleBG Slides 9100]")
    layers = show.show()
    s = s[:a] + layers[:layers.index("[TitleBG Slides 9100]")] + s[b:]
    s, n = re.subn(r"(?m)^title\.waittime = \d+", f"title.waittime = {len(mixed) * (show.HOLD + show.FADE + 1)}", s)
    assert n == 1
    save(system, s)
    print(len(mixed), "slides")


WALL, FLOOR = 552, 804  # in the picture at 1600 wide: the top edge of the wall, and where the floor is cut off
CHIMNEYS = [(536, 384), (1123, 354), (1428, 396)]


def sheet_of_paper(size, turn, squeeze):
    """One loose newspaper page, seen turned"""
    w, h = size * 3, size * 4
    im = Image.new("RGBA", (w, h), (226, 218, 196, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((w * .1, h * .06, w * .9, h * .15), fill=(70, 66, 66, 255))
    for c in range(3):
        for r in range(12):
            x = w * (.1 + c * .28)
            d.line((x, h * (.22 + r * .06), x + w * .23, h * (.22 + r * .06)), fill=(128, 122, 116, 255), width=max(1, size // 10))
    d.rectangle((w * .38, h * .22, w * .61, h * .45), fill=(96, 92, 92, 255))
    im = im.resize((max(3, round(w * squeeze)), h), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True)
    dark = Image.eval(im.convert("RGB"), lambda v: round(v * (.55 + .3 * squeeze)))
    return Image.merge("RGBA", (*dark.split(), im.getchannel("A")))


def steam(n, frames):
    """A soft puff that rises, widens and fades; it is added to the picture, so black is nothing"""
    w, h, rng = 150, 260, np.random.default_rng(7)
    a, (yy, xx) = np.zeros((h, w)), np.mgrid[:h, :w]
    for k in range(4):
        t = ((n / frames) + k / 4) % 1
        x, y, r = w / 2 - 20 + 62 * t ** 1.6 + 9 * rng.normal(), h - 14 - t * (h - 90) * (.9 + .1 * rng.random()), 10 + 26 * t
        a += np.sin(np.pi * min(1, t * 1.08 + .04)) ** .8 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r))
    a = a.clip(0, 1) * 52
    return Image.fromarray(np.dstack([a * .8, a * .9, a, np.full((h, w), 255)]).clip(0, 255).astype(np.uint8), "RGBA")


def stage():
    """The newspaper's roof before dawn: the sky side moves slower than the roof, the star flickers, chimneys steam and pages blow past"""
    im = picture("stage")
    im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).crop((0, 0, 1600, FLOOR))
    a = np.array(im).astype(float)
    y = np.arange(FLOOR)[:, None]
    sky = (a[..., 2] > a[..., 0] + 40) & (y < WALL)
    a[sky] *= .72  # so that a petrol-blue dress stands out
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    # the star's own light, for the flicker: its white and red tubes, blurred
    shape = Image.new("L", im.size)
    ImageDraw.Draw(shape).polygon([(814, 98), (864, 236), (1020, 240), (902, 334), (950, 490), (814, 400), (682, 490), (726, 332), (610, 240), (768, 236)], fill=255)
    box = (470, 0, 1160, 620)
    s = np.array(Image.composite(im, Image.new("RGB", im.size), shape).crop(box)).astype(float)
    tube = ((s.max(-1) > 200) | ((s[..., 0] > 170) & (s[..., 2] < 130)))[..., None] * s
    lit = Image.fromarray(tube.clip(0, 255).astype(np.uint8))
    glow = sum(np.array(lit.filter(ImageFilter.GaussianBlur(r))).astype(float) * k for r, k in ((3, .4), (14, .7), (36, .6)))
    glow = np.dstack([glow, np.full(glow.shape[:2], 255)]).clip(0, 255).astype(np.uint8)
    puffs, pages = 16, 10
    pictures = {(0, 0): im.crop((0, 0, 1600, WALL + 2)), (0, 1): im.crop((0, WALL, 1600, FLOOR)), (1, 0): Image.fromarray(glow, "RGBA")}
    pictures |= {(2, i): steam(i, puffs) for i in range(puffs)}
    for g, size in ((3, 9), (4, 15)):
        pictures |= {(g, i): sheet_of_paper(size, 36 * i, .25 + .75 * abs(np.cos(np.pi * i / pages * 2))) for i in range(pages)}
    pictures |= {(9000, 0): im.resize((480, 241), Image.LANCZOS), (9000, 1): im.resize((960, 482), Image.LANCZOS)}
    centred = lambda k, p: (p, (p.width // 2, p.height // 2) if k[0] in (3, 4) else (0, 0))
    import_module("ikemen-build").write_sff(GAME / "stages/estela-roof.sff", {k: centred(k, p.convert("RGBA")) for k, p in pictures.items()})
    top, far = H - FLOOR, .78
    text = load(GAME / "stages/pulp-roof.def").replace("\r\n", "\n")
    text = text[:text.index("[BGdef]")]
    for key, value in {"name": '"The newspaper roof"', "boundhigh": str(top)}.items():
        text, n = re.subn(rf"(?m)^{key} = .*", f"{key} = {value}", text)
        assert n == 1, key
    text += f"[BGdef]\nspr = stages/estela-roof.sff\n\n[BG Sky]\ntype = normal\nspriteno = 0,0\nstart = -800,{top}\ndelta = {far},1\n"
    flicker = [(150, 256), (3, 60), (4, 230), (2, 40), (170, 256), (3, 90), (260, 256), (2, 30), (3, 200), (2, 60), (90, 256)]
    text += "\n[Begin Action 1]\n" + "".join(f"1,0, 0,0, {t}, , AS{v}D256\n" for t, v in flicker)
    text += f"\n[BG Star]\ntype = anim\nactionno = 1\nstart = {box[0] - 800},{top + box[1]}\ndelta = {far},1\n"
    text += "\n[Begin Action 2]\n" + "".join(f"2,{i}, 0,0, 7, , A\n" for i in range(puffs))
    for x, y in CHIMNEYS:
        text += f"\n[BG Steam]\ntype = anim\nactionno = 2\nstart = {x - 800 - 75},{top + y - 250}\ndelta = {far},1\n"
    text += f"\n[BG Roof]\ntype = normal\nspriteno = 0,1\nstart = -800,{top + WALL}\ndelta = 1,1\n"
    for g, ticks in ((3, 7), (4, 5)):
        text += f"\n[Begin Action {g}]\n" + "".join(f"{g},{i}, 0,0, {ticks}\n" for i in range(pages))
    for g, x, y, speed, gap, wave, layer in ((3, -500, 400, 2.3, 1900, 46, 0), (3, 300, 300, 3.1, 2600, 60, 0), (4, -900, 560, 4.6, 5200, 34, 1)):
        text += (f"\n[BG Page]\ntype = anim\nactionno = {g}\nlayerno = {layer}\nstart = {x},{y}\ndelta = 1,1\nvelocity = {speed},0\n"
                 f"tile = 1,0\ntilespacing = {gap},0\nsin.y = {wave},170,0\n")
    save(GAME / "stages/estela-roof.def", text)
    p = GAME / "data/select.def"
    q = load(p).replace("\r\n", "\n")
    q, n = re.subn(r"(?m)^Estela/Estela\.def, stages/[^,\n]*", "Estela/Estela.def, stages/estela-roof.def", q)
    assert n == 1
    if "\nstages/estela-roof.def" not in q:
        q = q.replace("\nstages/bootleg-alley.def", "\nstages/bootleg-alley.def\nstages/estela-roof.def", 1)
    save(p, q)
    for f in (GAME / "data/story").glob("story-*.lua"):  # issue 3 is her fight, on this roof
        f.write_bytes(f.read_bytes().replace(b"stages/pulp-roof.def", b"stages/estela-roof.def"))


def main():
    her = GAME / "chars/Estela"
    story(her / "intro.def", INTRO)
    story(her / "ending.def", ENDING)
    d = load(her / "Estela.def").replace("\r\n", "\n")
    if "[Arcade]" not in d:
        d = d.rstrip() + "\n\n[Arcade]\nintro.storyboard = intro.def\nending.storyboard = ending.def\n"
    save(her / "Estela.def", d)
    stage()
    slideshow()


if __name__ == "__main__":
    main()
