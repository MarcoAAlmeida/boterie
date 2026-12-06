# The Last Fare: sound brief

Started 2026-12-06 (forked session; the visual work happens in the other terminal).

## Direction
- Noir jazz, sparse and late at night. Main reference (listen only, never sampled or trained on):
  Miles Davis, "Générique", *Ascenseur pour l'échafaud* (1958). A lonely trumpet with long notes
  and silences, a lot of reverb, a slow upright bass, sparse piano, brushes, minor key, improvised feel.
- Ideas taken from noir scores:
  - one recurring theme for Dalva (Laura), on a lonely trumpet;
  - a short motif for the black car (The Killers);
  - one odd instrument for the suitcase, the theremin (The Third Man, Kiss Me Deadly);
  - the cab radio as a music source inside the story (Touch of Evil).
- Ambience and effects: Freesound CC0 recordings. The suitcase hum is made in code (Web Audio).
- Player: ink tags `# amb:`, `# sfx:`, `# music:`, with captions while a file is missing.

## Creative Commons candidates (Free Music Archive, checked 2026-12-06)

FMA shows an "AI generated?" field on each track page. Training data must be human-made and
licensed for derivatives and commercial use (CC BY or CC0).

| Track | Artist | Licence | AI generated | Use |
| --- | --- | --- | --- | --- |
| Film Noir Mobster | Geoff Harvey (Purple Planet Music) | CC BY 4.0 | No | Marco's closest match (2026-12-06); training candidate |
| Late Night Jazz Freestyle | Kirk Osamayo | CC BY 4.0 | No | listen; training candidate |
| Film Noir (album: LA, Tired of Being Your Secret, ...) | Julian Winter | CC BY-NC-ND 4.0 | No | listen only (no derivatives, no commercial use) |
| Sunset Boulevard (album) | Studio Noir | CC BY-NC-ND 3.0 | No | listen only |
| Muted Trumpet Rainy Night Dark Ballad, Jazz Noir Detective Theme, Muted Trumpet Midnight Club in Free Time | Alex Morgan | CC BY 4.0 | Yes | avoid for training (another model's output) |

## Generation test (proposed)
- ACE-Step 1.5 Base (Comfy-Org repack, Apache-2.0 tag on the repo): `acestep_v1.5_base.safetensors`
  (4.79 GB), text encoders `qwen_0.6b_ace15` (1.19 GB) and `qwen_1.7b_ace15` (3.71 GB), VAE
  `ace_1.5_vae` (0.34 GB).
- LoRA: "1951-1964 Ace Step 1.5 Base LoRA" (Civitai model 2585761, v0.2, 80 MB, trigger `19511964`;
  selling and derivatives allowed).
- Cues to try, instrumental: title theme, roadblock tension, bridge at dawn (solo trumpet),
  piano trio for the hotel.

## Test 1 (2026-12-06)
- `studio/outputs/last-fare-music-1/index.html`: 4 cues x (no LoRA, LoRA 1.0) x 2 seeds, 60 s each,
  ACE-Step 1.5 Base, 50 steps, CFG 6, shift 3. 16 clips in 213 s on an A40.
- Batch: `studio/batches/last-fare-music-1.json`; runner: `studio/scripts/audio_batch.py`.
