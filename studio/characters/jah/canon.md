# @jah canon

Set by Marco on 2026-11-22: the reference sheet below is the only canon. Everything older
(hero images, coral dreadlocks, four-legged chibi lion, keep/ folders used for LoRA v1/v2) is
dropped; it lives in git history at commit 4af1170.

## Reference

keep/reference-anthro-sheet.png (batch jah-upright-1, model jah00, concept anthro-lion, image 1).

## Look (read from the reference)

- Body: upright (bipedal) anthro lion, super-deformed chibi, about two heads tall in most
  poses; big head and mane, stubby body, small hands often in pockets.
- Mane: huge, fluffy, spiky, crimson red (raspberry red); frames the whole face and runs down
  into a pointed bib on the chest. A lighter streak on top of the head.
- Face: orange fur, cream snout, small dark nose, brown-red eyes, mint green inner ears.
  Expressive: grin, laugh, wink, smirk, eyes closed.
- Tail: long, orange, with a crimson tuft, often curled.
- Outfit: light-blue denim jacket (sleeves rolled), white t-shirt, dark navy jeans, red
  sneakers with white soles. Acoustic guitar (brown) when playing.
- Style: soft flat colours, thin dark outlines, light cel shading, white background.
- Palette (from the sheet's swatches): crimson, orange, peach, cream yellow, dark maroon.
- Layout: a pose and expression sheet. About 25 small copies of him, each doing something
  different: front, back, standing, walking, waving, jumping, lying down, laughing, playing
  guitar. For PixiJS this is the library of states (idle, walk, jump, wave, laugh, sit, play).

## Recipe that made it (studio/batches/jah-upright-1.json)

- NoobAI XL 1.0 (eps), CFG 5.5, euler_ancestral, 28 steps, 768x1280, batch 4,
  seed 903521649, image 1 of the batch. No LoRA.
- The prompt still says "coral dreadlocks with gold bands" and "white dot markings on forehead",
  but the model drew neither. When prompting for the canon look, describe the reference
  (crimson fluffy mane) instead; next batch to test that.
- Negative: SFW generic negative without mammal, anthro, furry, feral (he is a lion), plus
  scarf, cannabis tags, feral, animal focus, quadruped.

## LoRAs

- jah-v1 and jah-v2: outdated (trained on the old coral-dreadlock, four-legged look). Don't use.
- rpgchara (Civitai 1579416): sprite grid format; may combine with the canon look later.

## Rules that still hold

- A nod to the Lion of Judah: keep prompts and names respectful.
- Musician; may smoke a tobacco pipe, never cannabis.
- Prompt lessons: "cream snout", not "cream muzzle" (draws a muzzle cage). "music studio",
  not "recording studio".
