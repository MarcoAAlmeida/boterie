"""Óscar's character sheet (characters/story.md): writes studio/batches/oscar-sheet-1.json. Made like Ryo's (ryo-6-suit): wide pictures with several figures each, so that the face, the suit and the colours are the same in all of them.
Row 1 (face, front, side, back) sets the suit, from his agreed face. Rows 2 and 3 (expressions and ready to fight; details) are drawn from the row 1 that is chosen.
Óscar is he, him, his. The words for the model describe the female features that it has to paint, and are for the model only: see oscar-faces.py."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
FACE = "studio/characters/oscar/picks-1/face.png"
ROW1 = "studio/characters/oscar/picks-1/sheet-row-1.png"  # accepted by Marco, who would love wider trousers
ROW2 = "studio/characters/oscar/picks-1/sheet-row-2.png"  # accepted by Marco: "tie is too long, make a detail about it being short"
TIE = "The tie is very short and wide, a stubby, playful tie, exactly as short as in <Picture 1>: its point ends in the middle of the chest, above the first button of the waistcoat, and below it there is only white shirt. "
SHORT1, SHORT2 = "studio/characters/oscar/refs/sheet-row-1-short-tie.png", "studio/characters/oscar/refs/sheet-row-2-short-tie.png"  # from oscar-refs.py: the tie is shortened in the reference itself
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
    "row1w": ("Row 1 again: too wide, a skirt", (ROW1,),
        "The same character sheet as <Picture 1>, with the same four figures, the same face, poses, colours, clothes and paint. Change only this. The trousers are much wider: very wide 1930s legs, like a long skirt divided in two, falling loose and straight from the hips in deep soft folds, with turn-ups that almost cover the shoes. "
        "The second figure looks straight at us, with an amused half smile. In the fourth figure, seen from behind, the shoes point away from us: only two dark green heels and a little white leather are visible. All the figures are a little smaller, with empty grey space under the shoes. Plain flat light grey background. No letters, no lines, no frame."),
    "row1x": ("Row 1 again: wide trousers", (ROW1,), ""),   # "like a long skirt divided in two" gave a skirt
    "row2": ("Row 2: amused, charming, cold anger, ready to fight", (ROW1, FACE), ""),
    "row3": ("Row 3: details", (ROW1,), ""),
    "row2s": ("Row 2 again: the short tie", (SHORT2,), ""),
    "row3p": ("Row 3: details on him, in poses", (SHORT1, SHORT2), ""),   # Marco on row3: "need to be details embedded into poses, otherwise you're just forcing the AI to guess"
    "row1s": ("Row 1 again: the short tie, wide trousers", (SHORT1,), ""),
}
LIKE = "Painted exactly like <Picture 1>: matt gouache of a 1950s pulp magazine cover, soft visible brushwork, warm light from the left, no black outlines, not a photograph. Plain flat light grey background. No letters, no labels, no lines, no frame."
TEXT = {
    "row2s": "The same character sheet as <Picture 1>, with the same four figures, the same faces, expressions, poses, colours, clothes and paint. Repaint cleanly the white shirt under the tie, with soft folds, and the opening of the bottle-green waistcoat below it. " + TIE + "In the fighting figure the short tie flies to one side, in one single short piece with a pointed end. " + LIKE,
    "row3p": "Details of the clothes of the person of <Picture 1> and <Picture 2>, worn on the body, in four large close-ups side by side in one row, each in a pose. "
        "First: the chest and the arms, without the jacket, from the chin to the waist: two hands buttoning the bottle-green waistcoat over the white shirt with rolled-up sleeves, and the short dotted tie. "
        "Second: the head and one hand, in profile to the right: the fingers tip the brim of the cream panama hat with the bottle-green band, the big proud aquiline nose under the brim. "
        "Third: from the shoulders to the knees, seen from the side: the pale blue jacket carried over one shoulder on a finger, the other hand in the pocket of the very high-waisted, wide pleated trousers, the waistcoat ending at the waistband. "
        "Fourth: one leg kicking high to the right, from the hip to the shoe: the wide pale blue trouser leg with its turn-up swinging back from the ankle, and the two-tone lace-up shoe, white with dark green toe and heel, its sole a little visible. " + TIE + LIKE,
    "row1s": "The same character sheet as <Picture 1>, four different figures side by side in one row, with the same face, clothes, colours and paint. First, on the left: the same large close-up of her head and shoulders. Second: her whole body from the front, in the same relaxed stance, one hand in the trouser pocket, the cream panama hat in the other hand, the bottle-green waistcoat under the open jacket. "
        "Third: her whole body in exact profile, wearing the hat. Fourth: her whole body from behind, bare head; her shoes point away from us, so that only two dark green heels are visible. " + TIE +
        "One change in the clothes: the pale blue trousers are cut wider, loose 1930s pleated trousers with two clearly separate straight legs, each leg about one third wider than in <Picture 1>, with a sharp crease and turn-ups. All the shoes are fully inside the picture, with empty grey space under them. " + LIKE,
    "row1x": "The same character sheet as <Picture 1>, four different figures side by side in one row, with the same face, clothes, colours and paint. First, on the left: the same large close-up of her head and shoulders, as big as in <Picture 1>. Second: her whole body from the front, in the same relaxed stance, one hand in the trouser pocket, the cream panama hat in the other hand, her face turned to us with an amused half smile. "
        "Third: her whole body in exact profile, wearing the hat. Fourth: her whole body from behind, bare head; her shoes point away from us, so that only two dark green heels are visible. "
        "One change in the clothes: the pale blue trousers are cut wider, loose 1930s pleated trousers with two clearly separate straight legs, each leg about one third wider than in <Picture 1>, with a sharp crease, turn-ups, and light between the legs. " + TIE + "The whole figures are a little smaller than in <Picture 1>, with empty grey space under the shoes. " + LIKE,
    "row2": "A new character sheet of the woman of <Picture 1> and <Picture 2>, four separate figures side by side in one row. The first three are large close-ups of her head and shoulders in the pale blue suit, white shirt and bottle-green tie with white dots, bare head, all the same size, turned slightly to the right, each with a different expression. "
        "First: amused, one eyebrow raised, a crooked half smile. Second: charming, a warm open smile that shows the teeth, eyes a little narrowed. Third: cold anger, very still, the eyes half closed and fixed on us, the mouth a straight line, restrained and natural, not exaggerated. "
        "Fourth, on the right: her whole body from head to shoes, ready to fight, without the jacket and without the hat: a white shirt with the sleeves rolled up above the elbows, the buttoned bottle-green waistcoat, the short dotted tie flying to one side, very wide pale blue trousers with deep folds and turn-ups, two-tone shoes, white with dark green toes and heels. She stands on one leg, the other knee lifted high to kick, both fists up in front of her, light and balanced, the whole figure inside the picture. "
        "In every figure she has the same face: olive skin, a big proud aquiline nose, thick straight black eyebrows, a very short straight black pixie crop, a slender smooth neck, no make-up. " + LIKE,
    "row3": "The clothes of the person of <Picture 1>, painted alone as five separate objects side by side in one row, large and clear, with nobody in the picture: no face, no body, no hands. First: the buttoned bottle-green waistcoat from the front, with its points and small pockets. Second: the short, wide bottle-green tie with white dots, knotted. "
        "Third: the cream panama hat with its bottle-green band. Fourth: the pale blue jacket with wide lapels, folded over, with the white pocket square. Fifth: the pair of two-tone lace-up shoes, white with dark green toes and heels, one from the side and one from above. The same colours and cloth as in <Picture 1>. " + LIKE,
}
ROWS = {k: (t, r, TEXT.get(k, x)) for k, (t, r, x) in ROWS.items()}
b = {"name": "pulp-fight/oscar-sheet-1", "tags": ["pulp-fight", "characters"], "characters": ["oscar"], "note": "Óscar's character sheet: pale blue panama suit, bottle-green waistcoat and dotted tie, panama hat, two-tone shoes. Row 1 sets the suit; the other rows follow from it.",
     "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "steps": 6, "sampler": "euler", "scheduler": "simple", "width": 1792, "height": 1024, "batches_per_cell": 2, "seed_base": 20272101, "front": True,
     "models": {"home1": {"ckpt": "-", "cfg": 1.0, "label": "on the laptop"}},
     "concepts": {k: {"title": t, **dict(zip(("reference", "reference2", "reference3"), r)), "text": x} for k, (t, r, x) in ROWS.items()}}
b["concepts"]["game"] = {"title": "Mock-up: on the alley stage, opposite Ryo", "reference": ROW1, "text": "Put together by oscar-mock.py, not drawn by a model and not a picture from the game."}
assert all((ROOT / r).is_file() for _, rs, _ in ROWS.values() for r in rs)
(ROOT / "studio/batches/oscar-sheet-1.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"); print(len(ROWS), "rows")
