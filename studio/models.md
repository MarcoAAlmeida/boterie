# Models

Checked on 2026-11-16 against the Hugging Face API and the Civitai API.
Sizes are exact bytes; `fetch-models.sh` checks them after each download.
All three are SDXL-based checkpoints and go in `ComfyUI/models/checkpoints/`.

| Key | File | Source | Bytes | Token |
| --- | --- | --- | --- | --- |
| illustrious | Illustrious-XL-v2.0.safetensors | https://huggingface.co/OnomaAIResearch/Illustrious-XL-v2.0/resolve/main/Illustrious-XL-v2.0.safetensors | 6938040674 | none (not gated) |
| noobai | NoobAI-XL-v1.0.safetensors | https://huggingface.co/Laxhar/noobai-XL-1.0/resolve/main/NoobAI-XL-v1.0.safetensors | 6938040416 | none (not gated) |
| noobai-vpred | NoobAI-XL-Vpred-v1.0.safetensors | https://huggingface.co/Laxhar/noobai-XL-Vpred-1.0/resolve/main/NoobAI-XL-Vpred-v1.0.safetensors | 7105350110 | none (not gated) |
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

- rpgchara: RPG Maker sprite sheets (3x4 grid: directions x 3 walk frames).
  Creator recommends 768x1280. SHA256 4AED8BF2CA7819DC1DABA5B072F52B72FEA35AFBE131D4C0E199D7D5254B3FEF.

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
