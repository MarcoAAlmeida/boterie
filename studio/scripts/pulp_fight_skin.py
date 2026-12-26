"""Pulp Fight's own look for the browser version: the pulp magazine screens, the short menu and the music.

Used by pulp-fight-web.py. dress(system.def text) returns the new text and the files to add to the pack.
Every screen carries a tag, S1 to S10, so we can talk about it; set TAGS to False to remove them.
"""
import io
import re
import struct
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/last-fare"
FONT = ROOT / "fonts/AlfaSlabOne-Regular.ttf"
TAGS = True
W, H = 1280, 720
RED, YELLOW, CREAM, INK = (178, 24, 28), (250, 204, 40), (246, 232, 200), (18, 14, 20)

ART = {"kata": OUT / "last-fare-ikemen-art-2/v2/b-sifu/b-sifu_00008_.png", "taxi": OUT / "last-fare-ikemen-art-1/v2/a-last-fare/a-last-fare_00003_.png"}
SCREENS = {  # number: (name, [BGdef section], picture behind)
    2: ("TITLE", "TitleBGdef", None), 3: ("SELECT", "SelectBGdef", "taxi"), 4: ("VERSUS", "VersusBGdef", "kata"),
    6: ("VICTORY", "VictoryBGdef", "taxi"), 7: ("OPTIONS", "OptionBGdef", "taxi"), 8: ("CONTINUE", "Continuebgdef", "taxi"),
    9: ("CONGRATULATIONS", "WinBGdef", "kata")}
SONGS = ROOT / "outputs"
SONG = OUT / "last-fare-credits-jazz-1/nolora/shuffle_11.mp3"  # Marco: the cheeky shuffle everywhere
MUSIC = {k: SONG for k in ("title.bgm", "select.bgm", "vs.bgm", "victory.bgm", "continue.bgm")}
FIGHT_MUSIC = [SONG]  # by stage, in turn
# IKEMEN's own menu pictures that our screens replace: the skies, logos, the "continue" smoke, the challenger banner
UNUSED = {0, 98, 100, 101, 102, 200, 203, 204, 500, 921, 923}
ENGINE_MENU = "versus teamarcade teamversus teamcoop survival survivalcoop training exit".split()  # an empty name removes them
MENU = [("arcade", "FIGHT"), ("watch", "WATCH"), ("options", "OPTIONS")]


def font(size):
    return ImageFont.truetype(str(FONT), size)


def text(im, xy, s, size, fill, edge=INK, stroke=0, drop=0, anchor="la"):
    d = ImageDraw.Draw(im)
    if drop:
        d.text((xy[0] + drop, xy[1] + drop), s, font=font(size), fill=edge, stroke_width=stroke, stroke_fill=edge, anchor=anchor)
    d.text(xy, s, font=font(size), fill=fill, stroke_width=stroke, stroke_fill=edge, anchor=anchor)


def worn(im, amount=26):
    """old print: a little grain, and edges rubbed darker"""
    grain = Image.effect_noise((im.width // 2, im.height // 2), amount).resize(im.size).convert("L")
    out = ImageChops.multiply(im, Image.merge("RGB", [grain.point(lambda v: min(255, 150 + v * 105 // 128))] * 3))
    edge = Image.new("L", im.size, 0)
    ImageDraw.Draw(edge).rectangle((26, 26, im.width - 26, im.height - 26), fill=255)
    edge = edge.filter(ImageFilter.GaussianBlur(24)).point(lambda v: 120 + v * 135 // 255)
    return ImageChops.multiply(out, Image.merge("RGB", [edge] * 3))


def tag(im, n, name):
    if TAGS:
        d, s = ImageDraw.Draw(im), f"S{n} {name}"
        w = d.textlength(s, font=font(15))
        d.rectangle((8, 8, 24 + w, 34), fill=INK)
        d.text((16, 11), s, font=font(15), fill=YELLOW)
    return im


def cover():
    im = Image.new("RGB", (W, H), RED)
    art = Image.open(ART["kata"]).convert("RGB").resize((1055, 570), Image.LANCZOS)
    im.paste(art, (225, 150))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 150, 318, H), fill=INK)
    d.rectangle((318, 150, 324, H), fill=YELLOW)
    d.rectangle((0, 144, W, 150), fill=INK)
    text(im, (W // 2 + 20, 74), "PULP FIGHT", 138, YELLOW, stroke=6, drop=6, anchor="mm")
    text(im, (1262, 14), "25¢", 30, CREAM, stroke=2, anchor="ra")
    text(im, (1262, 112), "No. 1", 22, CREAM, stroke=2, anchor="ra")
    text(im, (24, 176), "IN THIS ISSUE", 24, YELLOW)
    d.line((24, 214, 294, 214), fill=CREAM, width=2)
    d.line((24, 560, 294, 560), fill=CREAM, width=2)
    text(im, (24, 576), "SHE DRIVES.", 26, CREAM)
    text(im, (24, 610), "SHE KICKS.", 26, CREAM)
    text(im, (24, 660), "WORKING TITLE", 18, (150, 140, 120))
    d.rectangle((1080, 660, 1262, 706), fill=RED, outline=INK, width=3)
    text(im, (1171, 683), "DALVA vs KING", 20, CREAM, anchor="mm")
    return worn(im)


def backdrop(name, dark=.42):
    art = Image.open(ART[name]).convert("RGB")
    art = art.resize((W, round(art.height * W / art.width)), Image.LANCZOS)
    art = art.resize((round(art.width * H / art.height), H), Image.LANCZOS)
    x = (art.width - W) // 2
    im = ImageEnhance.Brightness(art.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(5))).enhance(dark)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 82), fill=RED)
    d.rectangle((0, 82, W, 87), fill=YELLOW)
    return im


def pictures():
    out = {}
    im = Image.new("RGB", (W, H), INK)
    text(im, (W // 2, 300), "PULP FIGHT", 120, YELLOW, edge=RED, stroke=4, drop=6, anchor="mm")
    text(im, (W // 2, 420), "a jaime.stream production", 30, CREAM, anchor="mm")
    out[1] = tag(worn(im), 1, "OPENING")
    for n, (name, _, behind) in SCREENS.items():
        im = backdrop(behind) if behind else cover()
        if n == 4:
            text(im, (W // 2, 330), "VS", 190, YELLOW, edge=RED, stroke=6, drop=8, anchor="mm")
        elif n in (6, 8):
            text(im, (W // 2, 42), {6: "VICTORY", 8: "CONTINUE?"}[n], 56, YELLOW, stroke=3, drop=4, anchor="mm")
        out[n] = tag(worn(im) if behind else im, n, name)
    im = Image.new("RGB", (W, H), INK)
    text(im, (W // 2, 300), "THE END", 130, YELLOW, edge=RED, stroke=4, drop=6, anchor="mm")
    text(im, (W // 2, 430), "of the line", 36, CREAM, anchor="mm")
    out[10] = tag(worn(im), 10, "GAME OVER")
    return out


def sff(sprites):
    data, nodes = b"", b""
    for (g, i), im in sprites.items():
        f = io.BytesIO()
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(f, "PNG", optimize=True)
        d = struct.pack("<I", im.width * im.height * 4) + f.getvalue()
        nodes += struct.pack("<4H2hH2B2I2H", g, i, im.width, im.height, 0, 0, 0, 12, 32, len(data), len(d), 0, 0)
        data += d
    at_pal = 512 + len(nodes)
    at = at_pal + 16
    data += b"\0" * 1024
    head = b"ElecbyteSpr\0" + bytes([0, 1, 0, 2]) + b"\0" * 20
    head += struct.pack("<8I", 512, len(sprites), at_pal, 1, at, len(data), at + len(data), 0)
    return head.ljust(512, b"\0") + nodes + struct.pack("<4H2I", 1, 1, 256, 0, len(data) - 1024, 1024) + data


def slim(data):
    """system.sff with the UNUSED groups as one clear pixel each: the engine unpacks every picture at the start"""
    f = io.BytesIO()
    Image.new("RGBA", (1, 1)).save(f, "PNG")
    dot = struct.pack("<I", 4) + f.getvalue()
    at, count, pal_at, pals, first, _, second = struct.unpack_from("<7I", data, 36)
    body, pal_nodes, nodes = b"", b"", b""
    for i in range(pals):
        g, n, cols, link, off, size = struct.unpack_from("<4H2I", data, pal_at + 16 * i)
        pal_nodes += struct.pack("<4H2I", g, n, cols, link, len(body), size)
        body += data[first + off:first + off + size]
    for i in range(count):
        g, n, w, h, x, y, link, fmt, depth, off, size, pal, flags = struct.unpack_from("<4H2hH2B2I2H", data, at + 28 * i)
        start = (second if flags & 1 else first) + off
        d = data[start:start + size]
        if g in UNUSED:
            w, h, x, y, link, fmt, depth, d, pal = 1, 1, 0, 0, 0, 12, 32, dot, 0
        nodes += struct.pack("<4H2hH2B2I2H", g, n, w, h, x, y, link, fmt, depth, len(body) if d else 0, len(d), pal, 0)
        body += d
    top = 512 + len(nodes) + len(pal_nodes)
    head = data[:36] + struct.pack("<8I", 512, count, 512 + len(nodes), pals, top, len(body), top + len(body), 0)
    return head.ljust(512, b"\0") + nodes + pal_nodes + body


def storyboard(n, seconds):
    return (f"[SceneDef]\nspr = pulp.sff\nstartscene = 0\n\n[Info]\nlocalcoord = 1280,720\n\n[Scene 0]\nfadein.time = 20\nfadeout.time = 20\n"
            f"end.time = {seconds * 60}\nclearcolor = 0,0,0\nbg.name = BG{n}\n\n"
            f"[BG{n} Pulp]\ntype = normal\nspriteno = {n},0\nlayerno = 0\nstart = -640,0\n").encode()


def dress(s, put, site=False):
    """s: fiiight's system.def; put(text, key, value) changes one setting"""
    s = s.replace("\r\n", "\n")
    files = {"data/ikemen1/pulp.sff": sff({(n, 0): im for n, im in pictures().items()}),
             "data/ikemen1/logo.def": storyboard(1, 3), "data/ikemen1/gameover.def": storyboard(10, 5),
             "font/AlfaSlab/AlfaSlabOne-Regular.ttf": FONT, "font/AlfaSlab/OFL.txt": FONT.with_name("AlfaSlabOne-OFL.txt")}
    for name, size in (("Pulp", 38), ("PulpSmall", 24)):
        files[f"font/{name}.def"] = (f'[FNT v2]\nfntversion = 2,00\nname = "{name}"\n\n[Def]\nType = truetype\nSize = {size // 2},{size}\nSpacing = 1,1\n'
                                     "Offset = 0,0\nFile = AlfaSlab/AlfaSlabOne-Regular.ttf\nBlend = 1\n").encode()
    for n, (name, bg, _) in SCREENS.items():
        a = s.lower().index(f"\n[{bg.lower()}]") + 1
        b = re.compile(r"\n;-{40,}").search(s, a)
        s = s[:a] + (f"[{bg}]\nspr = pulp.sff\nbgclearcolor = 0,0,0\n\n[{bg[:-3]} Pulp]\ntype = normal\nspriteno = {n},0\nlayerno = 0\n"
                     "start = -640,0\n") + s[b.start():]

    if site:  # the page's own cover is the opening
        s = put(s, "logo.storyboard", "")
    # the menu, as the cover's list of stories
    a = s.index("[Title Info]")
    b = s.index("[TitleBGdef]")
    t = re.sub(r"(?m)^;?[ \t]*menu\.itemname\.[^\n]*\n", "", s[a:b])
    t = t.rstrip() + "\n" + "".join(f"menu.itemname.{k} = {v}\n" for k, v in MENU)
    t += "".join(f"menu.itemname.{k} =\n" for k in ENGINE_MENU) + "footer.title.text =\nfooter.info.text =\nfooter.version.text =\n\n"
    for k, v in (("menu.pos", "28,290"), ("menu.item.spacing", "0,82"), ("menu.item.font", "Pulp.def,0,1, 246,232,200"),
                 ("menu.item.active.font", "Pulp.def,0,1, 250,204,40")):
        t = put(t, k, v)
    s = s[:a] + re.sub(r"(?m)^footer\.overlay\.[^\n]*\n", "", t).replace("menu.itemname.versus =", "footer.overlay.alpha = 0,256\nmenu.itemname.versus =") + s[b:]
    s = re.sub(r"(?m)^(title\.font[ \t]*=)[ \t]*4,0,0", r"\1 Pulp.def,0,0, 250,204,40 ", s)
    s = re.sub(r"(?m)^(p[12]\.name\.font[ \t]*=)[ \t]*3,\d,(-?1)[^;\n]*", r"\1 Pulp.def,0,\2, 246,232,200 ", s)
    for k, f in MUSIC.items():
        s = put(s, k, f"sound/pulp-{f.name}")
        files[f"sound/pulp-{f.name}"] = f
    return s, files
