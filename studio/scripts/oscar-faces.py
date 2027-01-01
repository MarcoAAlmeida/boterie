"""Óscar's face (characters/story.md): writes studio/batches/oscar-faces-1.json. Same pose, light and clothes every time, so that only the face changes.
Óscar is a trans man: he, him, his, always. Marco (2027-01-01): his face is clearly female, and he wants androgyny. The image model doesn't know that, and "a man" gave a male face (f1, first round), so the words for the model describe the features
it has to paint. Those words are for the model only: never use them for him in the story, the game or the bible.
The clothes are described from Marco's two photos (studio/outputs/references/oscar, not in the repo); the photos are never given to the model, so that nobody's face is copied."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ESTELA = "studio/characters/estela/picks-3/typewriter.png"
HIM = ("Head and shoulders portrait of a woman of about 35 in a man's suit, turned slightly to the right, looking at us. Her face is unmistakably a woman's face: a soft oval with full smooth cheeks, a small rounded chin, a narrow delicate jaw, a smooth forehead, large almond-shaped eyes, full natural lips, a slender smooth neck, narrow shoulders. "
       "She is Franco-Lebanese and clearly looks Middle Eastern: warm olive skin, dark natural eyebrows, dark deep-set eyes, an elegant arched nose. Her androgyny comes only from the short hair, the man's suit, which is a little too big for her, and her proud, relaxed, teasing look, like the owner of the place. "
       "No lipstick, no make-up, natural short eyelashes, no earrings, no jewellery. An invented face, not an actress and not a model, with character rather than perfect beauty. ")
CLOTHES = ("Wearing a loose grey tweed man's suit jacket with wide peaked lapels and a white pocket square, a white shirt with a long pointed collar, and a wide, short tie in very dark bottle green, almost black, with small white dots. No hat. ")
PAINT = ("Painted like <Picture 1>: a 1950s pulp magazine cover in gouache, soft visible brushwork, shapes made of paint and light, no black outlines, no comic-book lines, not a photograph. Use <Picture 1> only for the paint: the blonde woman of <Picture 1> is not in the picture; not her face, her hair, her make-up or her earrings. "
         "Plain warm beige painted background. Clear warm light from the left, the whole face easy to see. No signature, no frame, no writing.")
FACES = {
    "h1": ("1. The host", "Her hair: black and wavy, a short crop swept back and tucked behind the ear. High cheekbones, a long fine nose, dark brown eyes, one eyebrow a little raised, an amused half smile. "),
    "h2": ("2. The white streak", "Her hair: black and wavy, a short crop swept back, with one bold white streak rising from the forehead. A strong arched nose, dark brown eyes, tired and clever, the mouth closed, almost smiling. "),
    "h3": ("3. The curls", "Her hair: a short crown of loose dark brown curls, one curl on the forehead, the neck bare. A rounder face, hazel-green eyes, a slightly crooked nose, a playful crooked smile. "),
    "h4": ("4. The blade: the most masculine", "Her hair: jet black, very short, combed flat and shiny with a side parting. A slimmer face with sharp cheekbones, a narrow arched nose, nearly black eyes, straight eyebrows, a cool and ironic look. "),
    "h5": ("5. The star: the most feminine", "Her hair: black glossy waves parted at the side, a short bob that ends at the ears. A smooth oval face, a fine arched nose, very large dark eyes with heavy lids, chin up, very self-assured. "),
}
FIRST = {'f1': ('Rejected: first round, a man', ''), 'g1': ('Rejected: second round, still too male', '')}  # kept on the page, never drawn again: "a man" and "between a woman's and a man's" both gave a man
# The face of h1, which Marco called "much better", with truly short hair and a little older, as he asked: the picture itself is the reference.
H1 = "studio/outputs/pulp-fight/oscar-faces-1/home1/h1/1.png"
SAME = ("The person of <Picture 1>, painted again as the cover of a 1950s crime pulp magazine: exactly the same person, the same woman's face, the same bones, eyes, nose, mouth and expression, the same pose, grey tweed suit, white shirt, dark green tie with white dots. Change only three things in the person: the eyebrows, the age and the hair. The thin, arched, plucked eyebrows are gone: now thick, dark, almost straight, natural eyebrows, a little untidy, never plucked, like a man's, low over the eyes. No eyeliner and no long eyelashes. The person is a little older, about 42: fine lines at the corners of the eyes, a light line from the nose to the mouth, slightly heavier eyelids, a few grey hairs at the temples; still handsome, lively and clearly a woman's face, not old and not tired. "
        "The long pinned-up hair is gone: now a real short haircut, like a 1940s man's. The back of the neck and the area around the ears are bare, nothing is pinned up and nothing hangs behind the neck. "
        "The paint, the light and the background are new, like <Picture 2>: thick gouache with bold visible brushstrokes, strong rich colours, one hard warm lamp from the left, deep petrol-blue shadows on the other side of the face and the suit, strong contrast, a dark petrol-blue background with a warm amber glow behind the shoulder. Dramatic, but the whole face is easy to see. "
        "No black outlines, no comic-book lines, not a photograph, no writing, no frame. Use <Picture 2> only for the paint and the light: the blonde woman of <Picture 2> is not in the picture; not her face, her hair, her make-up or her earrings. ")
CUTS = {
    "i1": ("1b. The host, short waves", "Black hair, clipped close at the sides and the neck, with thick short waves on top swept back from the forehead."),
    "i2": ("1c. The host, combed flat", "Black hair, very short all over, combed flat and shiny with a clean side parting."),
    "i3": ("1d. The host, short and loose", "Black hair, short at the sides and the neck, a little longer on top, soft and untidy, with one loose lock falling on the forehead."),
}
# Marco: h1 looked like Dalva (black waves rolled at the neck, oval face, full cheeks, small straight nose, arched eyebrows). So everything here is the opposite of her, and no earlier face is a reference.
NEW = ("Head and shoulders portrait, turned slightly to the right, looking at us: a striking, androgynous Franco-Lebanese woman of about 42 with a man's haircut and a man's grey suit, who carries herself like the gentleman who owns the place. "
       "Her face is long, lean and bony: high sharp cheekbones, slightly hollow cheeks, a long narrow chin, a big elegant hooked nose with a high bridge, a wide mouth with thin pale lips, heavy-lidded amber-brown eyes, thick black eyebrows, almost straight, natural and never plucked. Clearly Middle Eastern, deep olive-brown skin, fine lines at the corners of the eyes. "
       "Still a woman's face: smooth skin with no trace of a beard, a fine jaw, a long slender neck without an Adam's apple, narrow shoulders. No make-up, no lipstick, no eyeliner, no long eyelashes, no earrings. A dry, amused half smile. An invented face, not an actress and not a model. ")
PULP = ("Painted like <Picture 1>: a 1950s crime pulp magazine cover in gouache, soft visible brushwork, rich colours, one hard warm light from the left, deep petrol-blue shadows on the other side of the face and the suit, a dark petrol-blue background with a dim amber glow. The whole face is easy to see. Shapes made of paint and light, no black outlines, no comic-book lines, not a photograph, no writing, no frame. "
        "Use <Picture 1> only for the paint and the light: the blonde woman of <Picture 1> is not in the picture; not her face, her hair, her make-up or her earrings. ")
ROUND4 = {
    "j1": ("A. Silver crop", "The hair is silver-grey, a very short man's crop, clipped close at the sides and the neck, a little longer on top and brushed forward; the eyebrows stay black. "),
    "j2": ("B. Combed flat, white streak", "The hair is black and straight, very short, combed flat to the head with a side parting, with one narrow white streak from the forehead; the ears and the neck are bare. "),
    "j3": ("C. Short salt-and-pepper curls", "The hair is a cap of very short tight curls, black and grey mixed, clipped close at the sides and the neck; the ears and the neck are bare. "),
    "j4": ("D. White, swept up", "The hair is pure white, thick and straight, swept up and back from the forehead, the sides and the neck clipped very short; the eyebrows stay black. "),
}
# Marco on j1: "way too male, way too old, adam's apple, come on". Back to the face of h1 ("much better, agreed"), without Dalva's hair. Never name an Adam's apple, a beard or a gentleman, not even after "without": the model draws what is named.
LIGHT = ("A 1950s crime pulp magazine cover in gouache: soft visible brushwork, rich colours, one hard warm light from the left, deep petrol-blue shadows on the other side, a dark petrol-blue background with a dim amber glow. Shapes made of paint and light, no black outlines, not a photograph, no writing. ")
EDIT = ("The woman of <Picture 1> with a new haircut, in a new light. Keep her face: the same bones, nose, mouth, smooth cheeks, slender smooth neck and amused look, the same grey tweed suit, white shirt and dark green tie with white dots. She is about 40. Her eyebrows are now thick, dark, straight and natural. No make-up, pale natural lips. ")
FRESH = ("Head and shoulders portrait, turned slightly to the right, looking at us: a boyish, androgynous Franco-Lebanese woman of about 40 in a loose grey suit, relaxed, proud and teasing. A woman's face, clearly Middle Eastern: smooth olive skin, smooth cheeks, a fine jaw, a slender smooth neck, a long elegant arched nose, amber-brown eyes, thick dark straight natural eyebrows, a wide mouth with pale natural lips, an amused half smile. No make-up, no earrings. An invented face, not an actress and not a model. ")
ROUND5 = {
    "k1": ("A. The face you liked, black pixie crop", H1, EDIT + "Her hair is cut very short: a black pixie crop, straight, brushed to the side over the forehead, the ears and the whole neck bare. " + LIGHT),
    "k2": ("B. The face you liked, short black curls", H1, EDIT + "Her hair is cut very short: a crop of small black curls, a few of them on the forehead, the ears and the whole neck bare. " + LIGHT),
    "k3": ("C. New face, short black curls", ESTELA, FRESH + "Her hair is a very short crop of black curls, the ears and the whole neck bare. " + CLOTHES.replace("man's ", "") + PULP),
    "k4": ("D. New face, short and parted at the side", ESTELA, FRESH + "Her hair is black, straight and very short, parted at the side and combed smooth, the ears and the whole neck bare. " + CLOTHES.replace("man's ", "") + PULP),
}
# Marco on i1: "not matching the style that we're targeting, should you provide Ryo AND Estela?" So both set the paint, and the words say little about it.
K1, RYO = "studio/outputs/pulp-fight/oscar-faces-1/home1/k1/1.png", "studio/characters/ryo/picks-2/suit.png"
KEEP = ("The woman of <Picture 1>, painted again by the painter of <Picture 2> and <Picture 3>, so that all three belong to the same series of 1950s pulp magazine covers. Keep her exactly: the same face, bones, nose, mouth, eyes, thick straight eyebrows, slender smooth neck, age and amused look, the same pose. She wears a loose dark grey tweed suit, painted simply, like the suit of <Picture 3>, a white shirt and a dark bottle-green tie with small white dots. No make-up. ")
STYLE = ("The paint of <Picture 2> and <Picture 3>: matt gouache, soft visible brushwork, calm simple shapes, natural colours, one hard warm light from the left and clear cool shadows. Not a photograph, no black outlines, no writing. The blonde woman of <Picture 2> and the man with the moustache of <Picture 3> are not in the picture: take only the paint from them. ")
SERIES = ("Painted by the painter of <Picture 1> and <Picture 2>, in the same series of 1950s pulp magazine covers: " + STYLE.split(": ", 1)[1].replace("<Picture 2>", "<Picture 1>").replace("<Picture 3>", "<Picture 2>"))
GREY, NIGHT = "Background: plain painted grey, like <Picture 2>. ", "Background: dark petrol blue with a dim amber glow, out of focus. "
ROUND6 = {
    "l1": ("A. Pixie crop, plain background", (K1, ESTELA, RYO), KEEP + "Keep the same very short black pixie crop. " + GREY + STYLE),
    "l2": ("B. Pixie crop, night background", (K1, ESTELA, RYO), KEEP + "Keep the same very short black pixie crop. " + NIGHT + STYLE),
    "l3": ("C. Short black curls", (K1, ESTELA, RYO), KEEP + "Only her hair is different: a very short crop of small black curls, a few of them on the forehead, the ears and the whole neck bare. " + NIGHT + STYLE),
    "l4": ("D. New face, parted at the side", (ESTELA, RYO), FRESH + "Her hair is black, straight and very short, parted at the side and combed smooth, the ears and the whole neck bare. " + CLOTHES.replace("man's ", "") + NIGHT + SERIES),
}
# Marco on k1: "A lot better, a lot, needs a more arched nose though, more middle-eastern".
def nose(words):
    return ("The woman of <Picture 1>, painted again by the painter of <Picture 2> and <Picture 3>, so that all three belong to the same series of 1950s pulp magazine covers. Keep her recognisable: the same jaw, cheeks, mouth, thick straight eyebrows, slender smooth neck, age, amused look and the same very short black pixie crop. "
            "Change her nose: the small straight nose is gone. " + words + " Her head is turned a little more to the side, so that the curve of the nose is easy to see. "
            "She looks more Middle Eastern, unmistakably Lebanese: warmer, deeper olive skin, large almond-shaped dark brown eyes, deep-set, with naturally darker eyelids. "
            "She wears a loose dark grey tweed suit, painted simply, like the suit of <Picture 3>, a white shirt and a dark bottle-green tie with small white dots. No make-up. ")
ROUND7 = {
    "m1": ("A. The pixie crop, arched nose", (K1, ESTELA, RYO), nose("Now it is long and elegant, with a high bridge and a clear arch in the middle.") + GREY + STYLE),
    "m2": ("B. The pixie crop, strong arched nose", (K1, ESTELA, RYO), nose("Now it is a big, proud, aquiline nose: a high bridge, a strong bump in the middle and a tip that points slightly down.") + GREY + STYLE),
    "m3": ("C. Strong arched nose, night background", (K1, ESTELA, RYO), nose("Now it is a big, proud, aquiline nose: a high bridge, a strong bump in the middle and a tip that points slightly down.") + NIGHT + STYLE),
}
b = {"name": "pulp-fight/oscar-faces-1", "tags": ["pulp-fight", "characters"], "characters": ["oscar"], "note": "Óscar's face: to choose a direction. Franco-Lebanese, about 35, he, androgynous, with female features, painted. Only the face and the hair change.",
     "workflow": "studio/workflows/minimax-h3-image-edit-3img.api.json", "steps": 6, "sampler": "euler", "scheduler": "simple", "width": 1024, "height": 1280, "batches_per_cell": 1, "seed_base": 20271701, "front": True,
     "models": {"home1": {"ckpt": "-", "cfg": 1.0, "label": "on the laptop"}},
     "concepts": {**{k: {"title": t, **dict(zip(("reference", "reference2", "reference3"), r)), "text": x} for k, (t, r, x) in ROUND7.items()}, **{k: {"title": t, **dict(zip(("reference", "reference2", "reference3"), r)), "text": x} for k, (t, r, x) in ROUND6.items()}, **{k: {"title": t, "reference": r, "text": x} for k, (t, r, x) in ROUND5.items()}, **{k: {"title": t, "reference": ESTELA, "text": NEW + x + CLOTHES + PULP} for k, (t, x) in ROUND4.items()}, **{k: {"title": t, "reference": H1, "reference2": ESTELA, "text": SAME + x} for k, (t, x) in CUTS.items()}, **{k: {"title": t, "reference": ESTELA, "text": HIM + x + CLOTHES + PAINT} for k, (t, x) in {**FACES, **FIRST}.items()}}}
assert (ROOT / ESTELA).is_file() and all((ROOT / p).is_file() for p in (H1, K1, RYO))
DROPPED = ['h3', 'h4', 'h5', 'i2', 'i3', 'j2', 'j3', 'j4', 'k2', 'k3', 'k4', 'l1', 'l2', 'l3', 'l4']  # stopped before they were drawn
b["concepts"] = {k: c for k, c in b["concepts"].items() if k not in DROPPED}
(ROOT / "studio/batches/oscar-faces-1.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n"); print(len(b["concepts"]), "pictures")
