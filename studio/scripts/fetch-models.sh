#!/usr/bin/env bash
# Downloads checkpoints and LoRAs listed in studio/models.md into
# ComfyUI/models/checkpoints and ComfyUI/models/loras.
# Runs ON THE POD. Usage:
#   bash fetch-models.sh                 # illustrious only
#   bash fetch-models.sh illustrious pony
#   bash fetch-models.sh all
#   bash fetch-models.sh noobai lora:rpgchara   # LoRAs use the lora: prefix
# Tokens come from env (RunPod secrets): HF_TOKEN (optional), CIVITAI_TOKEN (pony).
# Tokens are passed to curl via a config on stdin, never as arguments,
# so they don't show up in `ps` or shell history.
# Override the ComfyUI location with COMFY_DIR=/path/to/ComfyUI.

set -euo pipefail

# key|file|url|bytes|token-env  (LoRA keys start with lora:)
MODELS=(
  "illustrious|Illustrious-XL-v2.0.safetensors|https://huggingface.co/OnomaAIResearch/Illustrious-XL-v2.0/resolve/main/Illustrious-XL-v2.0.safetensors|6938040674|HF_TOKEN"
  "noobai|NoobAI-XL-v1.0.safetensors|https://huggingface.co/Laxhar/noobai-XL-1.0/resolve/main/NoobAI-XL-v1.0.safetensors|6938040416|HF_TOKEN"
  "noobai-vpred|NoobAI-XL-Vpred-v1.0.safetensors|https://huggingface.co/Laxhar/noobai-XL-Vpred-1.0/resolve/main/NoobAI-XL-Vpred-v1.0.safetensors|7105350110|HF_TOKEN"
  "sdxl-base|sd_xl_base_1.0.safetensors|https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors|6938078334|HF_TOKEN"
  "pony|ponyDiffusionV6XL.safetensors|https://civitai.com/api/download/models/290640?type=Model&format=SafeTensor|6938041050|CIVITAI_TOKEN"
  "lora:rpgchara|rpgchara_v1.safetensors|https://civitai.com/api/download/models/1579416?type=Model&format=SafeTensor|228466106|CIVITAI_TOKEN"
  "lora:pulpcover|Pulp_Cover_Art.safetensors|https://civitai.com/api/download/models/277353?type=Model&format=SafeTensor|228625340|CIVITAI_TOKEN"
  "lora:arcanapress|Arcana_Press_V2.safetensors|https://civitai.com/api/download/models/3088909?type=Model&format=SafeTensor|456500740|CIVITAI_TOKEN"
  "lora:vectorxl|Vector_illustration_XL.safetensors|https://civitai.com/api/download/models/1219697?type=Model&format=SafeTensor|228455860|CIVITAI_TOKEN"
  "lora:comicrealism|ComicRealism01a_CE_QWEN_AIT3k.safetensors|https://civitai.com/api/download/models/2236787?type=Model&format=SafeTensor|295146208|CIVITAI_TOKEN"
  "lora:tintinqwen|tintin_style_qwen_v2.safetensors|https://civitai.com/api/download/models/2596531?type=Model&format=SafeTensor|295147584|CIVITAI_TOKEN"
  "lora:tuniquesqwen|tuniques_bleues_qwen2512_v1.safetensors|https://civitai.com/api/download/models/2682434?type=Model&format=SafeTensor|295147584|CIVITAI_TOKEN"
  "lora:spanishcomic|QComic-01_000008000.safetensors|https://civitai.com/api/download/models/2626614?type=Model&format=SafeTensor|295146168|CIVITAI_TOKEN"
  "lora:italiancartoon|QItalian.safetensors|https://civitai.com/api/download/models/2635076?type=Model&format=SafeTensor|295146168|CIVITAI_TOKEN"
  "lora:amcartoon|fantasy_american_cartoon_qwen.safetensors|https://civitai.com/api/download/models/2202339?type=Model&format=SafeTensor|295146232|CIVITAI_TOKEN"
  "lora:psionix|psionix_qwen2512.safetensors|https://civitai.com/api/download/models/2834496?type=Model&format=SafeTensor|295146168|CIVITAI_TOKEN"
  "lora:amvector|ila-9-11100.safetensors|https://civitai.com/api/download/models/2134606?type=Model&format=SafeTensor|377616752|CIVITAI_TOKEN"
  "lora:toonforge|qwen_image_2512_toonforge_fixed.safetensors|https://civitai.com/api/download/models/2614061?type=Model&format=SafeTensor|71492240|CIVITAI_TOKEN"
  "lora:graphicportrait|Graphic_Portrait.safetensors|https://civitai.com/api/download/models/191091?type=Model&format=SafeTensor|340776924|CIVITAI_TOKEN"
  "lora:vectorcartoon|vector_cartoon_illustration_xl.safetensors|https://civitai.com/api/download/models/313440?type=Model&format=SafeTensor|456501252|CIVITAI_TOKEN"
  "lora:pulpillustration|pulp-illustration_krea2.safetensors|https://civitai.com/api/download/models/3408464?type=Model&format=SafeTensor|228588968|CIVITAI_TOKEN"
  "lora:retropulp|retropulp.safetensors|https://civitai.com/api/download/models/3388761?type=Model&format=SafeTensor|228588968|CIVITAI_TOKEN"
  "lora:baumhofer|Walter_BAUMHOFER_krea2_3279644_epoch_20.safetensors|https://civitai.com/api/download/models/3283052?type=Model&format=SafeTensor|228588904|CIVITAI_TOKEN"
)

find_comfy() {
  if [[ -n "${COMFY_DIR:-}" ]]; then echo "$COMFY_DIR"; return; fi
  # Look for a ComfyUI checkout (has main.py and models/), most likely places first.
  local d
  for d in $(find /workspace / -maxdepth 4 -type f -name main.py -path '*ComfyUI*' 2>/dev/null | head -20); do
    d=$(dirname "$d")
    if [[ -d "$d/models" ]]; then echo "$d"; return; fi
  done
  return 1
}

COMFY=$(find_comfy) || { echo "ComfyUI not found; set COMFY_DIR" >&2; exit 1; }
CKPT_DIR="$COMFY/models/checkpoints"
LORA_DIR="$COMFY/models/loras"
mkdir -p "$CKPT_DIR" "$LORA_DIR"
echo "ComfyUI: $COMFY"
df -h "$CKPT_DIR" | tail -1

wanted=("$@")
[[ ${#wanted[@]} -eq 0 ]] && wanted=(illustrious)
[[ "${wanted[0]}" == "all" ]] && wanted=(illustrious noobai noobai-vpred pony)

fetch() {
  local key=$1 file=$2 url=$3 bytes=$4 tokvar=$5
  local DEST=$CKPT_DIR
  [[ "$key" == lora:* ]] && DEST=$LORA_DIR
  local out="$DEST/$file" part="$DEST/$file.part"
  if [[ -f "$out" ]] && [[ $(stat -c %s "$out") -eq $bytes ]]; then
    echo "[$key] already present, skipping"; return
  fi
  local token="${!tokvar:-}"
  # Pod env vars (RunPod secrets) are set on PID 1 but not in SSH sessions: read them from there.
  [[ -z "$token" && -r /proc/1/environ ]] && token="$(tr '\0' '\n' < /proc/1/environ | sed -n "s/^${tokvar}=//p")"
  if [[ "$tokvar" == "CIVITAI_TOKEN" && -z "$token" ]]; then
    echo "[$key] CIVITAI_TOKEN not set; skipping" >&2; return 1
  fi
  echo "[$key] downloading $file"
  local start=$SECONDS
  {
    if [[ -n "$token" ]]; then printf 'header = "Authorization: Bearer %s"\n' "$token"; fi
  } | curl -K - -fL --retry 3 -C - -o "$part" "$url"
  local got; got=$(stat -c %s "$part")
  if [[ $got -ne $bytes ]]; then
    echo "[$key] size mismatch: got $got, expected $bytes (left as $part)" >&2; return 1
  fi
  mv "$part" "$out"
  echo "[$key] ok, $((got / 1024 / 1024)) MB in $((SECONDS - start)) s"
}

rc=0
for w in "${wanted[@]}"; do
  found=0
  for m in "${MODELS[@]}"; do
    IFS='|' read -r key file url bytes tokvar <<<"$m"
    if [[ "$key" == "$w" ]]; then found=1; fetch "$key" "$file" "$url" "$bytes" "$tokvar" || rc=1; fi
  done
  [[ $found -eq 1 ]] || { echo "unknown model key: $w" >&2; rc=1; }
done

ls -la "$CKPT_DIR" "$LORA_DIR"
exit $rc
