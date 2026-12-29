"""super-eyes.png was accepted with blue irises; Ryo's eyes are dark brown (Marco, 2026-12-29). Recolours only the irises, keeps the blue light and the sparkle.

Usage: python studio/scripts/ryo-brown-eyes.py      art/super-eyes.png -> art/super-eyes-brown.png (use this one)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ART = Path(__file__).resolve().parents[1] / "characters/ryo/art"
a = np.asarray(Image.open(ART / "super-eyes.png").convert("RGB")).astype(np.float32)
y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
m = np.zeros(a.shape[:2], np.float32)
for cx, cy, r in ((725, 518, 57), (1306, 536, 50)):
    m = np.maximum(m, np.clip((r - np.hypot(x - cx, y - cy)) / 7, 0, 1))
sparkle = np.asarray(Image.fromarray(((a[..., 0] > 215) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))) / 255
m = (m * (1 - sparkle))[..., None]
light = (a @ np.array([.3, .5, .2]))[..., None]
brown = np.clip(light * .4 * np.array([1.12, .8, .6]) + np.array([9, 6, 6]), 0, 255)
Image.fromarray((a * (1 - m) + brown * m).round().astype(np.uint8)).save(ART / "super-eyes-brown.png")
