# Nina Velásquez (plays Dalva in "The Last Fare")

Picked by Marco on 2026-12-06: `ref-face-01.png`, from `outputs/dead-air/dead-air-chars-2/pulp08/odete/odete_00001_.png`.
- Recipe: SDXL 1.0 base + Pulp Cover Art 0.8, dpmpp_2m karras, CFG 7, 30 steps, 832×1216.
- Seed 903521649 (first image of the batch of 4).
- Changes asked: age her to about 40; swap the yellow trench coat for Dalva's cab uniform.

## Master (2026-12-06)
- Face reference (Marco, 2026-12-06): the storyboard rank and roadblock faces, `face/face-roadblock.png` and
  `face/face-rank.png`. Keep her exactly that age. Don't write age cues (lines, wrinkles, weathered,
  tired) into prompts: Qwen piles them on top of the reference and she comes out 55+ and grim
  (last-fare-dalva-dataset-1, rejected).
- Aged masters (current, Marco's picks): `master-aged-face.png` (last-fare-age-1, age-face #1) and
  `master-aged-full.png` (age-full #3). Early forties, fine lines, composed and tough, never sad, no glamour or pin-up poses.
- Current masters (black hair, Marco's picks): `master-black-face.png` (last-fare-hair-2, hair-face #2) and
  `master-black-full.png` (last-fare-hair-2, hair-full-front #1). Hair: jet black, 1950s waves (straight bob rejected).
- `master-dalva-01.png`: Marco's pick ("perfect"). From pick-02-clocktower → Qwen cap edit
  (last-fare-nina-cap-1, clock-cap #2) → Qwen fit pass (last-fare-nina-cap-2, fit-b-2 #4). This is the
  reference for everything that follows: face, age, cap, uniform.

## Picks (2026-12-06)
- `pick-01-harbor.png` (last-fare-chars-3, w030, nina-full #1) and `pick-02-clocktower.png`
  (last-fare-chars-3, w040, nina-half #4). Next: put the cap on them with Qwen-Image-Edit.

## Sheet (2026-12-06)
- `sheet.png`, composed by `scripts/compose-sheet.py` from `sheet.json`. Views and expressions are in
  `sheet/` (Marco's picks from last-fare-sheet-dalva-1): 34-left #2, 34-right #4, profile #3, back #3,
  driving #1, face-wary #3, face-sly #3, face-startled #2, face-awe #3. Front and neutral are the masters.

## Story (Marco, 2026-12-26)
- She was a reporter, unjustly accused of spreading false news. Now she works as a bouncer and drives
  a cab to make ends meet.
- Estela Vidal framed her, and Dalva doesn't know: see `../estela/canon.md`.

## Look
- 35 (Marco, 2026-12-26; canon said about 40 before, but she reads younger). The approved pictures
  stay as they are. A face with character: arched dark eyebrows, sharp sideways glance, a hint of a knowing half-smile.
- Jet-black hair in 1950s waves, chin to shoulder length, swept back from the forehead.
- Fair skin with warm cheeks, red lipstick (her one signature), small gold earrings.
- Not sexualised: practical clothes, competent before pretty.

## As Dalva
- Cap (decided 2026-12-06): yellow, flat-topped and structured (chauffeur / military style), short glossy
  black visor, thin black leather strap across the front with a brass button. No checkerboard, no TAXI
  patch. Shape reference: a black product photo kept out of git (`studio/outputs/last-fare/refs/cap-chauffeur-black.jpg`).
- A fitted yellow taxi company uniform jacket with brass buttons, a matching yellow peaked cap,
  a white collar, dark trousers and driving gloves.
- **Always trousers** (Marco, 2026-12-26), never a skirt, in every picture and game. Say "dark trousers"
  in the prompt.
- Prompt text: the `dalva` field in `games/last-fare/shots.json`.

## Consistency
- Keep the face with IP-Adapter Plus (approved 2026-11-17, `scripts/setup-ipadapter.sh`), using this image as
  the reference. A character LoRA comes later, if the reference sheet holds up.

## As a fighter (IKEMEN GO, 2026-12-26)
- Finish: poster shading with a dark outline, 32 colours, about 424 px tall (mock-up B,
  `scripts/ikemen-mock-dalva.py`).
- Moves: King's (by Jmorphman). The 255 drawings to make are in `ikemen/shots.json`
  (`scripts/ikemen-shots.py`).
- The cap stays on in every pose, flips and falls included. The one exception is the entrance: she
  holds it, puts it on and takes her stance (King throws the hat; Dalva doesn't).
- The brim may shade her eyes, but she always has a face.
- King is her sifu.
- The jacket stays buttoned, and has no belt.
- Her eyes may be hidden in the shadow of the cap's visor (Marco, 2026-12-26).
- How she is drawn: King's frames recoloured as Dalva, four consecutive frames on one sheet
  (`scripts/ikemen-guides.py`). Single frames were all rejected (Marco, 2026-12-26).
- Research: jaime, `research/ikemen/`. The game is played locally only.

## The story behind it all
- See `../story.md` (Marco, 2026-12-30): the forty men on the ship, the newspaper's owner, why Dalva was silenced.
