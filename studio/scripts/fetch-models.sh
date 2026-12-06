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
