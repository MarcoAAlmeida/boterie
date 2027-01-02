"""Cuts Óscar's pages into single drawings, with the cutter of Ryo's (ryo-all-cut.py), and plays a move of them beside King's. Runs locally, no GPU.
Usage: python -X utf8 studio/scripts/oscar-play.py <batch folder in outputs/pulp-fight> <set> <move of King> [webp to write too]
Writes <batch>/cut/<set>/<try>/<sprite>.png (transparent) and <batch>/swap/<set>-plays/1.mp4: King, then every try, with the game's timing at half speed."""
import json, os, re, sys
from importlib import import_module
from pathlib import Path
import av, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
cutter, guides = import_module("ryo-all-cut"), import_module("oscar-guide"); ROOT = cutter.ROOT; PF = ROOT / "studio/outputs/pulp-fight"; BG = guides.BG
def main():
    batch, name, move = sys.argv[1], sys.argv[2], int(sys.argv[3]); o = json.loads((guides.OUT / "layout.json").read_text("utf-8"))[name] | {"guide": str(guides.OUT / f"{name}.png")}
    keys = [tuple(c["sprite"]) for c in o["cells"]]; number = {k: i for i, k in enumerate(keys)}; files = sorted((PF / batch / f"swap/{name}").glob("[0-9]*.png")); cut = PF / batch / "cut" / name; axis = {}
    for f in files:
        t = int(f.stem); rgba = cut / str(t); rgba.mkdir(parents=True, exist_ok=True); os.environ["STUDIO_RGBA"] = str(rgba)
        _, _, joined, fits, fr = cutter.sheet((name, o, f, t, number, cut / "grey")); axis = {number[tuple(v["sprite"])]: v["axis"] for v in fr.values()}
        for k in keys: next(rgba.glob(f"*_{k[0]}-{k[1]}_{t}.png")).replace(rgba / f"{k[0]}-{k[1]}.png")
        print("try", t, "joined", joined, "fit", {f"{x[1][0]}-{x[1][1]}": x[0] for x in fits}, "most moved", max(max(abs(x[2]), abs(x[3])) for x in fits), "px")
    air = (guides.KING / "Anim.air").read_text("latin1"); body = re.search(rf"(?mis)^\[Begin Action {move}\](.*?)(?=^\[Begin Action|\Z)", air)[1]
    seq = [((int(a), int(b)), int(x), int(y), int(n)) for a, b, x, y, n in re.findall(r"(?m)^\s*(\d+)\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(\d+)", body)]
    rest = [((0, 0), 0, 0, 14)]; seq = rest + seq + rest; king = ikemen_sff.read(guides.KING / "Sprite.sff", {k for k, *_ in seq}); S = o["scale"]; w, h, ax, ground = 150 * S, 125 * S, 45 * S, 118 * S
    font = ImageFont.truetype("arialbd.ttf", 30); film = []
    for k, x, y, n in seq:
        pic = Image.new("RGB", (w * (1 + len(files)), h), BG); d = ImageDraw.Draw(pic)
        for i in range(1 + len(files)):
            if i == 0: im, (px, py) = king[k]; im = im.convert("RGBA").resize((im.width * S, im.height * S), Image.Resampling.NEAREST); px, py = px * S, py * S
            else: im = Image.open(cut / files[i - 1].stem / f"{k[0]}-{k[1]}.png"); px, py = axis[number[k]]
            layer = Image.new("RGBA", (w, h)); layer.paste(im, (round(ax + x * S - px), round(ground + y * S - py))); pic.paste(layer, (i * w, 0), layer)
            d.text((i * w + 20, 14), "King" if i == 0 else f"Try {files[i - 1].stem}", font=font, fill=(40, 40, 40))
        film.append((pic.resize((pic.width * 3 // 4 // 2 * 2, pic.height * 3 // 4 // 2 * 2), Image.Resampling.LANCZOS), n))
    to = PF / batch / f"swap/{name}-plays/1.mp4"; to.parent.mkdir(parents=True, exist_ok=True)
    with av.open(str(to), "w") as c:
        v = c.add_stream("libx264", rate=30); v.width, v.height = film[0][0].size; v.pix_fmt = "yuv420p"; v.options = {"crf": "17"}
        for _ in range(3):
            for pic, n in film:
                for _ in range(n): c.mux(v.encode(av.VideoFrame.from_image(pic)))
        c.mux(v.encode())
    made.note(to, parts=files, meta={"What": f"King's move {move} and every try of Óscar's, with the game's timing at half speed"}); print(to.name, film[0][0].size, sum(n for _, n in film), "ticks")
    sheet = Image.new("RGB", (1900, 470 * ((len(film) + 1) // 2)), BG)
    for i, (pic, _) in enumerate(film): p = pic.copy(); p.thumbnail((940, 460)); sheet.paste(p, (i % 2 * 950, i // 2 * (p.height + 6)))
    sheet.crop((0, 0, 1900, (p.height + 6) * ((len(film) + 1) // 2))).save(cut / "look.png")
    if len(sys.argv) > 4:
        small = [(p.crop((0, 0, p.width, p.height)).resize((p.width * 7 // 10, p.height * 7 // 10), Image.Resampling.LANCZOS), n * 1000 // 30) for p, n in film]
        small[0][0].save(sys.argv[4], save_all=True, append_images=[p for p, _ in small[1:]], duration=[n for _, n in small], loop=0, quality=82)
if __name__ == "__main__": main()
