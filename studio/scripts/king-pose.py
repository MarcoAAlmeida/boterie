"""Enlarges one of King's drawings into a pose reference: king-pose.py <number> <group> <item>. Writes studio/outputs/references/oscar/king-<number>.png (not in the repo)."""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import ikemen_sff, made
ROOT = Path(__file__).resolve().parents[2]; n, k = sys.argv[1], (int(sys.argv[2]), int(sys.argv[3])); GREY = (212, 212, 212)
s = ikemen_sff.read(ROOT.parent / "pulp-fight/game/chars/King/Sprite.sff", {k})[k][0]; s = s.crop(s.getchannel("A").getbbox())
g = Image.new("RGB", (s.width + 12, s.height + 8), GREY); g.paste(s, (6, 4), s); g = g.resize((g.width * 4, g.height * 4), Image.Resampling.NEAREST).filter(ImageFilter.GaussianBlur(1.8))
z = min(1010 / g.height, 1010 / g.width); g = g.resize((round(g.width * z), round(g.height * z)), Image.Resampling.LANCZOS)
W = Image.new("RGB", (1024, 1024), GREY); W.paste(g, ((1024 - g.width) // 2, 1020 - g.height)); f = ROOT / f"studio/outputs/references/oscar/king-{n}.png"; W.save(f)
made.note(f, meta={"What": f"King's drawing {k[0]},{k[1]}, enlarged, for the pose only"}); print(f.name)
