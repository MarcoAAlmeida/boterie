"""King's kicks at their longest reach, on one picture with numbers: to choose, with Marco, which way Óscar's feet point. Runs locally.
Writes studio/outputs/pulp-fight/oscar-sheet-1/home1/king/1.png and prints which sprite each number is."""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
ROOT = Path(__file__).resolve().parents[2]; KING = ROOT.parent / "pulp-fight/game/chars/King"; Z = 4
MOVES = [230, 235, 240, 245, 250, 255, 430, 440, 450, 640, 650, 1100, 1201, 1300, 3000, 3110]
air = (KING / "Anim.air").read_text("latin1"); pairs, order = {}, {}
for m in re.finditer(r"^\[Begin Action (\d+)\][^\n]*\n(.*?)(?=^\[Begin Action|\Z)", air, re.S | re.M | re.I):
    if int(m[1]) in MOVES: order[int(m[1])] = list(dict.fromkeys((int(a), int(b)) for a, b in re.findall(r"^\s*(\d+)\s*,\s*(\d+)\s*,\s*-?\d+\s*,\s*-?\d+\s*,", m[2], re.M)))
im = ikemen_sff.read(KING / "Sprite.sff", {k for v in order.values() for k in v})
best, seen = [], set()
for a in MOVES:
    k = max((k for k in order.get(a, []) if k in im and im[k][0].height < 170), key=lambda k: im[k][0].width - im[k][1][0], default=None)
    if k and k not in seen: seen.add(k); best.append((a, k))
font = ImageFont.truetype("arialbd.ttf", 34); cols = 6; cw, ch = 440, 520; W = Image.new("RGB", (cols * cw, -(-len(best) // cols) * ch), (212, 212, 212)); d = ImageDraw.Draw(W)
for n, (a, k) in enumerate(best):
    s = im[k][0]; s = s.crop(s.getchannel("A").getbbox()); z = min(Z, (cw - 20) / s.width, (ch - 60) / s.height); s = s.resize((round(s.width * z), round(s.height * z)), Image.Resampling.NEAREST)
    x, y = n % cols * cw, n // cols * ch; W.paste(s, (x + (cw - s.width) // 2, y + ch - 10 - s.height), s); d.text((x + 12, y + 8), str(n + 1), font=font, fill=(160, 0, 0)); print(n + 1, "move", a, "sprite", k)
out = ROOT / "studio/outputs/pulp-fight/oscar-sheet-1/home1/king/1.png"; out.parent.mkdir(parents=True, exist_ok=True); W.save(out); made.note(out, meta={"What": "King's own drawings, for the position of the feet"})
