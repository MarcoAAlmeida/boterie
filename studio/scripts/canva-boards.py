"""The boards of the Canva reference library ("Pulp Fight" folder): what is on each page, and the code that draws a page.

Usage: python -X utf8 studio/scripts/canva-boards.py <board> [page number]
Prints, for each page, the code for the Canva MCP's edit-design-v2 (open the board with read-design first, one page per call, page_index = page number).
The page must exist and be empty: 1920 x 1080, background #e6e3de.

How a new picture gets to Canva: create-upload-url, POST the file's bytes to that link (one link per picture, private), then write the
returned mediaId in canva-library.json. A picture sent this way has no name in Canva and can't be filed in a folder, so it goes on a board.
About 50 links in two minutes is the most Canva gave. PowerPoint files are refused.
"""
import json
import sys
from pathlib import Path

from PIL import Image

STUDIO = Path(__file__).resolve().parents[1]
W, H, SIDE, TOP, GAP, CAPTION = 1920, 1080, 80, 170, 32, 44
# board: pages of (title, rows of (picture, caption))
BOARDS = {
    "dalva": ("Dalva", [
        ("Face", [[("dalva-face", "Master"), ("dalva-face-rank", "Age reference, at the cab rank"), ("dalva-face-roadblock", "Age reference, at the roadblock")]]),
        ("Figure and sheet", [[("dalva-full-figure", "Uniform: always trousers, cap on"), ("dalva-sheet", "Views and expressions")]])]),
    "bootleg-dalva": ("Bootleg Dalva", [
        ("Face and portraits", [[("bootleg-face", "Face"), ("bootleg-bust-calm", "Calm"), ("bootleg-bust-guard", "Guard"), ("bootleg-bust-win", "Win")]]),
        ("Figure and supers", [[("bootleg-select-confirm", "Stance"), ("bootleg-versus", "Kick"), ("bootleg-super-cut-in", "Super: energy"), ("bootleg-super-kick", "Super: kick")]]),
        ("The night begins", [[("bootleg-mask", "The mask"), ("bootleg-taxi", "Her cab"), ("bootleg-guard-door", "At the door")], [("bootleg-title", "Title"), ("bootleg-blast-street", "Street"), ("bootleg-windup-docks", "Docks")]]),
        ("Fights and after", [[("bootleg-knee-rooftop", "Rooftops"), ("bootleg-guard-ring", "The ring"), ("bootleg-kick-bar", "The bar"), ("bootleg-spin-stairs", "Back stairs")], [("bootleg-ending-bar", "Without the mask"), ("bootleg-ending-door", "Closing the door"), ("bootleg-continue", "Continue?"), ("bootleg-game-over", "Game over")]])]),
    "estela-vidal": ("Estela Vidal", [
        ("Face and expressions", [[("estela-face-canon", "CANON: compare with this one"), ("estela-face-sympathy", "Sympathy"), ("estela-face-sly", "Sly"), ("estela-face-fury", "Fury"), ("estela-face-shaken", "Shaken")]]),
        ("Portraits", [[("estela-portrait", "Portrait"), ("estela-bust-calm", "Calm"), ("estela-bust-win", "Win, full figure")], [("estela-eyes", "Eyes and earring"), ("estela-title", "Title")]]),
        ("Views (day dress) and early sheet", [[("estela-view-34-left", "Three-quarter"), ("estela-view-profile", "Profile"), ("estela-view-back", "Back"), ("estela-sheet", "Early sheet: hair is off, to be redone")]]),
        ("The newspaper", [[("estela-newsroom", "Newsroom, with Dalva"), ("estela-typewriter", "Typewriter"), ("estela-presses", "Presses")], [("estela-roof-door", "Roof door"), ("estela-roof-star", "Roof, the star"), ("estela-typewriter-smoking", "Writing the column")]]),
        ("Her secret", [[("estela-front-page", "Front page"), ("estela-toast", "Toast with the owner")], [("estela-window", "Window")]])]),
    # "Pulp Fight: the bible", in three parts. Page 1 opens Moods and period: 2 light and colour, 3 the two styles, 4 period.
    # Page 5 opens Places: 6 the city, 7 its landmarks, 8 the bar, 9 to 10 the newspaper, 11 the port warehouse, 12 places to come.
    # Page 13 opens Characters: 14 to 25 Ryo (15 to 17 his backstory, laid out by hand, 2027-01-01), 26 to 29 Estela, 30 to 34 a copy of
    # the "estela-vidal" board above without its early sheet (a TBD box instead), 35 to 38 Dalva, 39 to 43 Bootleg Dalva, 44 to 45 Óscar
    # (placeholders). Laid out by hand in Canva, except 30 to 34 and the Ryo pages below that have rows (rows None = by hand).
    "bible": ("Ryo Nakamura", [
        ("Who he is", None), ("How he looks", None), ("Right and wrong", None),
        ("Portraits", [[("ryo-bust-calm", "Calm"), ("ryo-bust-win", "Win"), ("ryo-fight-portrait", "Fighting")]]),
        ("Suit sheet", [[("ryo-suit-sheet", "Views, expressions, shirtsleeves")]]),
        ("Fighting sheet", [[("ryo-fight-sheet", "Views")], [("ryo-fight-faces", "Effort, shout, pain")]]),
        ("The Interpreter", [[("ryo-title", "Title"), ("ryo-intro-letter", "Letters for newcomers")], [("ryo-intro-list", "The list"), ("ryo-intro-seven", "The seven")]]),
        ("Before and after", [[("ryo-intro-towel", "The towel"), ("ryo-ending-dock", "On the dock")], [("ryo-ending-list", "Handing over the list"), ("ryo-ending-desk", "Back at the desk")]]),
        ("Supers", [[("ryo-super-ball", "Hadouken"), ("ryo-super-fist", "Rising fist")], [("ryo-super-eyes-brown", "Eyes")]])]),
    "city-and-landmarks": ("City and landmarks", [
        ("The newspaper roof", [[("estela-newspaper-roof", "The star: seen from everywhere?")]]),
        ("The port: Ryo's warehouse", [[("ryo-warehouse", "Warehouse, night"), ("ryo-office", "Office, night")], [("warehouse-dawn", "Warehouse, dawn (older line style)")]]),
        ("The club alley", [[("bootleg-club-alley", "Behind the club (Bootleg's style)")]])]),
    "moods-and-key-art": ("Moods and key art", [
        ("Night at the port", [[("opening-1a", "Headlights on wet stone"), ("opening-2a", "Light through the door")], [("opening-4a", "At the threshold"), ("opening-5b-gate", "Warm lamps, face to face")]]),
        ("Key art", [[("key-art-kata", "Dusk: the kata on the pier"), ("key-art-taxi", "Rain: the cab")]])]),
    "period-references": ("Period references", [
        ("Japanese immigration", [[("period-mizuno-family-c1906", "Ryo Mizuno and family, c. 1906"), ("period-tupa-seven-1946", "The seven of Tupã, 1946")], [("period-poster-emigration", "Emigration poster, early 20th c."), ("period-stamp-50-years-japan", "Japan, 1958"), ("period-stamps-1958-brazil-block", "Brazil, 1958")]])]),
}


HAND_LAID = ["ryo-story-she-protects-him", "ryo-story-he-learns-alone", "ryo-story-he-opens-a-book", "ryo-story-he-doesnt-bow", "ryo-story-he-tells-nobody", "ryo-story-an-order-is-read", "ryo-story-he-comes-early", "ryo-story-a-bolt-slides", "ryo-story-they-knock", "ryo-story-he-keeps-swimming", "ryo-story-they-agree-to-forget", "ryo-story-he-doesnt-burn-it", "ryo-story-he-takes-a-name", "ryo-story-he-posts-a-letter",
             "landmark-matarazzo", "landmark-theatro", "landmark-viaduto-b", "oscar-face", "oscar-sheet", "oscar-tbd-arms", "oscar-tbd-hat", "oscar-tbd-stance", "oscar-tbd-kick", "oscar-tbd-taunt", "oscar-tbd-bar", "ryo-face-canon", "ryo-suit", "ryo-fight", "ryo-wrong-too-neat", "ryo-wrong-rags", "ryo-wrong-karate-uniform", "ryo-wrong-calm-release",
             "estela-fighting", "estela-day-no-head", "estela-clothes-skirt", "estela-clothes-evening", "estela-clothes-breeches", "estela-clothes-coat-dress", "estela-wrong-mature", "estela-wrong-cartoon", "estela-wrong-photographic", "estela-wrong-too-young", "dalva-fighting", "dalva-views", "dalva-wrong-too-old", "dalva-wrong-brown-hair", "dalva-wrong-lettering", "bootleg-fighting", "bootleg-wrong-fire", "bootleg-wrong-long-coat", "bootleg-wrong-red-boots", "bootleg-wrong-hat", "bootleg-scene-alley", "bootleg-scene-door"]

CODE = """const ops = []; const P = describe_page()?.page_id; if (!P) return ops;
const T = (text, top, left, width, font_size, font_weight) => ops.push(add_text({ page_id: P, text, top, left, width, font_size, color: "#2b2a28", font_weight }));
T(%s, 60, 80, 1760, 52, "bold");
for (const [id, c, x, y, w, h] of %s) { ops.push(add_image({ page_id: P, media_id: id, top: y, left: x, width: w, height: h, alt_text: c })); T(c, y + h + 8, x, w, 22, "normal"); }
return ops;"""


def layout(rows):
    room = (H - TOP - 40 - GAP * (len(rows) - 1)) / len(rows) - CAPTION
    items, y = [], TOP
    for row in rows:
        shapes = []
        for name, _ in row:
            with Image.open(STUDIO / pictures[name]["source"]) as im:
                shapes.append(im.width / im.height)
        h = min(room, (W - 2 * SIDE - GAP * (len(row) - 1)) / sum(shapes))
        x = SIDE
        for (name, words), shape in zip(row, shapes):
            items.append([pictures[name]["canva"], words, int(x), int(y), int(h * shape), int(h)])
            x += h * shape + GAP
        y += h + CAPTION + GAP
    return items


pictures = {Path(p["name"]).stem: p for p in json.loads((STUDIO / "canva-library.json").read_text("utf-8"))["pictures"]}
used = [n for _, pages in BOARDS.values() for _, rows in pages for row in rows or [] for n, _ in row] + HAND_LAID
assert sorted(used) == sorted(pictures), set(used) ^ set(pictures)  # every picture of the list once
if len(sys.argv) < 2:
    sys.exit("boards: " + ", ".join(BOARDS))
name, pages = BOARDS[sys.argv[1]]
for number, (title, rows) in enumerate(pages, 1):
    if rows is None:
        continue
    if len(sys.argv) < 3 or int(sys.argv[2]) == number:
        print(f"// {name}, page {number}: {title}")
        print(CODE % (json.dumps(f"{name}: {title}", ensure_ascii=False), json.dumps(layout(rows), ensure_ascii=False)))
