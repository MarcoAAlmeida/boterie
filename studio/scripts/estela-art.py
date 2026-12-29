"""Estela's portraits, scenes and stage, painted from her agreed face and her accepted sheet.

Usage: python -X utf8 studio/scripts/estela-art.py     writes studio/batches/estela-art-{people,wide,stage}.json
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERS = "studio/characters/estela/"
FACE, SHEET = HERS + "picks-3/typewriter.png", HERS + "picks-13/sheet-12.png"
WHO = (" She is the woman of <Picture 1>, with the same face: about forty-five, a strong jaw, lines around her eyes and mouth, one raised eyebrow, red lips, "
       "short set golden-blonde waves that end above her collar, star-shaped diamond earrings. {} "
       "Painted like <Picture 1>: a 1950s pulp magazine cover in gouache, visible brushwork, hard light, deep petrol-blue shadows. Not a photograph. Tasteful, fully clothed. No letters, no words, no signature, no frame.")
DRESS = "She wears the dress of <Picture 2>: petrol-blue, V-neck with dark blue trim, long sleeves, black belt with a star buckle, calf-length skirt, black pumps."
GOWN = "She wears a black velvet evening gown with long sleeves and a petrol-blue satin stole."
PLAIN = "One single portrait on a plain flat light grey background. "
PEOPLE = {
    "face": ("Portrait: face", PLAIN + "Close-up of her face, filling the picture from hair to chin, turned slightly to the right, a cold, knowing look." + WHO.format(DRESS)),
    "bust-calm": ("Portrait: select screen", PLAIN + "Head, shoulders and chest, turned three-quarters to the right, chin a little raised, a polite smile that does not reach her eyes." + WHO.format(DRESS)),
    "bust-win": ("Portrait: after a win", PLAIN + "From the waist up, arms crossed, head tilted back, looking down at the viewer with a cold half smile." + WHO.format(DRESS)),
}
WIDE = {
    "title": ("Start menu", "Wide poster. She stands on the left third, seen from the knees up, one hand on her hip, looking at the viewer. Behind her a newspaper building at night with one big glowing star on its roof. "
              "The right half is only dark night sky and distant city lights." + WHO.format(DRESS)),
    "eyes": ("Super move", "Extreme close-up, very wide: only her eyes, eyebrows and one star-shaped diamond earring that flashes with light. Dark petrol-blue background with slanted streaks of light." + WHO.format("")),
    "newsroom": ("Intro 1: the friend", "A busy 1950s newsroom in the evening, desks, typewriters, green lamps, cigarette smoke. She sits on the edge of a desk and smiles warmly at a younger woman, who is seen only from behind at the right edge: "
                 "black curly hair, yellow jacket and yellow cap." + WHO.format(DRESS)),
    "typewriter": ("Intro 2: the column", "Night, the newsroom is empty and dark. She types alone at a black typewriter under one desk lamp, a cigarette burning in an ashtray, her face hard and concentrated, no smile. A small paper star lies beside the typewriter." + WHO.format(DRESS)),
    "presses": ("Intro 3: the presses", "A printing hall at night: giant dark presses roll long bands of newspaper through the air, steam and lamps. She stands small on an iron gallery above them with her hands on the rail, looking down." + WHO.format(DRESS)),
    "roof-door": ("Intro 4: the roof", "Before dawn, on the flat roof of the newspaper building. She steps out of a lit doorway onto the roof, wind in her skirt, loose newspaper pages flying past, a big glowing star sign behind her, the dark city below." + WHO.format(DRESS)),
    "front-page": ("Ending 1: the front page", "Morning at an elegant breakfast table. She holds an open newspaper and looks over its top edge, pleased with herself. The page towards us shows only grey blurred columns and a drawing of one big black star." + WHO.format(DRESS)),
    "toast": ("Ending 2: the toast", "A dark panelled office at night, one lamp. She raises a champagne glass to a heavy man in a suit who sits behind a big desk; his face is completely hidden in black shadow, only his hand with a glass is lit." + WHO.format(GOWN)),
    "window": ("Ending 3: one star", "She stands alone at a tall dark window at night, seen from the side, her stole slipping from one shoulder over the long sleeve, not smiling, tired and lonely. Outside, the sleeping city and one single bright star. Her face is reflected faintly in the glass." + WHO.format(GOWN)),
}
STYLE = " Only use <Picture 1> and <Picture 2> for the paint and the colours: 1950s pulp magazine gouache, visible brushwork, petrol blue. Nobody is in the picture: no person, no figure, no face. No letters, no words, no frame."
STAGE = {
    "stage-one": ("Stage, all in one", "An empty fighting game stage, seen straight from the side at eye level: the flat roof of a 1950s newspaper building before dawn. The lower third is a level, empty roof floor of dark wet tar paper from edge to edge. "
                  "Behind it a low brick parapet, a wooden water tower at the far left, chimneys and vents, a big star-shaped neon sign on an iron frame in the middle, and beyond it a city skyline under a petrol-blue sky with a thin orange line of dawn." + STYLE),
    "stage-far": ("Stage, sky and city", "A wide view of a 1950s city skyline before dawn seen from a high roof: rows of dark towers with a few lit windows, water tanks, haze between the buildings, a petrol-blue sky with thin clouds, a few stars and a thin orange line of dawn. No roof and no floor in front." + STYLE),
    "stage-near": ("Stage, the roof", "Only the flat roof of a 1950s newspaper building, seen straight from the side at eye level, cut out on a plain flat bright green background. The lower half is a level, empty floor of dark wet tar paper from edge to edge. "
                   "Along its back edge runs a low brick parapet; on it stand a wooden water tower at the far left, a brick chimney with vents at the far right. Above and between them everything is only flat bright green." + STYLE),
}


def main():
    base = {"workflow": "studio/workflows/minimax-h3-character-swap.api.json", "batches_per_cell": 2, "batch_size": 1, "steps": 6, "sampler": "euler", "scheduler": "simple",
            "same_seeds": False, "prefix": "", "negative": ""}
    lora = lambda s: {"ckpt": "-", "cfg": 1.0, "char_lora_strength": s}
    for name, concepts, (w, h), seed, models in (("people", PEOPLE, (1024, 1024), 20270401, {"plain": lora(0.0), "swap": lora(.6)}),
                                                 ("wide", WIDE, (1536, 1024), 20270402, {"plain": lora(0.0), "swap": lora(.6)}),
                                                 ("stage", STAGE, (1792, 1024), 20270403, {"plain": lora(0.0)})):
        batch = {"name": f"last-fare/estela-art-{name}", "note": "Estela's screens and stage.", **base, "width": w, "height": h, "seed_base": seed, "models": models,
                 "concepts": {k: {"title": t, "reference": FACE, "reference2": SHEET, "text": x} for k, (t, x) in concepts.items()}}
        if name == "stage":
            batch["batches_per_cell"] = 4
        (ROOT / f"studio/batches/estela-art-{name}.json").write_text(json.dumps(batch, indent=1, ensure_ascii=False) + "\n", "utf-8", newline="\n")
        print(name, len(concepts) * len(models) * batch["batches_per_cell"], "pictures")


if __name__ == "__main__":
    main()
