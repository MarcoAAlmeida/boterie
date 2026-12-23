# SFW profiles

Every prompt starts from the right block below. Keep the rating tags in the
positive and the rating exclusions in the negative. Never remove them.

## NoobAI XL (eps and v-pred) and Illustrious XL

Source: the NoobAI model cards (prefix and negative used as-is). Illustrious
has no published prompt guidance; NoobAI is trained on top of it, so we use
the same tags.

Positive prefix:

```
masterpiece, best quality, newest, absurdres, highres, safe,
```

Negative (generic):

```
nsfw, worst quality, old, early, low quality, lowres, signature, username, logo, bad hands, mutated hands, mammal, anthro, furry, ambiguous form, feral, semi-anthro
```

Negative for @jah (a lion: drop mammal, anthro, furry, feral; nothing else):

```
nsfw, worst quality, old, early, low quality, lowres, signature, username, logo, bad hands, mutated hands, ambiguous form, semi-anthro
```

## Pony Diffusion V6 XL

Source: the Civitai model page. Clip skip 2 is required (CLIP Set Last Layer = -2).

Positive prefix:

```
score_9, score_8_up, score_7_up, score_6_up, score_5_up, score_4_up, rating_safe,
```

Negative:

```
rating_questionable, rating_explicit, nsfw
```

For @jah, the Pony page suggests `source_furry` or `source_anime` to steer
style. Try them as a variation, not as a default.

## SDXL 1.0 base

Source: none; the base model has no rating tags (it was not trained on Danbooru), so the
safety lives in the wording and the negative. Added 2026-12-05 for Dead Air.

Positive prefix:

```
a tasteful, fully clothed, family-friendly illustration,
```

Negative:

```
nsfw, nudity, naked, cleavage, large breasts, lingerie, suggestive, gore, blood, anime, manga, cartoon, cel shading, chibi, 3d render, photograph, text, watermark, signature, logo, blurry, deformed, bad hands
```

## Qwen-Image 2512 (text to image)

Source: none; Qwen-Image has no rating tags, so as for SDXL base the safety
lives in the wording and the negative (CFG 4 reads the negative). Added
2026-12-22 for Attrition; earlier jah batches left both empty.

Positive prefix:

```
A tasteful, fully clothed, family-friendly illustration.
```

Negative:

```
nsfw, nudity, gore, blood, injury, weapon pointed at the viewer, photo, photorealistic, 3d render, text, letters, watermark, signature, logo
```
