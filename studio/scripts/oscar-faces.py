"""Óscar's face (characters/story.md): writes studio/batches/oscar-faces-1.json. Same pose, light and clothes every time, so that only the face changes.
Óscar is a trans man: he, him, his, always. Marco (2027-01-01): his face is clearly female, and he wants androgyny. The image model doesn't know that, and "a man" gave a male face (f1, first round), so the words for the model describe the features
it has to paint. Those words are for the model only: never use them for him in the story, the game or the bible.
The clothes are described from Marco's two photos (studio/outputs/references/oscar, not in the repo); the photos are never given to the model, so that nobody's face is copied."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ESTELA = "studio/characters/estela/picks-3/typewriter.png"
HIM = ("Head and shoulders portrait of one strikingly androgynous person of about 35, turned slightly to the right, looking at us. Franco-Lebanese, clearly Middle Eastern: warm olive skin, thick dark natural eyebrows, large deep-set dark eyes, a strong nose. "
       "The face is exactly between a woman's and a man's: female bones, with a smooth soft jaw, a small chin, a slim neck without an Adam's apple and no trace of a beard, but a boyish haircut, a firm direct look and the bearing of a gentleman. At first sight nobody could say whether this is a handsome woman or a beautiful young man. "
       "Natural lips without lipstick, no make-up, natural short eyelashes, no earrings. Relaxed and proud, with the easy confidence of the owner of the place. An invented face, not an actor and not a model, with character rather than perfect beauty. ")
CLOTHES = ("Wearing a loose grey tweed man's suit jacket with wide peaked lapels and a white pocket square, a white shirt with a long pointed collar, and a wide, short tie in very dark bottle green, almost black, with small white dots. No hat. ")
PAINT = ("Painted like <Picture 1>: a 1950s pulp magazine cover in gouache, soft visible brushwork, shapes made of paint and light, no black outlines, no comic-book lines, not a photograph. Use <Picture 1> only for the paint: the blonde woman of <Picture 1> is not in the picture; not her face, her hair, her make-up or her earrings. "
         "Plain warm beige painted background. Clear warm light from the left, the whole face easy to see. No signature, no frame, no writing.")
FACES = {
    "g1": ("1. The host", "Hair: black, thick and wavy, cut short like a man's, swept back from the forehead. Face: long and lean, high cheekbones, a long straight nose, dark brown eyes, one eyebrow a little raised, an amused half smile. "),
    "g2": ("2. The white streak", "Hair: black and wavy, cut short like a man's, swept back, with one bold white streak rising from the forehead. Face: a strong arched nose with a high bridge, slightly hollow cheeks, dark brown eyes, tired and clever, the mouth closed, almost smiling. "),
    "g3": ("3. The curls", "Hair: a loose crown of dark brown curls, cut short at the sides and the neck, one curl on the forehead. Face: a shorter oval, a soft chin, a slightly crooked nose, hazel-green eyes, full lips, a playful crooked smile. "),
    "g4": ("4. The blade", "Hair: jet black, very short, combed flat and shiny with a side parting, like a 1930s gentleman. Face: angular, a narrow aquiline nose, nearly black eyes, straight heavy eyebrows, a cool and ironic look. "),
    "g5": ("5. The star", "Hair: black glossy waves, parted at the side, short at the neck, just covering the top of the ears. Face: a smooth oval, a fine arched nose, very large dark eyes with heavy lids, full lips, chin up, very self-assured. "),
}
FIRST = {"f1": ("First round: drawn as a man, too male", "")}  # kept on the page, never drawn again
b = {"name": "pulp-fight/oscar-faces-1", "tags": ["pulp-fight", "characters"], "characters": ["oscar"], "note": "Óscar's face: to choose a direction. Franco-Lebanese, about 35, he, androgynous, with female features, painted. Only the face and the hair change.",
     "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "steps": 6, "sampler": "euler", "scheduler": "simple", "width": 1024, "height": 1280, "batches_per_cell": 1, "seed_base": 20270201, "front": True,
     "models": {"home1": {"ckpt": "-", "cfg": 1.0, "label": "on the laptop"}},
     "concepts": {k: {"title": t, "reference": ESTELA, "text": HIM + x + CLOTHES + PAINT} for k, (t, x) in {**FACES, **FIRST}.items()}}
assert (ROOT / ESTELA).is_file()
(ROOT / "studio/batches/oscar-faces-1.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"); print(len(FACES), "faces")
