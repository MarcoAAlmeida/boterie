"""Puts the Bootleg LoRA's Hadouken exam, drawn one frame at a time, back on sheets of four, so bootleg-moves-page.py can show it.

Usage: python -X utf8 studio/scripts/bootleg-exam-sheets.py
Reads studio/outputs/last-fare/bootleg-exam-2/<model>/frame-<1..8>/, writes bootleg-4/qwen/hadouken-<1,2>-<model>/exam_0000<try>_.png
"""
from pathlib import Path

from PIL import Image

LAST = Path(__file__).resolve().parents[1] / "outputs/last-fare"

for step in ("none", "lora10", "lora15"):
    tries = [sorted((LAST / f"bootleg-exam-2/{step}/frame-{n}").glob("*.png")) for n in range(1, 9)]
    for t in range(min(map(len, tries))):
        for half in (0, 1):
            sheet = Image.new("RGB", (1024, 1024))
            for n in range(4):
                sheet.paste(Image.open(tries[half * 4 + n][t]).convert("RGB").resize((512, 512), Image.LANCZOS), (n % 2 * 512, n // 2 * 512))
            out = LAST / f"bootleg-4/qwen/hadouken-{half + 1}-{step}"
            out.mkdir(parents=True, exist_ok=True)
            sheet.save(out / f"exam_{t + 1:05d}_.png")
    print(step, [len(x) for x in tries])
