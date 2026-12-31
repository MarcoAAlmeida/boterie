# Models

Checked on 2026-11-16 against the Hugging Face API and the Civitai API.
Sizes are exact bytes; `fetch-models.sh` checks them after each download.
All three are SDXL-based checkpoints and go in `ComfyUI/models/checkpoints/`.

| Key | File | Source | Bytes | Token |
| --- | --- | --- | --- | --- |
| illustrious | Illustrious-XL-v2.0.safetensors | https://huggingface.co/OnomaAIResearch/Illustrious-XL-v2.0/resolve/main/Illustrious-XL-v2.0.safetensors | 6938040674 | none (not gated) |
| noobai | NoobAI-XL-v1.0.safetensors | https://huggingface.co/Laxhar/noobai-XL-1.0/resolve/main/NoobAI-XL-v1.0.safetensors | 6938040416 | none (not gated) |
| noobai-vpred | NoobAI-XL-Vpred-v1.0.safetensors | https://huggingface.co/Laxhar/noobai-XL-Vpred-1.0/resolve/main/NoobAI-XL-Vpred-v1.0.safetensors | 7105350110 | none (not gated) |
| sdxl-base | sd_xl_base_1.0.safetensors | https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors | 6938078334 | none (not gated; OpenRAIL++). Approved 2026-12-05 for Dead Air: painted, non-anime base for Pulp Cover Art |
| pony | ponyDiffusionV6XL.safetensors (Civitai name: v6.safetensors) | https://civitai.com/api/download/models/290640?type=Model&format=SafeTensor | 6938041050 | CIVITAI_TOKEN |

Pony is Civitai model 257749, version 290640 "V6 (start with this one)",
pruned fp16. It is renamed on download because `v6.safetensors` says nothing in
the ComfyUI checkpoint list. The Civitai API reports its size in KB
(6775430.712890625 KB), so the byte count above is computed from that.

## Recommended settings (from the model cards)

### Illustrious XL v2.0 (the "STABLE" upload)
- The card gives no sampler or prompt guidance. Use the AGENTS.md starting
  settings: euler_ancestral, 25–30 steps, CFG 5–7, 1024×1024 or 832×1216.
- It is Danbooru-tagged, and NoobAI is trained on top of it, so we borrow
  NoobAI's quality and rating tags. Not confirmed by the card.

### NoobAI XL 1.0 (eps-prediction, the default)
- CFG 5–6, 25–30 steps, Euler a.
- Resolution around 1 MP: 768×1344, 832×1216 (best), 896×1152, 1024×1024,
  1152×896, 1216×832, 1344×768.
- Tag order: `<1girl/1boy/1other>, <character>, <series>, <artists>, <special tags>, <general tags>`.

### NoobAI XL V-Pred 1.0 (optional)
- v-prediction model. CFG 4–5, 28–35 steps, sampler **Euler** (not ancestral).
  The card warns that other samplers don't work properly.
- AGENTS.md says "about 3.5" CFG; the card says 4–5. Start at 4.
- In ComfyUI it needs a ModelSamplingDiscrete node (v_prediction, zsnr) in
  front of the KSampler. We'll set that up when we get to it.

### Pony Diffusion V6 XL
- **Clip skip 2 is required**: in ComfyUI, add a "CLIP Set Last Layer" node set
  to -2. Without it you get "low quality blobs" (card's words).
- Euler a, 25 steps, 1024 px.
- Quality prefix: `score_9, score_8_up, score_7_up, score_6_up, score_5_up, score_4_up`.
- Rating tags: `rating_safe`, `rating_questionable`, `rating_explicit`.
- Source tags: `source_anime`, `source_cartoon`, `source_furry`, `source_pony`.
- Designed to need little or no negative prompt. Sometimes adds fake
  signatures.

## Disk

About 7 GB each, so all four come to about 28 GB. The ComfyUI template has a
50 GB volume at `/workspace` and a 150 GB container disk.

## IP-Adapter (approved 2026-11-17 for the session-5 trial)

Installed by `scripts/setup-ipadapter.sh`.

| What | File | Source | Size | Folder |
| --- | --- | --- | --- | --- |
| Custom node | ComfyUI_IPAdapter_plus @ a0f451a5113cf9becb0847b92884cb10cbdec0ef | https://github.com/cubiq/ComfyUI_IPAdapter_plus (maintenance-only since 2025-04-14) | | custom_nodes/ |
| Adapter | ip-adapter-plus_sdxl_vit-h.safetensors | https://huggingface.co/h94/IP-Adapter/resolve/main/sdxl_models/ip-adapter-plus_sdxl_vit-h.safetensors (Apache-2.0) | 848 MB | models/ipadapter/ |
| Image encoder | CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors (renamed from model.safetensors) | https://huggingface.co/h94/IP-Adapter/resolve/main/models/image_encoder/model.safetensors | 2.53 GB | models/clip_vision/ |

Trained on base SDXL, not NoobAI: it works on SDXL derivatives but may hold the anime style less well. No NoobAI-specific IP-Adapter found (checked huggingface.co/Laxhar, 2026-11-17).

## Third-party LoRAs (Civitai)

Downloaded with `bash fetch-models.sh lora:<key>` into `ComfyUI/models/loras/`.
Each needs Marco's yes before it is added here.

| Key | File | Civitai | Base | Bytes | Trigger | License |
| --- | --- | --- | --- | --- | --- | --- |
| lora:rpgchara | rpgchara_v1.safetensors | model 1397312, version 1579416 "Illustrious v0.1" | Illustrious | 228466106 | `rpgchara, transparent background, multiple views, chibi, reference sheet,` | rent only, no selling images; learning use. Approved 2026-11-21 |
| lora:pulpcover | Pulp_Cover_Art.safetensors | model 245862, version 277353 "Pulp Cover Art" | SDXL 1.0 | 228625340 | `pulp cover art` | images, rent, sell all allowed. Approved 2026-12-05 (Dead Air) |
| lora:arcanapress | Arcana_Press_V2.safetensors | model 2701936, version 3088909 "Illustrious V.2" | Illustrious | 456500740 | `arcanapress` | images allowed, rent on Civitai only. Approved 2026-12-05 (Dead Air) |
| lora:vectorxl | Vector_illustration_XL.safetensors | model 60132, version 1219697 "SDXL" | SDXL 1.0 | 228455860 | `color icon` | images, rent allowed. Approved 2026-12-22 (Attrition style test) |
| lora:comicrealism | ComicRealism01a_CE_QWEN_AIT3k.safetensors | model 1812625, version 2236787 "V01a - Qwen" | Qwen-Image | 295146208 | none | images, rent on Civitai. Approved 2026-12-22 (Attrition style test) |
| lora:tintinqwen | tintin_style_qwen_v2.safetensors | model 984632, version 2596531 "Qwen v2.0" | Qwen-Image | 295147584 | `comic style` | images, rent allowed. Approved 2026-12-22 (Attrition style test); imitates Hergé, test only |
| lora:tuniquesqwen | tuniques_bleues_qwen2512_v1.safetensors | model 930835, version 2682434 "Qwen2512 v1" | Qwen-Image | 295147584 | `comic style image` | Approved 2026-12-22 (Attrition style test); imitates Lambil (Les Tuniques Bleues), test only |
| lora:spanishcomic | QComic-01_000008000.safetensors | model 2335029, version 2626614 "v1.0" | Qwen-Image | 295146168 | none | Approved 2026-12-22 (Attrition style test) |
| lora:italiancartoon | QItalian.safetensors | model 2342658, version 2635076 "v1.0" | Qwen-Image | 295146168 | none ("In the cartoon style.") | Approved 2026-12-22 (Attrition style test); imitates one Italian TV cartoon, test only |
| lora:amcartoon | fantasy_american_cartoon_qwen.safetensors | model 1679852, version 2202339 "Qwen" | Qwen-Image | 295146232 | `image screencap in American Fantasy Cartoon style` | Approved 2026-12-22 (Attrition style test); trained on synthetic images only |
| lora:psionix | psionix_qwen2512.safetensors | model 2521955, version 2834496 "v1.0 Qwen 2512" | Qwen-Image | 295146168 | none | Approved 2026-12-22 (Attrition style test) |
| lora:amvector | ila-9-11100.safetensors | model 207068, version 2134606 "v1.0 Qwen_image" | Qwen-Image | 377616752 | none | Approved 2026-12-22 (Attrition style test) |
| lora:toonforge | qwen_image_2512_toonforge_fixed.safetensors | model 2323722, version 2614061 "v1.0" | Qwen-Image | 71492240 | `american style cartoon` | Approved 2026-12-22 (Attrition style test) |
| lora:graphicportrait | Graphic_Portrait.safetensors | model 170039, version 191091 "SDXL v1.0" | SDXL 1.0 | 340776924 | `pop art, drawing` | Approved 2026-12-22 (Attrition style test) |
| lora:vectorcartoon | vector_cartoon_illustration_xl.safetensors | model 278230, version 313440 "v1.0" | SDXL 1.0 | 456501252 | `Vector Cartoon Illustration` | Approved 2026-12-22 (Attrition style test) |
| lora:pulpillustration | pulp-illustration_krea2.safetensors | model 3004319, version 3408464 | Krea 2 | 228588968 | `pulp illustration, oil painting, ...` (its "sexy, wicked" left out) | Approved 2026-12-26 (Estela Vidal). SHA256 DEDD17A10B34D69F99F0240D8A2983241F419775DF9D5F34588AC45F1E1C079B |
| lora:retropulp | retropulp.safetensors | model 2958510, version 3388761 "Pulp v1.0" | Krea 2 | 228588968 | none; samples use strength 0.5-0.7 | Approved 2026-12-26, but not downloaded: paid early access (403). SHA256 405FBA1C28E61F224299C5E0844515AEF00EFBD19CC801927D06F7F894739186 |
| lora:baumhofer | Walter_BAUMHOFER_krea2_3279644_epoch_20.safetensors | model 2903269, version 3283052 | Krea 2 | 228588904 | `Walter Baumhofer style` | Approved 2026-12-26 (Estela Vidal). SHA256 6C5677F25DD389C00E087742DD74EDE40EF60BAAB868C8BE09FBE9E298CED5F3 |

- rpgchara: RPG Maker sprite sheets (3x4 grid: directions x 3 walk frames).
  Creator recommends 768x1280. SHA256 4AED8BF2CA7819DC1DABA5B072F52B72FEA35AFBE131D4C0E199D7D5254B3FEF.
- pulpcover: trained on original 1930–1960 pulp cover paintings; author suggests strength ~0.8.
  Base SDXL, not Illustrious: loads on Illustrious but may come out weaker.
  SHA256 C78DD2F6134B159E1239F8B4C3D5414EE01778F086F3D001314F68DD863A902A.
- arcanapress: vintage pulp horror / mid-century print style. Other versions exist for Anima and
  Krea 2; we use the Illustrious one. SHA256 8466CE670039FC5A28FA84478EAF7BA30F1F8E2B15BDB19008EF2A92F8A70A56.
- vectorxl: icon-like flat vector; author suggests strength 0.65-0.9. SHA256 B0024AB16D212BB1F08CCBC3B25CBE781E3AEF8B00F91526778CA1B1A2C61480.
- comicrealism: inked comic-book look for Qwen-Image. SHA256 9E3FEA225A524C76E04AC85687B23799CFF6509281098D3BEE73661AC65825BC.
- tintinqwen: ligne claire trained on Hergé's albums; for a private style test, not for published art without deciding that first. SHA256 4303AD937732DDC7A171DAC5CE1452FA50AD55195EBC46DAFD080CB7B3D4EC55.
- spanishcomic (A2) is Attrition's chosen style (2026-12-22). Backup copy, in case the author removes it
  from Civitai: private R2 bucket `boterie-studio`, object
  `loras/attrition/a2-spanish-comic-QComic-01_000008000.safetensors`, SHA256
  C4E1CE8D8450BDC7C96CFCBEAE0C5FA14727082391250FB531DEBE1173E72344 (matches Civitai; checked after a
  round trip). Local copy: `studio/outputs/attrition/lora/` (gitignored). To get it back, from the jaime
  clone: `pnpm exec wrangler r2 object get boterie-studio/loras/attrition/a2-spanish-comic-QComic-01_000008000.safetensors --file QComic-01_000008000.safetensors --remote`,
  then check the SHA256.
- Both model pages carry some mature sample images (Civitai nsfwLevel 7 and 15); the LoRAs are
  style-only. Our SFW prefix and negative stay on every prompt.

## Qwen-Image-Edit 2511 (approved 2026-11-29 for the Tia Retrô chibi exploration)

Instruction image editor: photo + text instruction in, edited image out. Apache-2.0 (model and
Lightning LoRA), so commercial use is fine; FLUX.1 Kontext dev was ruled out (non-commercial).
Installed by `scripts/fetch-models-hf.sh` (SET=qwen-edit). Workflow: `workflows/qwen-edit-2511.api.json`,
built from ComfyUI's template `image_qwen_image_edit_2511` (ComfyUI 0.45).

| File | Source | Size | Folder |
| --- | --- | --- | --- |
| qwen_image_edit_2511_fp8mixed.safetensors | Comfy-Org/Qwen-Image-Edit_ComfyUI, split_files/diffusion_models | 20.5 GB | diffusion_models/ |
| qwen_2.5_vl_7b_fp8_scaled.safetensors | Comfy-Org/Qwen-Image_ComfyUI, split_files/text_encoders | 9.4 GB | text_encoders/ |
| qwen_image_vae.safetensors | Comfy-Org/Qwen-Image_ComfyUI, split_files/vae | 0.25 GB | vae/ |
| Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors | lightx2v/Qwen-Image-Edit-2511-Lightning | 0.85 GB | loras/ |

Settings: Lightning 4 steps, CFG 1.0, euler/simple, shift 3.1 (ModelSamplingAuraFlow), CFGNorm 1.
Without the LoRA the template uses 20–40 steps at CFG 4. On an A40 (EU-SE-1) all files plus
NoobAI downloaded in about 45 s.

## Krea 2 Turbo (approved 2026-12-26 for Estela Vidal)

Text to image, Comfy-Org/Krea-2 on Hugging Face (krea-2-community-license). Installed by
`scripts/fetch-models-hf.sh` (SET=krea2). Workflow: `workflows/krea2-turbo-lora.api.json`, with the settings of
ComfyUI's template: 8 steps, cfg 1, euler/simple, zeroed negative (so SFW wording must be in the prompt).

## H3 Character Swap LoRA (tested 2026-12-27)

`h3_image_character_swap_v1.safetensors`, 155,110,448 bytes, https://huggingface.co/akatz-ai/MiniMax-H3-Image-Character-Swap-LoRA, models/loras/.
SHA-256 `68378574bede5ca9d7d69df8bb8f8d9f7860d07ea45b26d9c67a7babf50d330f`. Picture 1 = pose, Picture 2 = character sheet; strength 1.0, 6 steps, CFG 1.
Workflow `minimax-h3-character-swap`.

## On the laptop: stable-diffusion.cpp (approved 2026-12-30)

Marco's laptop (RTX A1000, 4 GB) draws 1216x832 with stable-diffusion.cpp build master-1352-400a530, in
`C:\Users\marco\pub\sd-cpp` (outside the repo). `fetch.sh` there has every address and SHA-256, `bench.py` the settings.

| Model | Files | Settings | Time per picture |
| --- | --- | --- | --- |
| SDXL 1.0 base + Pulp Cover Art 0.8 | as above, plus sdxl_vae.safetensors (madebyollin/sdxl-vae-fp16-fix) | dpm++2m karras, CFG 7, 30 steps | about 131 s |
| Z-Image Turbo (Apache-2.0) | z_image_turbo-Q4_0.gguf (leejet), Qwen3-4B-Instruct-2507-Q4_K_M.gguf (unsloth), ae.safetensors (Comfy-Org/z_image_turbo) | euler, CFG 1, 8 steps; it ignores the negative, so SFW wording must be in the prompt | about 54 s |
| MiniMax H3 Image, with reference pictures | minimax_h3_image_pruned-Q4_K_S.gguf (unsloth), p-h3-image_text_encoder_w4a8 (PrunaAI), minimax_h3_image_vae_fp16 (Comfy-Org); `fetch-h3.sh`, `bench_h3.py` | euler, CFG 1, 6 steps, sigmas minimax-h3-image, 1792x1024 | about 227 s with one reference; free memory fell to 1.3 GB |

For moods, city views and trying prompts; neither holds a character. Test: `batches/local-models-1.json`; the write-up is in
jaime, `research/local-models/1-four-gigabytes/`.

### Short clips on the laptop

Wan 2.2 TI2V 5B Turbo (Apache-2.0) makes a silent clip from one picture: Wan2_2-TI2V-5B-Turbo-Q5_K_S.gguf (hum-ma),
umt5-xxl-encoder-Q4_K_M.gguf (city96), wan2.2_vae.safetensors (Comfy-Org) for reading the picture, taew2_2.safetensors
(madebyollin/taehv) for making the frames. `fetch-wan.sh` and `bench_wan.py` in the same folder.

- 1120x640: 2 s (49 frames) takes about 80 s; 5 s (121 frames) about 150 s.
- Settings: 4 steps, lcm, CFG 1, sigmas `1,0.9375,0.8333,0.625,0` (its training steps with shift 5). In a tiny test, plain euler with the simple
  scheduler smeared the picture.
- Decode with `--vae-tiling`. Without it, 121 frames asked for 15 GB and free memory hit zero. Never add `--temporal-tiling`: the contrast
  jumps in the middle of the clip. The full VAE was heading for about 4 minutes a clip.
- Good for trying a movement before renting a GPU. Not for final film: Ryo lost his moustache in one clip, and the light that
  should turn blue never did. Test beside the rented takes: `batches/local-clips-1.json`, studio run `local-clips-1`.

### MiniMax H3 video on the laptop, the same as on RunPod

On 2026-12-30 the laptop made clip 3 of the Kurosawa film again with RunPod's four files (54 GB, `fetch-h3-video.sh`), prompt, two pictures,
seed, sampler, 20 steps, 1344x768 and 124 frames (`bench_h3video.py`). Side by side it is nearly the same clip: same face, movement, camera and
sound length. Studio run `kurosawa-c3-laptop`, `batches/kurosawa-c3-laptop.json`.

- Time: 2 h 45 min (7 min 45 s a step, 9 min for the frames), against about 4 min on RunPod.
- Settings that matter: `--rng cpu` (the same noise as ComfyUI), `--vae-tiling`, `--max-ram 2.5`. With 5 GB and Firefox open, free memory ran out.
- Close Firefox, keep it plugged in with the lid open. The script stops itself under 0.4 GB free, and nothing is saved before the end.

## MiniMax H3 Image on the laptop, the same as on RunPod (2026-12-31)

ComfyUI 0.45.0 in `~/pub/comfyui-0.45` (`start.cmd`, http://127.0.0.1:8199), torch 2.16.0+cu132 in `.venv-cu132`, RTX A1000 4 GB. **Needs NVIDIA driver 580 or newer** (597.30 installed): with
573.44 the text reader ran out of memory and the model's int8 attention could not start. Files: minimax_h3_image_pruned_int8_convrot (20.98 GB), qwen3vl_32b_minimax_h3_nvfp4_awq (15.69 GB),
minimax_h3_image_vae_fp16, all from Comfy-Org/MiniMax-H3-Image, SHA-256 checked, kept in `~/pub/sd-cpp/models`. `studio/scripts/local-replay.py` draws a rented picture again from the recipe stored in it.

| Still, 1792x1024, 3 references, 6 steps | Rented files (B) | Q4_K_S and small text reader in stable-diffusion.cpp (A) |
| --- | --- | --- |
| k6, The Hadouken | 882 s, drawing 196 s; mean difference from the rented still 16.9 of 255 | 572 s, drawing 513 s; 50.9 |
| k1, He shows her the move | 825 s, drawing 172 s; 3.2 | 518 s; 13.9 |

Most of B's time is reading the words and pictures. Lowest free memory 1.0 GB. Batch: `studio/batches/stills-at-home.json`, page: stills-at-home.
K/0.png was replaced after round 4: k6's second reference is round 0's k0_00003_.
