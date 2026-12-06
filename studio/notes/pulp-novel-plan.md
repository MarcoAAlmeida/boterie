# Pulp novel: "Dead Air" (working title)

Started 2026-12-05. A playable crime-noir novel for jaime.stream: the player makes choices,
painted pulp-cover cutscenes, short video clips at key moments.

## Decided

- Heroine: original character. Brunette, red lips, yellow fedora and yellow trench coat (homage
  to a friend who loves that look). Subtle, not sexualized. No Dick Tracy names, villains or art.
- Genre: crime noir. Violence off screen. SFW profile on every prompt.
- Story: "Dead Air". A voice on the radio announces a murder at midnight, and it happens the next
  day. Three nights, three hours per night, each lead costs an hour; the third broadcast is the
  finale.
- Setting: São Paulo, 1954 (IV Centenário year). Real places and radio stations as scenery only;
  characters, crimes and the pirate station are invented. No real historical figures in the plot.
- Heroine: Odete, alone in the world (no family among the suspects).
- The midnight voice: Lauro Vidal, a fallen radio-soap star who knows everyone's secrets. He
  announces; someone else kills so the secret stays buried.
- Month: July 1954, unusually cold winter: garoa and fog.
- Heroine's job: radio reporter (writes for a rival station's news show). No authority, all access.
- Tone: inspired by Nelson Rodrigues archetypes (hypocrisy, family secrets, scandal, sensational
  press). Archetypes only, none of his named characters or plots; scandal implied, never shown.
- Language: Portuguese first, English translation later (hub already has `i18n/`).
- Part of jaime.stream (Marco's call).

## Pipeline (proposed)

- Story: ink (inkjs), tags `# cutscene: <id>` and `# video: <id>` drive the player.
- Player: PixiJS, full-screen cutscene + text box + choices.
- Cutscenes: Illustrious + pulp LoRA (candidates: Pulp Cover Art, Civitai 245862; Arcana Press,
  Civitai 2701936). Not yet approved for download.
- Heroine consistency: reference sheet, then a small character LoRA.
- Clips: MiniMax H3 first+last frame, as in `storyboard-kong-1.md`.

## Style tests (2026-12-05)

- Run 1 (`outputs/dead-air-chars-1`, `dead-air-scenes-1`): Illustrious v2.0 with Pulp Cover Art
  and Arcana Press. Too anime: Illustrious overrides the LoRA (no visible change from Pulp Cover
  Art); Arcana gives a comic-book look. Rejected.
- Run 2 (`outputs/dead-air-chars-2`, `dead-air-scenes-2`): SDXL 1.0 base, plain-sentence prompts,
  SFW profile "SDXL 1.0 base", dpmpp_2m karras, CFG 7, 30 steps. Real painted pulp look. Pulp
  Cover Art at 0.8 or 1.0 (no clear difference) keeps the yellow hat and coat more consistent.
  Candidate recipe: SDXL base + Pulp Cover Art 0.8 (not yet confirmed by Marco).
- Prompt fixes needed: the hat on the sidewalk becomes a walking man; the auditorium fills with
  people; radios turn into TVs; the city reads as New York (add São Paulo cues); some images get
  a canvas border (add "border, frame" to the negative).
- Next: Marco picks favourite Odetes (seed of a reference sheet, then an Odete LoRA); batch for
  Dona Zilá, Bráulio, Paiva, São Paulo landmarks and the fixed scenes.
- Both pods terminated 2026-12-05; session record and cost still to write (billing page).

## Open

- Cast beyond Night 1 (`storyboard-dead-air-1.md`).
- @jah cameo or not.
- First milestone: Night 1 only (~10 min) or all three nights.
