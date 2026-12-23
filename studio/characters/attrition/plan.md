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

## The look (chosen 2026-12-22)

Marco picked **A2, the Spanish Comic LoRA**, after two style tests (see
`studio/sessions/2026-12-22-1.md`): a broad, rubbery humour-comic caricature
with big noses, goofy eyes and a bold black outline. It suits "both casts
equally human and equally absurd". The flat-vector styles without a LoRA were
rejected as too generic and not cartoonish enough.

- **Model:** Qwen-Image 2512 fp8, text to image, workflow
  `studio/workflows/qwen-image-2512-lora.api.json`, 1024×1024, 25 steps,
  euler/simple, CFG 4.
- **LoRA:** `QComic-01_000008000.safetensors` (Civitai model 2335029, version
  2626614, `lora:spanishcomic` in `studio/models.md`), strength 1.0. The
  Civitai licence allows using and selling the images; it copies no named
  artist.
- **Style block** (after the SFW prefix, before the character):

      A humorous Spanish comic illustration.

- **Character wording:** "A cartoon caricature of <name>, <role> of an
  invented, <wealthy|poor> desert nation: <age, face, expression>. <side kit>.
  Head and shoulders, centred, plain very light background."
- **Side kit:**
  - Emirate of Qasr: "Crisp pale-sand camouflage uniform, a teal beret, one
    small plain gold diamond-shaped badge".
  - Republic of the Dunes: "Worn, patched olive drab uniform, a rust-red scarf
    knotted at the neck, a plain off-white armband".
- **Negative:** the Qwen-Image SFW block from `studio/profiles/sfw.md`, plus
  "speech bubble, flag, balaclava, face mask, covered face, veil, turban,
  religious clothing, prayer beads, pencil, pen, object behind the ear,
  weapon, headscarf, hijab". No pencils at all: the model sticks them into
  heads or puts one behind each ear.
- **Props:** keep them worn (cap, whistle, spade, pocket items), not held,
  except where they define the character (Yusuf's tablet).
- **Cutscenes** work in the same look: wide 1344×768 with the same LoRA and
  style block (`studio/batches/attrition-scenes-1.json`). Picked tests are in
  `desert/scenes/`.

### Masters picked (all twelve, 2026-12-23)

All from `attrition-masters-1`, A2, image #4 of each character, saved as
`desert/<side>/<role>/master.png`:

| Side | Role | Character | Fix before expressions |
| --- | --- | --- | --- |
| Qasr | fire-control | Lt. Yusuf | none |
| Dunes | fire-control | Old Rashid | none |
| Qasr | intel | Maj. Leila | none |
| Dunes | intel | Comrade Samira | none |
| Qasr | drill | Sgt. Maj. Karim | the camouflage fix changed his face (rejected); his neutral was edited from his talking pick (expr-3, moustache came out fuller) |
| Qasr | quartermaster | Mr. Adel | none |
| Dunes | quartermaster | Auntie Noor | none |
| Qasr | barracks | Sgt. Tariq | `master-alt.png` kept too |
| Dunes | barracks | Sgt. Bilal | none |
| Qasr | commander | Prince-General Mansour | none |
| Dunes | commander | Chairman Zayd | master is mid-shout: his neutral is a calm edit (expr-4) |
| Dunes | drill | Sgt. Hamza | none |

Backgrounds vary between white and cream; `cutout.py` removes both.

## Steps

The same method that made jah: one master per character, then one small
change per edit (`studio/characters/jah/canon.md`, "How it was made").

1. **Style test** (done 2026-12-22: no LoRA rejected, then twelve Civitai LoRAs; A2 chosen). Qwen-Image 2512, text to image, no
   LoRA. A generic soldier of each side, in three or four style variants
   (outline thin or bold, shading flat or two-tone). Contact sheet; Marco
   picks the style. Its prompt text becomes the style block appended to
   every later prompt.
2. **Masters** (priority 1 done 2026-12-22, four images per character). Per character, about eight images from the role's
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

The plan started without a LoRA; the test showed Qwen-Image alone too generic,
so a Civitai style LoRA (A2) carries the look. Characters still come from one
master each plus edits: the LoRA fixes the style, not the faces.

## Batches

- `studio/batches/attrition-style-1.json`, `attrition-style-2q/2r/2s/2x.json`: step 1.
- `studio/batches/attrition-masters-1.json`: step 2, priority 1 (A2 and B1).
- `studio/batches/attrition-scenes-1.json`: cutscene test.
- `studio/batches/attrition-expr-1.json`: step 3, priority 1.
- `studio/batches/attrition-masters-2.json`: step 2, the other six (A2 only).
- `studio/batches/attrition-expr-2.json`, `attrition-expr-3.json`: Karim's neutral (first try rejected, second used).
- `studio/batches/attrition-expr-4.json`: step 3, the other six, plus Zayd's neutral.

Run them with `studio/scripts/bulk.py`, as usual.

## Cost

Text to image with a LoRA runs 25 steps: about 40 s per 1024² image on an
A40, about 25 s on an L40S. The editor (Lightning, 4 steps) takes seconds per
image. The three pods of 2026-12-22 (style tests, masters, cutscenes) cost
about USD 1.37 by the balance. The money rules in `AGENTS.md` apply
unchanged: summary and Marco's yes before any pod, watchdog armed, harvest,
terminate.
