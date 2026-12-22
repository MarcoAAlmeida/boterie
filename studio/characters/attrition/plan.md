# Attrition: character portraits, desert theater

Plan written 2026-12-22. The setting and cast are decided in jaime-games
(`refers_to/jaime-games/concepts/attrition/README.md`, "Setting: two nations,
three theaters"); that file is the source of truth for who the characters are.
This file is how we make their portraits.

## What we need

Portraits for Attrition's dialog system: head and shoulders, front or
three-quarter, on a plain background, cut out to transparent PNG.

| Priority | Characters |
| --- | --- |
| 1 | The fire-control officer, intelligence officer and drill instructor of both sides (6) |
| 2 | The quartermaster and barracks sergeant of both sides (4) |
| 3 | The two commanders (2) |

Each character gets five expressions: **neutral, talking (mouth open), pleased,
alarmed, grim**. Neutral and talking alternate as a simple mouth flap while a
line is shown.

## Where the files go

Each theater has its own two nations, so paths start with the theater.

| Stage | Where |
| --- | --- |
| Raw generations | `studio/outputs/attrition/<batch>/` (gitignored, as for every project) |
| Picked masters and expressions, full size | `studio/characters/attrition/desert/<side>/<role>/` (committed, like jah's `keep/`) |
| What the game gets: 512×512 WebP, transparent | `studio/characters/attrition/media/portraits/desert/<side>/<role>/<expression>.webp` (committed) |

`<side>` is `qasr` or `dunes`; `<role>` is `fire-control`, `intel`, `drill`,
`quartermaster`, `barracks` or `commander`; `<expression>` is `neutral`,
`talking`, `pleased`, `alarmed` or `grim`.

The `media/` folder mirrors what jaime-games serves. That repo keeps large
files out of git, in the R2 bucket `jaime-games-media`, served at
`/media/<game>/<version>/<path>` (its `AGENTS.md`, "Media in the bucket").
Delivering is one command in Marco's jaime-games clone, logged in to
Cloudflare, after adding `"media": "1"` to `games/attrition/game.json`:

    node scripts/media.ts attrition /c/Users/marco/pub/boterie/studio/characters/attrition/media

It uploads every file to `attrition/1/...` and writes
`games/attrition/media.json`; commit that and `game.json`. The game then loads
`import.meta.env.MEDIA + 'portraits/desert/qasr/intel/talking.webp'`. A
version never changes once uploaded: a new batch of portraits raises
`media` to `"2"` and uploads again.

## Rules for this cast

- **Invented nations.** Nothing may copy a real flag, emblem, insignia or
  uniform. Insignia stay plain shapes; the emblems are drawn as SVG in
  jaime-games, not generated.
- **No balaclavas, no covered faces, no religious dress** as a side's marker.
  The sides are told apart by uniform colour and cut. Head-wear is berets,
  caps, helmets or bare heads.
- **Both sides equally human.** Faces are varied in age, build and gender on
  both sides; neither side is drawn as villains.
- **References are references only.** The stock avatar sets Marco shared
  (Dreamstime, Shutterstock, watermarked) set the mood: flat vector, big
  readable faces, simple shapes. Never use them as an input image, or in a
  dataset.
- SFW, from `studio/profiles/sfw.md`, as always. No weapons pointed at the
  viewer, no blood.

## The look (to confirm in step 1)

- Flat vector illustration, simple shapes, soft two-tone shading, a thin dark
  outline, big readable faces with small expressive eyes and brows.
- Head and shoulders, centred, a plain light background (cuts out cleanly
  with `cutout.py`).
- **Emirate of Qasr:** pale sand camouflage, teal beret or cap, small gold
  insignia; a tablet, headset or sunglasses where it suits.
- **Republic of the Dunes:** worn olive drab, a rust-red neck scarf or
  armband, patched kit; pencils, binoculars, a megaphone where it suits.

Whether the outline is thin and dark, or black and bold like jah's, is decided
in step 1 by comparing both.

## Steps

The same method that made jah: one master per character, then one small
change per edit (`studio/characters/jah/canon.md`, "How it was made").

1. **Style test** (one short session). Qwen-Image 2512, text to image, no
   LoRA. A generic soldier of each side, in three or four style variants
   (outline thin or bold, shading flat or two-tone). Contact sheet; Marco
   picks the style. Its prompt text becomes the style block appended to
   every later prompt.
2. **Masters.** Per character, about eight images from the role's
   description in the concept plus the style block. Marco picks one;
   eyes, insignia or kit drift are fixed with single edits
   (Qwen-Image-Edit 2511, `qwen-edit-2511.api.json`). Priority 1 first.
3. **Expressions.** Four edits from each master, one change each:
   "Change only his/her expression to <x>. Keep the face, head-wear,
   uniform, insignia, lighting and framing exactly the same."
4. **Cut out and size.** `cutout.py` to transparent PNG, then 512×512 WebP.
   One sheet per side with `compose-sheet.py` to check that the cast holds
   together.
5. **Canon.** One `canon.md` per side here (`qasr/`, `dunes/`), as for jah:
   the master, the look of each character, palette, what worked and failed.
6. **Deliver.** Export the WebPs into `media/` and run the upload command
   above. Until then the game uses placeholders at the same paths.

No LoRA at first: masters and edits are enough for portraits. A style LoRA
becomes worth it only if the story needs full bodies or many scenes.

## Batches

- `studio/batches/attrition-style-1.json`: step 1.
- `studio/batches/attrition-masters-1.json`: step 2, priority 1.
- `studio/batches/attrition-expr-1.json`: step 3, priority 1.

Run them with `studio/scripts/bulk.py`, as usual.

## Cost

The Lightning 4-step workflows take seconds per image. Step 1 plus
priority 1 (about 50 masters, 24 expressions, the fixes) fits in one A40 session of about
2 hours, about USD 1.20. Priorities 2 and 3 add about another hour. The studio
balance was about USD 14 on 2026-12-21. The money rules in `AGENTS.md` apply
unchanged: summary and Marco's yes before any pod, watchdog armed, harvest,
terminate.
