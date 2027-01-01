"""Óscar's face, first round (characters/story.md): writes studio/batches/oscar-faces-1.json. Six different men, same pose, light and clothes, so that only the face changes.
The clothes are described from Marco's two photos (studio/outputs/references/oscar, not in the repo); the photos are never given to the model, so that nobody's face is copied."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ESTELA = "studio/characters/estela/picks-3/typewriter.png"
HIM = ("Head and shoulders portrait of one man, turned slightly to the right, looking at us. He is about 35, Franco-Lebanese, clearly Middle Eastern: warm olive skin, thick dark eyebrows, large deep-set eyes with heavy dark lashes, a strong nose. "
       "He is androgynous and elegant: a slim neck, a smooth shaved face without beard or moustache, fine but firm features. An invented face, not an actor and not a model, with character rather than perfect beauty. ")
CLOTHES = ("He wears a loose grey tweed suit jacket with wide peaked lapels and a white pocket square, a white shirt with a long pointed collar, and a wide, short, bottle-green tie with small white dots. No hat. ")
PAINT = ("Painted like <Picture 1>: a 1950s pulp magazine cover in gouache, soft visible brushwork, shapes made of paint and light, no black outlines, no comic-book lines, not a photograph. Use <Picture 1> only for the paint: the woman of <Picture 1> is not in the picture, and he doesn't have her face, her hair or her earrings. "
         "Plain warm beige painted background. Clear warm light from the left, the whole face easy to see. No signature, no frame, no writing.")
FACES = {
    "f1": ("1. The host", "Hair: black, thick and wavy, short at the sides, swept back from the forehead. Face: long and lean, high cheekbones, a long straight nose, dark brown eyes, one eyebrow a little raised, an amused half smile. "),
    "f2": ("2. The white streak", "Hair: black and wavy, swept back, with one bold white streak rising from the forehead. Face: a strong arched nose with a high bridge, hollow cheeks, dark brown eyes, tired and clever, the mouth closed, almost smiling. "),
    "f3": ("3. The curls", "Hair: a loose crown of dark brown curls, cut short at the sides, one curl on the forehead. Face: a shorter oval, a soft jaw, a slightly crooked nose, hazel-green eyes, full lips, a playful crooked smile. "),
    "f4": ("4. The blade", "Hair: jet black, short, combed flat and shiny with a side parting. Face: angular, a sharp jaw, a narrow aquiline nose, nearly black eyes, straight heavy eyebrows, thin lips, a cool and ironic look. "),
    "f5": ("5. The star", "Hair: black glossy waves down to the ears, parted at the side. Face: the most glamorous and androgynous of all, smooth oval, a fine arched nose, very large dark eyes with a thin line of black kohl, full lips, chin up, sure of himself. "),
    "f6": ("6. Early white", "Hair: pure white, thick and wavy, short at the sides, swept back, although he is only 35; the eyebrows stay black. Face: lean, a strong straight nose, high cheekbones, amber-brown eyes, fine lines of laughter beside them, a dry half smile. "),
}
b = {"name": "pulp-fight/oscar-faces-1", "tags": ["pulp-fight", "characters"], "characters": ["oscar"], "note": "Óscar's face, first round: six different men, to choose a direction. Franco-Lebanese, about 35, androgynous, painted. The clothes are only a first idea.",
     "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "steps": 6, "sampler": "euler", "scheduler": "simple", "width": 1024, "height": 1280, "batches_per_cell": 1, "seed_base": 20270101, "front": True,
     "models": {"home1": {"ckpt": "-", "cfg": 1.0, "label": "first round"}},
     "concepts": {k: {"title": t, "reference": ESTELA, "text": HIM + x + CLOTHES + PAINT} for k, (t, x) in FACES.items()}}
assert (ROOT / ESTELA).is_file()
(ROOT / "studio/batches/oscar-faces-1.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"); print(len(FACES), "faces")
