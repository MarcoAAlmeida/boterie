# @jah canon (draft)

Decisions so far. The full recipe (prompt, settings, LoRA) lands here once tested.

- Hero: hero/hero-anime-acoustic-guitar-4.png (batch jah-rasta-1, style "anime", seed 677610115, 4th image of the batch)
- Weak alternatives, for hints only: hero/alt2-anime-pipe-studio-13.png (closest), hero/alt1-anime-bass-5.png
- Model: NoobAI XL 1.0 (eps), CFG 5.5, euler_ancestral, 28 steps, 832x1216
- Body: cute chibi lion, round plush body, an animal (not anthro, not lion-boy)
- Mane: thick rope dreadlocks, coral with gold bands. Coral is canon (Marco, 2026-11-18); the hero's navy
  underside is not. Navy, brown, teal manes are off-model: don't keep or train on them.
- Face: two white forehead dots (hikimayu), mint green inner ears, cream muzzle, dark red nose
- Details: light orange fur, coral tail tuft, dark red paw pads
- Style: thick black outlines, flat cel shading, simple gradient backgrounds
- No cap, no red/gold/green (Marco, 2026-11-17)
- Musician: guitar, bass, drums, keys, turntables, singing; may smoke a tobacco pipe, never cannabis

## Prompt (from session 2026-11-17 #1)

- Base: the "strict" style in studio/batches/jah-hero-1.json. It keeps the type (chibi, coral/orange, mint ears, forehead dots, outlines) but not the exact lion.
- Rejected: "medium" (short prompt): "dark navy" spread to the whole body, many black lions. Keep every color tag tied to a body part and keep "light orange fur".
- Use "music studio", not "recording studio" (draws a camera "REC" frame).

## Goal: PixiJS sprite sheet (Marco, 2026-11-17)

A sprite sheet good enough for PixiJS: one atlas PNG + JSON (frames, plus
"animations" lists for AnimatedSprite). Needs, beyond a good LoRA:
- same scale, framing and light in every frame; transparent background
- a fixed frame size and anchor (feet on the same line)
- for animation: frame-to-frame consistency, the hardest part for diffusion
Likely path: LoRA (identity) + pose guidance (ControlNet, e.g. Laxhar/noob_openpose)
+ background removal + a packer script that writes PixiJS JSON.
Start with static sprites (poses, expressions, instruments), then short loops.

## LoRA v1 (session 2026-11-17 #3)

- Chosen: epoch 9 at strength 1.0 (Marco). File jah-v1-000009.safetensors (228 MB, not in git:
  studio/outputs/lora-v1/, checksums in SHA256SUMS there). Trigger word: jahlion.
- Prompt: SFW prefix + "jahlion, lion, chibi, " + scene; negative as in batches/jah-lora-v1-test.json.
- Kept: keep/lora-v1-e09-s100/ (16 images) and keep/lora-v1-e09-s80/ (2), first material for LoRA v2.
