# jah-v3 LoRA plan, poses and the band (2026-11-22)

## Method: bootstrap, not IP-Adapter

History: IP-Adapter on NoobAI was weak (session 5, 0 kept). A LoRA from two images already gave a
consistent jah (session 6). So:

1. v3a (bootstrap):
   - the reference crops (outputs/jah-crops), only on-model ones;
   - enlarged and cleaned with img2img on the pod (low denoise, "mint green inner ears" in the
     prompt), then mirrored;
   - captions: trigger "jahlion" plus pose, view and expression only (never his looks).
2. Generate the 27 poses below with v3a, 4-8 images each. Marco picks the on-model ones.
3. v3 (final): trained on the picks (about 40-60 images after mirroring). Same trainer and
   settings as v2 (sd-scripts, rank 16, alpha 8, AdamW8bit), unless the results say otherwise.

Dataset rules:
- one jah per image, full body, plain white background, about 1024 px;
- every image on-model: mint inner ears, crimson mane with a chest bib, light-blue denim jacket,
  red sneakers. Whatever is off gets learned.

Trigger word: "jahlion" (Marco, 2026-11-22). Old LoRAs are not loaded, so there is no clash.

## Poses (all kept, Marco 2026-11-22)

A. Turnaround
1. Front, standing, arms relaxed
2. Three-quarter front, left and right
3. Side profile, left and right
4. Back
5. Three-quarter back

B. Game actions (animation keys later)
6. Idle, hands in jacket pockets (signature pose)
7. Run, mid-stride, side view: contact and passing poses
8. Dash, low and leaning forward, mane streaming back (crop 14)
9. Jump: takeoff crouch, rising (arms up), top of the jump, falling, landing (knees bent)
10. Walk, side view

C. Musician
11. Playing acoustic guitar, standing
12. Singing into a microphone
13. Guitar on his back, waving
14. Sitting on a stool, strumming
15. Bowing to an audience

D. Expressions (head and shoulders)
16. Big grin
17. Laughing, eyes closed
18. Wink
19. Smirk
20. Surprised
21. Sleepy or eyes closed
22. Annoyed or pouting
23. Singing, mouth open

E. Extras (stickers, sheet)
24. Thumbs up
25. Pointing at the viewer
26. Sitting cross-legged
27. Lying down, relaxed

## The band (for later)

Loose inspiration: 70s animal puppet bands (Banana Splits, Animal Kwackers). The 70s look is not
required.
- Rule: each member gets a different animal, an instrument, a clear silhouette and one main colour
  that doesn't clash with jah's crimson and orange (teal, purple, yellow, green). It has to read at
  64 px.
- Lineup idea (not decided):
  - jah (lion, guitar and vocals);
  - a big round animal on bass (hippo or bear, purple or blue);
  - a small fast drummer (monkey or rabbit, yellow or brown);
  - a bird on keys (toucan or parrot, teal and green);
  - optional: a live coder playing Strudel on a laptop (owl or tortoise), a nod to jaime.stream.
- Order: jah first; each member then follows the same recipe.

## Several characters in one image

- Game: no issue. Each character is its own sprite; PixiJS composes them.
- Illustrations: stacking several character LoRAs makes them bleed into each other. Options:
  - composite the characters, then a light harmonizing pass;
  - inpaint each figure with only its own LoRA;
  - regional LoRAs (ComfyUI hooks plus masks; check the current nodes first);
  - when the band is complete, one "troupe" LoRA trained on all members together, with one trigger
    word each, plus some group images. This is the standard fix for a recurring cast.
