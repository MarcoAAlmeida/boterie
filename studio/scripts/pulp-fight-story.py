"""Adds the story issues to a Pulp Fight folder: python -X utf8 pulp-fight-story.py <Pulp-Fight folder>

Safe to run again: everything it adds sits between STORY marks and is replaced.
STORY opens a shelf of covers (shelf.lua); each issue is cover, talk, fight, film if it has one, back page.
Edit the text in ISSUES. Every issue has its own "stage" and "music" (None plays the stage's own song).
Placeholders only: covers are plain text on a flat colour.
"""
import io
import re
import shutil
import struct
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pulp_fight_skin import sff

HERE = Path(__file__).resolve().parent
suits = import_module("ikemen-suits")
GAME = Path(sys.argv[1])
BEGIN, END = "; STORY >>> pulp-fight-story.py", "; <<< STORY"

# "D" is Dalva (player 1), "O" is the opponent (player 2).
ISSUES = [{
    "n": 1, "p1": "Dalva", "p2": "King", "name": "King", "ai": 2, "hadouken": False, "colour": (150, 30, 25),
    "stage": "stages/STREET_BRAWL.def", "music": None, "film": None,
    "pt": {
        "title": "A Lição", "headline": "REPÓRTER DEMITIDA POR MENTIR!",
        "place": "No bar da King, depois de fechar",
        "talk": [
            ("O", "O bar fechou, Dalva. Vai para casa."),
            ("D", "Contei quarenta pessoas saindo daquele porão de navio. Quarenta."),
            ("O", "E o jornal disse que não tinha ninguém."),
            ("D", "Você acredita em mim?"),
            ("O", "Acredito. Mas quem vende gente não briga com palavras. Levanta a guarda."),
        ],
        "win": "Agora volta ao cais. E dessa vez, não vai desarmada.",
        "lose": "De novo. Eles não vão te dar uma segunda chance. Eu vou.",
        "next": "Continua no próximo número", "again": "Mais uma vez",
    },
    "en": {
        "title": "The Lesson", "headline": "REPORTER FIRED FOR LYING!",
        "place": "King's bar, after closing",
        "talk": [
            ("O", "Bar's closed, Dalva. Go home."),
            ("D", "I counted forty people coming out of that ship's hold. Forty."),
            ("O", "And the paper said there was nobody."),
            ("D", "Do you believe me?"),
            ("O", "I do. But men who sell people don't fight with words. Put your guard up."),
        ],
        "win": "Now go back to the docks. And this time, don't go unarmed.",
        "lose": "Again. They won't give you a second chance. I will.",
        "next": "Continued in the next issue", "again": "Once more",
    },
}, {
    "n": 2, "p1": "Dalva", "p2": "ryu/normalryu.def", "name": "Ryu", "ai": 3, "hadouken": False, "colour": (24, 58, 92),
    "stage": "stages/pulp-dawn.def", "music": None, "film": "kata-dawn.webm",
    "pt": {
        "title": "O Marinheiro", "headline": "ESTRANHO NO CAIS!",
        "place": "No armazém do cais, de madrugada",
        "talk": [
            ("D", "Essa luz nas suas mãos. O que é isso?"),
            ("O", "Hadouken."),
            ("D", "Me ensina."),
            ("O", "Não."),
            ("D", "Você veio naquele navio, não veio? No porão, com os outros."),
            ("O", "Quem pergunta demais se machuca. Vai embora."),
            ("D", "Já me mandaram embora uma vez. Levanta a guarda."),
        ],
        "win": "Éramos quarenta naquele porão. Agora você sabe se defender. Escreve o que eu vou te contar.",
        "lose": "Você luta com raiva. Volta quando souber por quê.",
        "next": "Dalva aprendeu o Hadouken! Continua no próximo número", "again": "Mais uma vez",
    },
    "en": {
        "title": "The Sailor", "headline": "STRANGER ON THE DOCKS!",
        "place": "The warehouse on the docks, before dawn",
        "talk": [
            ("D", "That light in your hands. What is it?"),
            ("O", "Hadouken."),
            ("D", "Teach me."),
            ("O", "No."),
            ("D", "You came in on that ship, didn't you? In the hold, with the others."),
            ("O", "People who ask too much get hurt. Go away."),
            ("D", "I've been sent away once already. Put your guard up."),
        ],
        "win": "There were forty of us in that hold. Now you can defend yourself. Write down what I tell you.",
        "lose": "You fight with anger. Come back when you know why.",
        "next": "Dalva learned the Hadouken! Continued in the next issue", "again": "Once more",
    },
}, {
    "n": 3, "p1": "Dalva", "p2": "cvsmature/Estela.def", "name": "Estela", "ai": 3, "hadouken": True, "colour": (52, 34, 84),
    "stage": "stages/pulp-roof.def", "music": None, "film": None,
    "pt": {
        "title": "A Estrela da Tarde", "headline": "QUEM É ESTRELA VÉSPER?",
        "place": "No telhado do jornal, antes do amanhecer",
        "talk": [
            ("D", "Achei uma testemunha, Estela. Eram quarenta pessoas naquele porão. Era tudo verdade."),
            ("O", "Que alívio, querida. Eu sempre acreditei em você."),
            ("D", "Então por que a Estrela Vésper me chamou de mentirosa na coluna dela?"),
            ("O", "Ninguém sabe quem escreve aquilo."),
            ("D", "Ela assina com uma estrela. Igual à dos seus brincos."),
            ("O", "Você é jovem, Dalva. Ainda vai ter outras chances. Eu só tinha essa."),
            ("D", "Vésper é a estrela da tarde. E já está amanhecendo."),
        ],
        "win": "Eu só escrevi, querida. Pergunta quem mandou publicar.",
        "lose": "Vai para casa, querida. Ninguém acredita em você.",
        "next": "Fim do volume 1", "again": "Mais uma vez",
    },
    "en": {
        "title": "The Evening Star", "headline": "WHO IS ESTRELA VÉSPER?",
        "place": "The newspaper's roof, before dawn",
        "talk": [
            ("D", "I found a witness, Estela. There were forty people in that hold. It was all true."),
            ("O", "What a relief, darling. I always believed you."),
            ("D", "Then why did Estrela Vésper call me a liar in her column?"),
            ("O", "Nobody knows who writes that."),
            ("D", "She signs with a star. Just like the ones in your ears."),
            ("O", "You're young, Dalva. You'll have other chances. This was the only one I had."),
            ("D", "Vésper is the evening star. And it's almost morning."),
        ],
        "win": "I only wrote it, darling. Ask who told them to print it.",
        "lose": "Go home, darling. Nobody believes you.",
        "next": "End of volume 1", "again": "Once more",
    },
}]
FILMS = HERE.parent / "outputs/last-fare/kata-film-2/films"  # not in git
FILM_FILES = {"kata-dawn.webm": (FILMS / "c-dawn.mp4", 382)}  # file, length in 1/60 s


def roof():
    """Placeholder: the newspaper's roof before dawn, with the city below and Venus in the sky. Flat shapes only."""
    im = Image.new("RGB", (1600, 864))
    d = ImageDraw.Draw(im)
    for y in range(600):
        k = y / 600
        d.line((0, y, 1600, y), (int(26 + 200 * k ** 2), int(28 + 100 * k ** 2), int(66 + 40 * k)))
    d.ellipse((1096, 176, 1110, 190), (255, 250, 225))
    for n, x in enumerate(range(0, 1600, 80)):  # the city
        d.rectangle((x, 600 - (n * 67) % 190 - 60, x + 74, 640), (34, 28, 50))
    d.rectangle((0, 590, 1600, 640), (70, 58, 66))  # parapet
    d.rectangle((0, 584, 1600, 594), (104, 88, 92))
    d.rectangle((0, 640, 1600, 864), (48, 42, 52))
    font = ImageFont.truetype(str(HERE.parent / "fonts/AlfaSlabOne-Regular.ttf"), 110)
    d.text((800, 330), "O DIÁRIO", (150, 34, 34), font, anchor="mm")
    for x in (560, 1040):
        d.rectangle((x, 390, x + 10, 590), (40, 32, 40))
    return im


PLATES = HERE.parent / "outputs/last-fare/last-fare-kata-4-plates/v2"  # not in git
STAGES = {"pulp-dawn": ("Warehouse at dawn", PLATES / "c-dawn/c-dawn_00004_.png", "sound/Street Fighter 5 - Ryus Theme (SFV OST).mp3"),
          "pulp-roof": ("Newspaper roof", roof, "sound/SFEX Blair Theme.mp3")}
SHELF = {"en": ("STORY", "Left / Right: choose      Enter: open      Esc: back"),
         "pt": ("HISTÓRIA", "Esquerda / Direita: escolher      Enter: abrir      Esc: voltar")}
LANGS = {"en": "English", "pt": "Português"}
NUMBER = {"en": "No.", "pt": "Nº"}


def read(p):
    raw = p.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf;---") or raw.startswith(b"\xef\xbb\xbf\r\n"):
        raw = raw[3:]  # a mark an earlier version of this script added
    for enc in ("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc), enc, "\r\n" if b"\r\n" in raw else "\n"
        except UnicodeDecodeError:
            pass


def write(p, text, enc="utf-8", nl="\n"):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.replace("\r\n", "\n").replace("\n", nl).encode(enc))


def clean(text):
    return re.sub(r"\n?" + re.escape(BEGIN) + ".*?" + re.escape(END) + r"\n?", "\n", text.replace("\r\n", "\n"), flags=re.S)


def block(body):
    return f"\n{BEGIN}\n{body.strip()}\n{END}\n"


def arc(issue, lang):
    return f"issue{issue['n']}{lang}"


def board(name, colour, layers, time):
    """A full-screen page of text."""
    out = ["[Info]", "localcoord = 1280,720", "", "[SceneDef]", "font1 = PulpTitle.def", "font2 = PulpText.def",
           "", "[Scene 0]", "fadein.time = 20", "fadeout.time = 20", f"clearcolor = {colour}", f"end.time = {time}"]
    for i, (font, y, scale, rgb, text) in enumerate(layers):
        out += [f"layer{i}.font = {font},0,0,{rgb}", f"layer{i}.offset = 640,{y}", f"layer{i}.scale = {scale},{scale}",
                f"layer{i}.text = {text}", f"layer{i}.textdelay = 0", f"layer{i}.textwindow = 90,0,1190,720"]
    write(GAME / "data/story" / name, "\n".join(out) + "\n")


# Fonts with Portuguese accents
for name, ttf, size in (("PulpTitle", HERE.parent / "fonts/AlfaSlabOne-Regular.ttf", 64),
                        ("PulpText", GAME / "font/Open_Sans/OpenSans-SemiBold.ttf", 34)):
    (GAME / "font/Pulp").mkdir(exist_ok=True)
    shutil.copyfile(ttf, GAME / "font/Pulp" / ttf.name)
    write(GAME / f"font/{name}.def", f"""[FNT v2]
fntversion = 2,00
name = "{name}"

[Def]
Type = truetype
Size = {size // 2},{size}
Spacing = 1,1
Offset = 0,0
File = Pulp/{ttf.name}
Blend = 1
""")



def to_webm(source, target):
    """The game's player shows H.264 films as a black screen; VP9, like its own logo, works."""
    import av
    with av.open(str(source)) as film, av.open(str(target), "w") as out:
        old = film.streams.video[0]
        new = out.add_stream("libvpx-vp9", rate=old.average_rate)
        new.width, new.height, new.pix_fmt, new.bit_rate = old.width, old.height, "yuv420p", 6_000_000
        new.options = {"deadline": "good", "cpu-used": "4", "row-mt": "1"}
        for n, frame in enumerate(film.decode(old)):
            frame = frame.reformat(format="yuv420p")
            frame.pts, frame.time_base = n, 1 / old.average_rate
            out.mux(new.encode(frame))
        out.mux(new.encode())


def stage(name, title, picture, song):
    """A fight in front of one still picture, a little wider than the screen so the camera can move."""
    im = picture() if callable(picture) else Image.open(picture).convert("RGB")
    im = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS)
    (GAME / f"stages/{name}.sff").write_bytes(sff({(0, 0): im}))
    write(GAME / f"stages/{name}.def", f"""[Info]
name = "{title}"
author = "Marco"

[Camera]
startx = 0
starty = 0
boundleft = -160
boundright = 160
boundhigh = {720 - im.height}
boundlow = 0
tension = 300
verticalfollow = .5
floortension = 200

[PlayerInfo]
p1startx = -280
p1starty = 0
p1facing = 1
p2startx = 280
p2starty = 0
p2facing = -1
leftbound = -4000
rightbound = 4000

[Bound]
screenleft = 60
screenright = 60

[StageInfo]
zoffset = 660
autoturn = 1
resetBG = 0
localcoord = 1280, 720

[Shadow]
color = 0,0,0
yscale = .2

[Music]
bgmusic = {song}

[BGdef]
spr = stages/{name}.sff

[BG picture]
type = normal
spriteno = 0,0
start = {-im.width // 2},{720 - im.height}
delta = 1,1
""")


for name, args in STAGES.items():
    stage(name, *args)

def estela():
    """Mature under Estela's name and face, until Estela has her own drawings. Not in the fighter grid."""
    folder = GAME / "chars/cvsmature"
    data = bytearray((folder / "cvsmature.sff").read_bytes())
    face = Image.open(HERE.parent / "characters/estela/picks-3/typewriter.png").convert("RGB")
    crops = {(9000, 1): (150, 30, 810, 822)}  # 9000,0 (life bar) takes Mature's colours, so it stays hers
    at, came_from, end = struct.unpack_from("<I", data, 24)[0], 24, len(data)
    while 0 < at < end:
        after, _, x, y, g, i = struct.unpack_from("<IIhhHH", data, at)
        if (g, i) in crops:
            left, top, right, bottom = struct.unpack_from("<4H", data, at + 36)
            size = right - left + 1, bottom - top + 1
            f = io.BytesIO()
            face.crop(crops[g, i]).resize(size, Image.LANCZOS).quantize(255).point(lambda v: v + 1).save(f, "PCX")
            pcx = bytearray(f.getvalue())
            pal = pcx[-768:]
            pcx[-768:] = b"\0\0\0" + pal[:765]  # colour 0 is see-through, so the picture starts at 1
            struct.pack_into("<I", data, came_from, len(data))
            new = len(data)
            data += struct.pack("<IIhhHHHB13x", after, len(pcx), x, y, g, i, 0, 0) + pcx
            came_from = new
        else:
            came_from = at
        at = after
    struct.pack_into("<I", data, came_from, 0)  # the last picture pointed at the old end of the file
    (folder / "Estela.sff").write_bytes(data)
    text = (folder / "cvsmature.def").read_bytes()
    text = re.sub(rb'(?m)^displayname = "Mature"', b'displayname = "Estela"', text)
    text = re.sub(rb"(?m)^sprite=cvsmature\.sff", b"sprite=Estela.sff", text)
    assert text.count(b"Estela") == 2
    (folder / "Estela.def").write_bytes(text)


estela()


def wear(path, palettes):
    """Puts the colours 1,1 1,2 ... of a drawings file (SFF v2); the drawings themselves stay as they are."""
    d = path.read_bytes()
    at_pal, count, at_data, size, at_rest, rest = struct.unpack_from("<6I", d, 44)
    table, data = d[at_pal:at_pal + 16 * count], bytearray(d[at_data:at_data + size])
    for i, colours in enumerate(palettes):
        if i < count:
            struct.pack_into("1024s", data, struct.unpack_from("<I", table, 16 * i + 8)[0], colours)
        else:
            table += struct.pack("<4H2I", 1, i + 1, 256, i, len(data), 1024)
            data += colours
    assert at_pal + 16 * count == at_data and at_data + size == at_rest and not rest, f"unexpected layout: {path.name}"
    head = bytearray(d[:at_pal])
    at_data = at_pal + len(table)
    struct.pack_into("<6I", head, 44, at_pal, len(table) // 16, at_data, len(data), at_data + len(data), 0)
    path.write_bytes(bytes(head) + table + bytes(data))


def dalvas():
    """Dalva in yellow, pink, grey or khaki, by the button that picks her; Bootleg Dalva (once Pub Dalva) in oxblood."""
    folder = GAME / "chars/Dalva"
    for old, new in (("PubDalva.def", "BootlegDalva.def"), ("PubSprite.sff", "BootlegSprite.sff")):
        if (folder / old).exists():
            (folder / old).replace(folder / new)
    for name in ("BootlegDalva.def", "Dalva.def", "Command.cmd", "States/System.st", "States/Special.st", "States/Helpers.st"):
        text, enc, nl = read(folder / name)
        text = text.replace("\r\n", "\n").replace("Pub Dalva", "Bootleg Dalva").replace("PubSprite.sff", "BootlegSprite.sff")
        text = text.replace("[State 5900, Bootleg Dalva's Suit]\ntype = RemapPal\ntrigger1 = Name = \"Bootleg Dalva\"",
                            "[State 5900, Her Suit]\ntype = RemapPal\ntrigger1 = 1")
        if name.endswith(".def"):
            keys = "".join(f"{b}{n} = {i + 1 + (6 if n else 0)}\n" for n in ("", 2) for i, b in enumerate("xyzabc"))
            text = re.sub(r"(?m)^\[Palette Keymap\]\n(?:\w+ = \d+\n)+", "[Palette Keymap]\n" + keys, text)
        write(folder / name, text, enc, nl)
    assert "[State 5900, Her Suit]" in read(folder / "States/System.st")[0], "Dalva's suit rule not found"
    d = (folder / "Sprite.sff").read_bytes()
    at_pal, _, at_data = struct.unpack_from("<3I", d, 44)
    first = at_data + struct.unpack_from("<I", d, at_pal + 8)[0]
    yellow = [tuple(d[first + i:first + i + 4]) for i in range(0, 1024, 4)]

    def dyed(suit):
        new = suits.swap(suit)
        return b"".join(bytes((*new.get(c[:3], c[:3]), c[3])) for c in yellow)

    assert set(suits.JACKET + suits.TROUSERS) <= {c[:3] for c in yellow}, "Dalva's own colours not found"
    wear(folder / "Sprite.sff", [dyed(s) for s in ("now", "H", "A", "G", "now", "H") * 2])  # x y z a b c
    wear(folder / "BootlegSprite.sff", [dyed("B")] * 12)


dalvas()

talks = []
for issue in ISSUES:
    n = issue["n"]
    for lang in LANGS:
        t, name = issue[lang], arc(issue, lang)
        board(f"{name}-cover.def", "%d,%d,%d" % issue["colour"], [
            (1, 130, 1.6, "250,210,60", "PULP FIGHT"),
            (2, 190, 1, "255,240,215", f"{NUMBER[lang]} {n}: {t['title']}"),
            (1, 390, 0.8, "255,255,255", t["headline"]),
            (2, 480, 1, "255,240,215", t["place"]),
            (2, 690, 0.6, "255,240,215", f"[ST{n}-A: cover]")], 420)
        for end, foot in (("win", "next"), ("lose", "again")):
            board(f"{name}-{end}.def", "235,222,190", [
                (1, 170, 0.9, "150,30,25", issue["name"]),
                (2, 330, 1.1, "35,28,24", t[end]),
                (2, 560, 0.8, "150,30,25", t[foot]),
                (2, 690, 0.6, "120,100,80", f"[ST{n}-{'B' if end == 'win' else 'C'}: back page, {end}]")], 420)
        who = {"D": 1, "O": 2}
        lines = "\n".join(f'text{i} = "<p{who[w]}>{s}"' for i, (w, s) in enumerate(t["talk"], 1))
        talks.append(f"[State -2, Story {name}]\ntype = Dialogue\ntriggerAll = GameMode = \"{name}\"\n"
                     f"triggerAll = RoundNo = 1 && MatchNo = 1 && !IsHelper\ntrigger1 = RoundState = 0\nhidebars = 1\n{lines}\n")

for film in {i["film"] for i in ISSUES if i["film"]}:
    source, length = FILM_FILES[film]
    if not (GAME / "video" / film).exists():
        to_webm(source, GAME / "video" / film)
    write(GAME / "data/story" / f"{Path(film).stem}.def", f"""[Info]
localcoord = 1280,720

[Scene 0]
bg.name = BG0
fadein.time = 20
fadeout.time = 20
end.time = {length}

[BG0 Film]
type = video
path = {film}
scalemode = fit
""")


def lua(v):
    if v is None:
        return "nil"
    if isinstance(v, (tuple, list)):
        return "{" + ", ".join(map(lua, v)) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k} = {lua(x)}" for k, x in v.items() if x is not None) + "}"
    return str(v) if isinstance(v, int) else '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


shutil.copyfile(HERE / "pulp-fight-shelf.lua", GAME / "data/story/shelf.lua")
for lang in LANGS:
    rows = [{"mode": arc(i, lang), "number": f"{NUMBER[lang]} {i['n']}", "title": i[lang]["title"],
             "headline": i[lang]["headline"], "colour": i["colour"], "p1": i["p1"], "p2": i["p2"], "stage": i["stage"],
             "music": i["music"], "ai": i["ai"], "film": i["film"] and f"data/story/{Path(i['film']).stem}.def"}
            for i in ISSUES]
    write(GAME / "data/story" / f"story-{lang}.lua",
          f"-- written by pulp-fight-story.py\nlocal issues = {{\n" + "".join(f"\t{lua(r)},\n" for r in rows)
          + f"}}\nassert(loadFile('data/story/shelf.lua'))()(issues, {lua(SHELF[lang][0])}, {lua(SHELF[lang][1])})\n")

# The story menu, one list per language
p = GAME / "data/select.def"
text, enc, nl = read(p)
body = []
for lang in LANGS:
    body += [f"[skip{lang}]", f"[{lang}.StoryMode]"]
    body += [f"name = story{lang}", f"displayname = {SHELF[lang][0]}", f"path = data/story/story-{lang}.lua"]
write(p, clean(text).rstrip() + "\n" + block("\n".join(body)), "utf-8", nl)

# Menu word, languages, and the face and font used in the talk
p = GAME / "data/ikemen1/system.def"
text, enc, nl = read(p)
text = clean(text)
text = re.sub(r"(?m)^menu\.itemname\.storymode = .*$", "menu.itemname.storymode = STORY", text)
text = re.sub(r"(?m)^(p[12]\.face\.spr) = 9000,3$", r"\1 = 9000,1", text)
if "font10 =" not in text:
    text = text.replace("font9 = ikemen1/fonts/PixelFlat.def", "font9 = ikemen1/fonts/PixelFlat.def\nfont10 = PulpText.def")
text = re.sub(r"(?m)^(p[12]\.text\.font) = 7,0,1$", r"\1 = 10,0,1", text)
text = text.rstrip() + "\n" + block("[Languages]\n" + "\n".join(f"{k} = {v}" for k, v in LANGS.items()))
write(p, text, "utf-8", nl)

# Dalva: the talk, and no Hadouken before she learns it
p = GAME / "chars/Dalva/States/System.st"
text, enc, nl = read(p)
text = re.sub(r"(?mi)^\[StateDef -2\]\n", lambda m: m[0] + block("\n".join(talks)), clean(text), count=1)
# Her drawings are 3.7 times King's size and her own animations shrink them. A fighter who throws her
# uses his animations, so shrink her there too. State +1 runs last, also while she is being thrown.
text = text.rstrip() + "\n" + block("""[StateDef +1]

[State +1, Her size in a throw]
type = AngleDraw
trigger1 = AnimPlayerNo != PlayerNo
scale = 0.27027, 0.27027
ignoreHitPause = 1""")
write(p, text, "utf-8", nl)

p = GAME / "chars/Dalva/Command.cmd"
text, enc, nl = read(p)
lock = "".join(f'triggerAll = GameMode != "{arc(i, l)}"\n' for i in ISSUES if not i["hadouken"] for l in LANGS)
text, count = re.subn(r"(?m)^(\[State -1, (?:Hadouken|(?:Ryukoku|Shinku) Hadoken(?: \(easy\))?)\]\ntype = ChangeState\nvalue = \d+\n)",
                      lambda m: m[1] + block(lock), clean(text))
assert count == 5, "Dalva's five Hadouken commands not found"

# Bootleg Dalva also throws her Hadouken in the air
a = text.index("[State -1, Hadouken]")
b = text.index("[State -1,", a + 5)
rule = text[a:b].replace(BEGIN + "\n", "").replace(END + "\n", "")
for old, new in (("[State -1, Hadouken]", "[State -1, Hadouken in the air]"), ("value = 1600\n", "value = 1630\n"),
                 ("StateType != A", "StateType = A"), ('triggerAll = !var(39) || Name = "Bootleg Dalva"', 'triggerAll = Name = "Bootleg Dalva"')):
    assert rule.count(old) == 1, old
    rule = rule.replace(old, new)
rule, count = re.subn(r"(?m)^trigger1 = .*\n(?:trigger2 = .*\n?)?", "trigger1 = ctrl\n", rule)
assert count == 1, "when she may throw not found"
text = text[:a] + block(rule) + text[a:]

# Supers for beginners, with about half a second for each step:
# Down, Down + low punch = Shinku Hadoken; Down, Down + low kick = Ryukoku Hadoken
def buttons(rule, one, two):
    rule, count = re.subn(r"(?m)^triggerAll = NumExplod\(90000[^\n]*$", f"triggerAll = NumExplod({one}) || NumExplod({two})", rule)
    assert count == 1, "the super's buttons not found"
    return rule


a = text.index("[State -1, Ryukoku Hadoken (easy)]")
b = text.index("[State -1, Shinku Hadoken (easy)]", a)
c = text.index("[State -1, Ryukoku Hadoken]", b)
beam, ball = text[a:b], text[b:c]
ball, count = re.subn(r"(?m)^triggerAll = \(ifElse\(P2dist x < 0[^\n]*$",
                      "triggerAll = !NumExplod(90010006) && !NumExplod(90010104)\ntriggerAll = NumExplod(90012602)", ball)
assert count == 1, "Shinku Hadoken's motion not found"
ball = ball.replace("(easy)", "(down, down)").replace(BEGIN + "\n", "").replace(END + "\n", "")
text = text[:a] + buttons(beam, 90000230, 90000235) + block(buttons(ball, 90000200, 90000205)) + text[b:]
for step in ("2nd Down", "1st Down", "Neutral"):
    a = text.index(f"[State -1, D, D: {step}]")
    b = text.index("[State", a + 1)
    text = text[:a] + re.sub(r"(?mi)^((?:remove|pauseMove|superMove)Time) = .*$", r"\1 = 32", text[a:b]) + text[b:]
write(p, text, enc, nl)

# Bootleg Dalva has her own square, beside Dalva's; the full 4 x 4 grid gets a fifth row
p = GAME / "data/select.def"
text, enc, nl = read(p)
text = re.sub(r"(?m)^slot = \{\s*\n\s*(Dalva, [^\n]*?), previous=d, next=w\s*\n\s*(Dalva/(?:Pub|Bootleg)Dalva\.def, [^\n]*?), previous=d, next=w(, order=0)\s*\n\}",
              r"\1\n\2\3", text.replace("\r\n", "\n"))
text = text.replace("Dalva/PubDalva.def", "Dalva/BootlegDalva.def")
assert re.search(r"(?m)^Dalva/BootlegDalva\.def, .*order=0$", text), "Bootleg Dalva's square not found"
write(p, text, enc, nl)
p = GAME / "data/ikemen1/system.def"
text, enc, nl = read(p)
text, count = re.subn(r"(?ms)(^\[Select Info\].*?^rows = )\d+", r"\g<1>5", text.replace("\r\n", "\n"), count=1)
assert count == 1, "the character grid not found"
write(p, text, enc, nl)

# Bootleg Dalva's own Hadouken: the ball takes 50% longer to cross the screen, and the throw takes half the time
BOOTLEG_SLOWER, BOOTLEG_THROW, BOOTLEG_AIR, BOOTLEG_FALL = 1.5, 1620, 1630, 5
p = GAME / "chars/Dalva/Anim.air"
text, enc, nl = read(p)
text = clean(text)
throw = re.search(r"(?ms)^\[Begin Action 1600\]\n.*?(?=^\[Begin Action|\Z)", text)[0].rstrip()
at = [0, 0]  # rounding the running total keeps the whole throw at exactly half


def quick(m):
    at[0] += int(m[2])
    new = max(1, (at[0] + 1) // 2 - at[1])
    at[1] += new
    return m[1] + str(new)


fast = re.sub(r"(?m)^(\d+,\d+,-?\d+,-?\d+,)(\d+)", quick, throw).replace("Action 1600]", f"Action {BOOTLEG_THROW}]")
assert f"Action {BOOTLEG_THROW}]" not in text and at[0] == 45
write(p, text.rstrip() + "\n" + block(fast), enc, nl)

p = GAME / "chars/Dalva/States/Special.st"
text, enc, nl = read(p)
text, count = re.subn(r"(?ms)^\[StateDef 1600\]\n.*?\n(?=\n)", lambda m: m[0] + block(f"""[State 1600, Bootleg Dalva throws faster]
type = ChangeAnim
trigger1 = !Time && Name = "Bootleg Dalva"
value = {BOOTLEG_THROW}"""), clean(text))
assert count == 1, "Hadouken's throw not found"
# ... and in the air: the same throw while the jump goes on, then she falls and can throw again
throw = re.search(r"(?ms)^\[StateDef 1600\]\n.*?(?=^\[StateDef|^;=====)", clean(text))[0].rstrip()
air = throw.replace("1600]", f"{BOOTLEG_AIR}]").replace("[State 1600,", f"[State {BOOTLEG_AIR},")
for old, new in (("type = S\n", "type = A\n"), ("anim = 1600\n", f"anim = {BOOTLEG_THROW}\n"), ("velSet = 0,0\n", "")):
    assert air.count(old) == 1, old
    air = air.replace(old, new)
air, count = re.subn(r"(?ms)^\[State \d+, ChangeState\]\n.*", "", air)
assert count == 1, "the end of Hadouken's throw not found"
text = text.rstrip() + "\n" + block(air.rstrip() + f"""

[State {BOOTLEG_AIR}, Gravity]
type = Gravity
trigger1 = 1

[State {BOOTLEG_AIR}, Landing]
type = ChangeState
trigger1 = Vel Y > 0 && Pos Y > -Vel Y
value = 52

[State {BOOTLEG_AIR}, Back to the jump]
type = ChangeAnim
trigger1 = !AnimTime
value = 41
elem = BOOTLEG_FALL

[State {BOOTLEG_AIR}, Can act again]
type = ChangeState
trigger1 = Anim = 41
value = 51
ctrl = 1""".replace("BOOTLEG_FALL", str(BOOTLEG_FALL)))
write(p, text, enc, nl)

p = GAME / "chars/Dalva/States/Helpers.st"
text, enc, nl = read(p)
text, count = re.subn(r"(?ms)^\[State (1605|1615), VelSet\]\n.*?\n(?=\n)", lambda m: m[0] + block(f"""[State {m[1]}, Bootleg Dalva's balls are slower]
type = VelSet
trigger1 = Root, Name = "Bootleg Dalva"
x = Vel X / {BOOTLEG_SLOWER}"""), clean(text))
assert count == 2, "Hadouken's ball not found"
write(p, text, enc, nl)

p = GAME / "chars/Dalva/DalvaMovelist.dat"
text, enc, nl = read(p)
text = re.sub(r"(?m)^(Ryukoku Hadoken\t).*$", r"\1_D_D^A", text.replace("\r\n", "\n"))
write(p, re.sub(r"(?m)^(Shinku Hadoken[^\t\n]*\t).*$", r"\1_D_D^X", text), enc, nl)
print("issues:", ", ".join(arc(i, l) for i in ISSUES for l in LANGS))
