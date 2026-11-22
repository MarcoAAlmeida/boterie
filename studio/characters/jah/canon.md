# @jah canon

Restarted 2026-11-22 (Marco): one reference only, older references dropped. The previous
canon (hero images, coral dreadlocks, keep/ folders used for LoRA v1/v2) is in git history
at commit 4af1170.

## Reference

keep/reference-anthro-sheet.png: a chibi pose and expression sheet, "very much what I had in mind".
- About 25 tiny copies of one upright anthro lion, each in a different pose or mood:
  standing, walking, back view, waving, jumping, lying down, laughing, holding a guitar.
- Super-deformed: about two heads tall, big mane and head, stubby body.
- Same design everywhere: big crimson-red fluffy mane, mint green inner ears, orange fur,
  denim jacket, white t-shirt, dark jeans, red sneakers, lion tail with tuft.
- Loose layout on white, plus palette swatches (colour dots, hexagons).
- For PixiJS: a library of states (idle, walk, jump, wave, laugh, sit, play), complementing
  the 4-direction walk grids of the rpgchara LoRA.

## Recipe that made it (batch studio/batches/jah-upright-1.json, model jah00, concept anthro-lion)

- NoobAI XL 1.0 (eps), CFG 5.5, euler_ancestral, 28 steps, 768x1280, batch 4,
  seed 903521649, image 1 of the batch. No LoRA (rpgchara and jah-v2 both at 0).
- Positive: masterpiece, best quality, newest, absurdres, highres, safe, rpgchara, transparent
  background, multiple views, chibi, reference sheet, jahlion, anthro, furry, male, lion, bipedal,
  coral dreadlocks with gold bands, thick dreadlocks, mint green inner ears, light orange fur,
  cream snout, dark red nose, white dot markings on forehead, lion tail, coral tail tuft,
  denim jacket, white t-shirt, dark jeans, sneakers, electric guitar on back, full body,
  standing, white background, simple background
- Negative: the batch file's (SFW generic negative without mammal/anthro/furry/feral, plus
  scarf, cannabis tags, feral, animal focus, quadruped).
- Note: the prompt asked for coral dreadlocks; the model drew a crimson fluffy mane. The
  reference, not the prompt, is canon.

## Rules that still hold

- A nod to the Lion of Judah: keep prompts and names respectful.
- Musician; may smoke a tobacco pipe, never cannabis.
- Prompt lessons: "cream snout", not "cream muzzle" (draws a muzzle cage). "music studio",
  not "recording studio".

## Open

- Mane: crimson fluffy (as in the reference) or back to coral dreadlocks?
- Re-create the layout with other poses and keep the design stable across sheets.
