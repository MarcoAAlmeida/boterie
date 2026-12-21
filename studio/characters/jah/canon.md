# @jah: canon

Chosen 2026-12-18. This is the one look for @jah: a clean chibi lion, used for the site, the
mascot, the games and the jah LoRA.

## Files

| What | File |
| --- | --- |
| Master (the source of truth) | `master/master-v1.png` |
| Face crop of the master (reference for eye edits) | `master/master-v1-face.png` |
| Identity sheet: turnaround and expressions | `keep/sheet-identity.png` |
| Key poses, neutral outfit | `keep/sheet-poses.png` |
| Outfits, and the fatigues action poses | `keep/sheet-outfits.png` |
| Palette swatch strip | `keep/palette.png` (values in `palette.json`) |
| Mascots, transparent PNG | `keep/mascot/front.png`, `portrait.png`, `thumbs-up.png`, `two-thumbs-up.png` |
| 128 px pixel check | `keep/pixel-128.png` (palette `pixel-palette.json`) |
| Every single image on the sheets | `picks/` (also the LoRA dataset) |
| Sheet layouts | `sheets/*.json`, built with `studio/scripts/compose-sheet.py` |
| The jah LoRA: jah-q1 at step 3000, trigger `jahlion`, on Qwen-Image-2512 (chosen by Marco 2026-12-21) | `studio/outputs/jah/lora-jah-q1/out/jah-q1.safetensors` (295 MB, gitignored; workflow `studio/workflows/qwen-image-2512-lora.api.json`) |

## Why this look

- Clean chibi proportions: a big head and mane, roughly half the figure's height, on a short body.
- Simple solid dot eyes, the same in every image: friendly and readable at small sizes, with no
  uncanny detail.
- Bold black outline and flat colour fills, so it cuts out cleanly, pixelizes well at 128 px and
  reads as a mascot.
- The same face, colours and proportions hold across the 35 images on the sheets.

## The look

- A young anthropomorphic lion standing upright, chibi proportions.
- Mane: a big, spiky crimson mane framing the face and falling over the shoulders; a crimson tuft on
  the tail. Eyebrows are short crimson arcs.
- Face: orange fur, a cream snout, a small dark-brown nose, a calm closed smile.
- Eyes: solid black dots with one small white highlight each. No iris, no sclera, no lashes.
- Ears: round, mint green, with a darker mint inner ear.
- Lines: thick black outline, flat fills, minimal shading.

### Eye rule

The eyes are always solid black dots with a single white highlight, as on the master. In fighting
and aiming poses he looks toward the target, not at the viewer. If an image drifts, fix only the
eyes with a two-image edit, using `master/master-v1-face.png` as image 2.

The LoRA must not learn to always look at the camera. In dataset prompts, say where he looks:
ahead in the direction he moves, at what he holds or works on, or away. Only front-facing
standing poses may meet the viewer. Captions name the gaze too ("looking right", "looking at
the screen", "looking at the viewer").

## Outfits

| Outfit | What he wears |
| --- | --- |
| Neutral (default) | light denim jacket, white t-shirt, dark blue jeans with rolled cuffs, red sneakers with white soles |
| Corporate | charcoal suit, white shirt, black tie, black shoes; a variant with the mane tied in a bun |
| Beachwear | Hawaiian shirt (light blue, red hibiscus), khaki shorts, flip-flops |
| Fatigues | olive field jacket with pockets, cargo trousers, black combat boots, no insignia; for platform shooters |

## Poses on the sheets

- Neutral: idle, run, dash, crouch, ultra-low crouch, jump take-off, in the air, landing, wall
  slide, punch, roundhouse kick, standing guard, crouching guard, aim and blow a blowpipe, hurt,
  dazed, knocked out.
- Fatigues: standing guard, crouching guard, punch, hurt, aim and blow the blowpipe, roundhouse
  kick, dazed, knocked out.
- Mascot: front, portrait, thumbs-up, two thumbs-up.
- The blowpipe fires seeds; the seeds will be separate sprites later.

## Palette

Taken from the master and the outfit images (median of a small patch, flat-fill areas).

| Part | Hex |
| --- | --- |
| Mane, tail tuft, eyebrows | `#d6313b` |
| Fur | `#feb168` |
| Snout | `#fff4c5` |
| Nose | `#5b2d30` |
| Eyes, outline | `#030000` (eye highlight `#ffffff`) |
| Ears, outer | `#4ed8af` |
| Ears, inner | `#3fbf98` |
| Denim jacket | `#80adc7` |
| T-shirt | `#ffffff` |
| Jeans | `#344762` |
| Sneakers | `#d63139` (soles `#ffffff`) |
| Fatigues | `#6e7443` |
| Combat boots | `#181819` |
| Suit jacket | `#5c5c5b` |
| Suit trousers | `#7a7b7b` |

Known drift: on the eye-fixed images (`picks/pose-aim-blowpipe.png` and
`picks/fatigues-defend-standing.png`) the eyebrows are brighter than `#d6313b`.

## How it was made

- Model: Qwen-Image-Edit 2511 (fp8mixed) with the Lightning 4-step LoRA; 4 steps, euler/simple,
  cfg 1. Workflows `qwen-edit-2511.api.json` and `qwen-edit-2511-2img.api.json`.
- Batches in `studio/batches/`: `jah-master-1`, `jah-master-fix-1` (master and its eyes),
  `jah-sheet-1`, `jah-sheet-2` (poses and outfits), `jah-sheet-2-fatigues`,
  `jah-sheet-3-eyes`, `jah-sheet-3-fatigues` (fatigues and eye fixes), `jah-mascot-1`.
- What works: one image in, one small change per edit (a new pose, the eyes, the clothes, the mane
  in a bun), with the identity text from the batches appended to every prompt. For the fatigues:
  "Change only his clothes to ... Keep his pose, hands, any prop he holds, face, eyes ... exactly
  the same."
- What fails: a second full-body image of jah as image 2 (Qwen copies its pose and drops props),
  and the word "opponent" (it draws an intruder). Use "looks to the right" instead.

## Next

- What to make of this look (outfits, sheets, illustrations, every animation with its key
  poses): [animations.md](animations.md).
- The jah LoRA: done, jah-q1 step 3000 (session 2026-12-21 #1). In front and three-quarter poses
  he tends to look at the viewer even when told not to; accepted (Marco, 2026-12-21): steer with
  prompts, or pick the images that look away. No more LoRA training for jah (Marco, 2026-12-21,
  after the chapter 4 comparison): jah-q1 is the one we use.
- Sheets from the LoRA (2026-12-21): `keep/sheet-turn-<outfit>.png` (six), `sheet-faces.png`,
  `sheet-outfits-lora.png`, `sheet-poses-jeans.png`, `sheet-poses-gi.png`; picks in `lora-picks/`.
- Pixel sprites at 128 px with `pixelize.py`, then animation from first and last frames.
