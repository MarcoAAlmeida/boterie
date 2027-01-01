"""Mock-up: Óscar from the accepted row of his sheet, at fighting size on the alley stage, opposite Ryo's real sprite. Runs locally; not a picture from the game.
Writes studio/outputs/pulp-fight/oscar-sheet-1/home1/game/<n>.png. Scale: a 320x240 fighter is shown 4 times as large on the 1280x720 screen."""
import io
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
ROOT = Path(__file__).resolve().parents[2]; GAME = ROOT.parent / "pulp-fight/game"
SHEET = ROOT / "studio/characters/oscar/refs/sheet-row-1-first.png"; GROUND, HEIGHT, KEY = 640, 425, (255, 0, 255)
out = ROOT / "studio/outputs/pulp-fight/oscar-sheet-1/home1/game" / f"{sys.argv[1] if len(sys.argv) > 1 else 1}.png"

def cut(im):
    """The figure without the sheet's flat grey."""
    im = im.convert("RGB"); w, h = im.size
    for x, y in [(x, y) for x in range(0, w, 6) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 6) for x in (0, w - 1)]:
        p = im.getpixel((x, y))
        if p != KEY and max(p) - min(p) < 12 and min(p) > 185: ImageDraw.floodfill(im, (x, y), KEY, thresh=24)
    mask = Image.new("L", im.size); mask.putdata([0 if p == KEY else 255 for p in im.getdata()])
    im = im.convert("RGBA"); im.putalpha(mask.filter(ImageFilter.MinFilter(3))); return im.crop(im.getchannel("A").getbbox())

def put(screen, im, x):
    """Feet on the ground, with the stage's flat shadow."""
    a = im.getchannel("A"); sh = Image.new("RGBA", (im.width, round(im.height * .2)), (0, 0, 0, 0)); sh.putalpha(a.resize(sh.size).transpose(Image.Transpose.FLIP_TOP_BOTTOM).point(lambda v: v // 2))
    screen.alpha_composite(sh.crop((0, 0, sh.width, min(sh.height, 720 - GROUND))), (x - im.width // 2, GROUND)); screen.alpha_composite(im, (x - im.width // 2, GROUND - im.height + 4))

b = (GAME / "stages/bootleg-alley.sff").read_bytes(); stage = Image.open(io.BytesIO(b[b.index(b"\x89PNG"):])).convert("RGBA")   # the first picture, with its own colours
screen = stage.crop((160, 280, 1440, 1000)).convert("RGBA")
ryo = ikemen_sff.read(GAME / "chars/Ryo/Ryo.sff", {(0, 0)})[0, 0][0]; ryo = ryo.crop(ryo.getchannel("A").getbbox()); s = .27027 * 4
ryo = ryo.resize((round(ryo.width * s), round(ryo.height * s)), Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
him = cut(Image.open(SHEET).crop((634, 0, 1060, 1024))); him = him.resize((round(him.width * HEIGHT / him.height), HEIGHT), Image.Resampling.LANCZOS)
a = him.getchannel("A").point(lambda v: 255 if v > 127 else 0); him = him.convert("RGB").quantize(255).convert("RGBA"); him.putalpha(a)   # 255 colours and a hard edge, like a sprite
put(screen, him, 400); put(screen, ryo, 880)
out.parent.mkdir(parents=True, exist_ok=True); screen.convert("RGB").save(out); made.note(out, refs=[SHEET], meta={"What": "mock-up, not a picture from the game"}); print(out.name, "stage", stage.size, "ryo", ryo.size, "oscar", him.size)
