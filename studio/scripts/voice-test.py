"""Candidate voices for Óscar, made on the laptop with VoxCPM2. Runs locally, on the graphics card: pause any drawing first.

Usage (with the engine's own Python, from anywhere):
  ../voxcpm2/app/.venv/Scripts/python.exe -X utf8 studio/scripts/voice-test.py samples    the calm sample of each candidate, and its shouting one
  ../voxcpm2/app/.venv/Scripts/python.exe -X utf8 studio/scripts/voice-test.py lines      the test lines, several tries each, from those samples
Writes studio/outputs/pulp-fight/oscar-voice-1/<candidate>/<line>/*.wav with their recipes, and oscar-voice-1.json for studio-run.py.
The test is described in jaime's research/ikemen/12-one-fighter-into-another, session 3. A file that is already there is not made again.
"""
import json
import os
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
made = import_module("made")
ENGINE = made.ROOT.parent / "voxcpm2/app"
OUT = made.ROOT / "studio/outputs/pulp-fight/oscar-voice-1"
SEEDS = {"voice-1": 1101, "voice-2": 2202, "voice-3": 3303}
TRIES = 5
WHO = ("An androgynous man of forty-two with a low, slightly husky voice between masculine and feminine, calm and dry, "
       "native French speaker raised in Beirut with a light Lebanese accent, close-mic clean studio recording, no background noise")
CALM = "Le bar ferme à minuit, et je n'aime pas répéter. Finissez votre verre, prenez votre manteau, et rentrez chez vous."
LOUD = "shouting at the top of his lungs in a fight, furious, full effort, strained voice"
LOUD_TEXT = "Debout ! Debout, j'ai dit ! Viens ! Encore ! Plus fort que ça !"
LINES = {  # line: (title, text, direction, samples)
    "calm": ("Calm line, French: “Le bar est fermé. Toi aussi.”", "Le bar est fermé. Toi aussi.", "calm, dry, quietly amused", ["calm"]),
    "taunt": ("Taunt, Arabic: “Come on, get up. We've only just begun.”", "يلا، قوم. بعدنا بالأول.", "mocking, relaxed, Lebanese accent", ["calm"]),
    "move": ("Name of a move, shouted: “Fouetté !”", "Fouetté !", LOUD, ["calm", "loud"]),
    "shout": ("Shout without words: “Haaa !”", "Haaa !", LOUD, ["calm", "loud"]),
}


def run(jobs):
    """jobs: [(file, request, what was asked)]; makes those that are missing, in one go"""
    jobs = [j for j in jobs if not j[0].exists()]
    if not jobs:
        return print("nothing to make")
    os.chdir(ENGINE)
    sys.path.insert(0, str(ENGINE))
    motor, settings = import_module("ses_tasarim.motor"), import_module("ses_tasarim.ayarlar").load()
    requests = [{"id": f"r{n:03}", **request} for n, (_, request, _) in enumerate(jobs)]
    done = motor.run_sequence(settings, requests, OUT / "work")
    for (file, request, asked), r in zip(jobs, requests):
        if r["id"] not in done["audios"]:
            print("did not end properly:", file.relative_to(OUT))
            continue
        motor.write_wav(file, done["audios"][r["id"]])
        made.note(file, prompt=asked, resources=[("VoxCPM2 Q8", "checkpoint")], refs=[request["voice_ref"]] if "voice_ref" in request else [],
                  meta={"Seed": request["seed"], "Steps": motor.FIXED["adim"], "CFG": motor.FIXED["cfg"]})
        print(f"{file.relative_to(OUT)}: {len(done['audios'][r['id']]) / motor.SAMPLE_RATE:.2f} s")
    print(f"{len(jobs)} asked, {len(done['audios'])} made in {done['seconds']} s, at most {done['vram_peak_mb']} MB of graphics memory")


def directed(text, direction, seed, sample):
    """The sample gives the voice; the words in brackets, the acting"""
    return {"text": f"({direction}){text}", "seed": seed, "voice_ref": str(sample)}


def main():
    sample = lambda who, kind: OUT / who / "samples" / f"{kind}.wav"  # noqa: E731
    if sys.argv[1:] == ["samples"]:
        run([(sample(w, "calm"), {"text": f"({WHO}){CALM}", "seed": s}, f"({WHO})\n{CALM}") for w, s in SEEDS.items()])
        run([(sample(w, "loud"), directed(LOUD_TEXT, LOUD, s, sample(w, "calm")), f"({LOUD})\n{LOUD_TEXT}") for w, s in SEEDS.items() if sample(w, "calm").exists()])
    elif sys.argv[1:] == ["lines"]:
        run([(OUT / w / line / f"from-{kind}-{n + 1}.wav", directed(text, how, s + n, sample(w, kind)), f"({how})\n{text}")
             for w, s in SEEDS.items() for line, (_, text, how, kinds) in LINES.items() for kind in kinds if sample(w, kind).exists() for n in range(TRIES)])
    else:
        sys.exit(__doc__)
    titles = {"samples": "The voice samples, calm and loud", **{k: v[0] for k, v in LINES.items()}}
    (OUT / "oscar-voice-1.json").write_text(json.dumps({
        "name": "pulp-fight/oscar-voice-1", "tags": ["pulp-fight", "voices"], "characters": ["oscar"], "note": "Made on the laptop with VoxCPM2.",
        "models": {w: {"label": w.replace("-", " ").capitalize()} for w in SEEDS}, "concepts": {k: {"title": t} for k, t in titles.items()}}, indent=1, ensure_ascii=False) + "\n", "utf-8")


if __name__ == "__main__":
    main()
