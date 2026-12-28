"""The review page for Bootleg Dalva's pictures: portraits, screens, scenes and the seven falling poses.

Usage: python -X utf8 studio/scripts/bootleg-art-page.py     writes studio/outputs/last-fare/bootleg-art.html
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TITLES = {
    "bootleg-art-3": {"face": "Face: life bar", "bust-calm": "Calm portrait: character grid and select screen", "bust-guard": "Fighting portrait: versus screen", "bust-win": "Winning portrait: victory screen"},
    "bootleg-art-2": {"title": "Title screen", "select-confirm": "After you pick her", "versus": "Versus screen, whole body", "super-cut-in": "Special move: Hadouken", "super-kick": "Special move: kick",
                      "continue": "Continue?", "game-over": "Game over", "ending-door": "Ending: locking up at dawn", "stage-alley": "Stage: the alley behind the club"},
    "bootleg-art-4": {"ending-bar": "Ending: at the bar, mask off"},
    "bootleg-art": {"mask": "Tying on her mask", "taxi": "Taxi in the rain", "guard-door": "At the club door", "kick-alley": "Kick in the alley", "kick-bar": "Kick in the bar", "knee-rooftop": "Rooftop leap",
                    "windup-docks": "Hadouken on the docks", "blast-street": "Hadouken in the street", "guard-ring": "Warehouse fight", "spin-stairs": "Kick on the stairs"},
    "bootleg-extra": {f"frame-{n}": f"Falling from a throw, {t}" for n, t in zip(range(468, 475), ("5920,0", "5920,1", "5920,2", "5920,3", "5930,0", "5930,1", "5930,2"))},
}
SKIP = {"ending-door": [3], "super-cut-in": [1]}  # plainly broken

pages = ROOT / "studio/outputs/last-fare/bootleg-art-page"
pages.mkdir(exist_ok=True)
files = []
for name, titles in TITLES.items():
    b = json.loads((ROOT / f"studio/batches/{name}.json").read_text("utf-8"))
    b["concepts"] = {k: b["concepts"][k] | {"title": t, "skip": SKIP.get(k, [])} for k, t in titles.items()}
    b["show_reference"] = name == "bootleg-extra"
    b["note"] = {"bootleg-extra": "The seven poses missing from the studio page. The first picture is the regular Dalva."}.get(name, "")
    files.append(pages / f"{name}.json")
    files[-1].write_text(json.dumps(b), "utf-8")
sys.exit(subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "studio/scripts/feedback-page.py"), str(ROOT / "studio/outputs/last-fare/bootleg-art.html"), *map(str, files)]))
