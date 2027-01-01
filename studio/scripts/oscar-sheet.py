"""Óscar's character sheet (characters/story.md): writes studio/batches/oscar-sheet-1.json. Made like Ryo's (ryo-6-suit): wide pictures with several figures each, so that the face, the suit and the colours are the same in all of them.
Row 1 (face, front, side, back) sets the suit, from his agreed face. Rows 2 and 3 (expressions and ready to fight; details) are drawn from the row 1 that is chosen.
Óscar is he, him, his. The words for the model describe the female features that it has to paint, and are for the model only: see oscar-faces.py."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FACE = "studio/characters/oscar/picks-1/face.png"
WHO = ("the same woman with the same face as in <Picture 1>: olive skin, a big proud aquiline nose, thick straight black eyebrows, dark eyes, a very short straight black pixie crop, a slender smooth neck, no make-up")
SUIT = ("a pale blue panama suit, light summer cloth, elegant 1930s cut: a loose unlined two-button jacket with soft shoulders and wide lapels, worn open, and a white pocket square; very wide high-waisted pale blue trousers with pleats and turn-ups; a bottle-green waistcoat; a white shirt with a long pointed collar; a short, wide bottle-green tie with white dots; "
        "two-tone lace-up shoes, white with dark green toes and heels")
END = "The dark suit of <Picture 1> is gone. Painted exactly like <Picture 1>: matt gouache of a 1950s pulp magazine cover, soft visible brushwork, warm light from the left, no black outlines, not a photograph. Plain flat light grey background. No letters, no labels, no lines, no frame."
ROWS = {
    "row1": ("Row 1: face, front, side, back", (FACE,),
        "Character sheet of the woman of <Picture 1>, four separate figures side by side in one row. First, on the left: a large close-up of her head and shoulders, turned three-quarters to the right, bare head, an amused half smile. "
        "Second: her whole body from the front, relaxed and proud, the weight on one leg, one hand in the trouser pocket, the other hand holding a cream panama hat with a bottle-green band beside the thigh. Third: her whole body in exact profile, facing right, standing straight, wearing the panama hat. "
        "Fourth: her whole body seen from behind, standing straight, bare head, her back to us and her face not visible. The three whole figures have the same height, with their shoes on the same line and fully inside the picture. "
        "In every figure she is " + WHO + ", and wears the same clothes: " + SUIT + ". The back of the jacket is plain. " + END),
}
b = {"name": "pulp-fight/oscar-sheet-1", "tags": ["pulp-fight", "characters"], "characters": ["oscar"], "note": "Óscar's character sheet: pale blue panama suit, bottle-green waistcoat and dotted tie, panama hat, two-tone shoes. Row 1 sets the suit; the other rows follow from it.",
     "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "steps": 6, "sampler": "euler", "scheduler": "simple", "width": 1792, "height": 1024, "batches_per_cell": 2, "seed_base": 20272101, "front": True,
     "models": {"home1": {"ckpt": "-", "cfg": 1.0, "label": "on the laptop"}},
     "concepts": {k: {"title": t, **dict(zip(("reference", "reference2", "reference3"), r)), "text": x} for k, (t, r, x) in ROWS.items()}}
assert all((ROOT / r).is_file() for _, rs, _ in ROWS.values() for r in rs)
(ROOT / "studio/batches/oscar-sheet-1.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"); print(len(ROWS), "rows")
