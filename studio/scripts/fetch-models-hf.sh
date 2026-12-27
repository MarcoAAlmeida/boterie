#!/usr/bin/env bash
# Downloads public Hugging Face files into a ComfyUI models folder, 4 parallel byte ranges each,
# verified by size and SHA-256 (same method as fetch-h3.sh). No token needed. Runs on the pod:
#   DEST=/opt/comfyui-baked/models SET=qwen-edit nohup bash fetch-models-hf.sh > /workspace/fetch.log 2>&1 &
# The name contains "fetch-models", so the watchdog counts it as busy.
# Ends with "all done" only when every file matches; otherwise "INCOMPLETE".
set -u
DEST=${DEST:-/opt/comfyui-baked/models}
SET=${SET:-qwen-edit}
HF=https://huggingface.co

# repo|path in repo|folder under models/
case "$SET" in
  qwen-edit) LIST="
Comfy-Org/Qwen-Image-Edit_ComfyUI|split_files/diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors|diffusion_models
Comfy-Org/Qwen-Image_ComfyUI|split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors|text_encoders
Comfy-Org/Qwen-Image_ComfyUI|split_files/vae/qwen_image_vae.safetensors|vae
lightx2v/Qwen-Image-Edit-2511-Lightning|Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors|loras
Laxhar/noobai-XL-1.0|NoobAI-XL-v1.0.safetensors|checkpoints
" ;;
  # Qwen-Image-2512 text-to-image (Apache-2.0), fp8, for testing LoRAs trained on it (jah-q1). About 30 GB.
  qwen-image) LIST="
Comfy-Org/Qwen-Image_ComfyUI|split_files/diffusion_models/qwen_image_2512_fp8_e4m3fn.safetensors|diffusion_models
Comfy-Org/Qwen-Image_ComfyUI|split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors|text_encoders
Comfy-Org/Qwen-Image_ComfyUI|split_files/vae/qwen_image_vae.safetensors|vae
" ;;
  # Wan 2.2 image-to-video 14B (Apache-2.0): high- and low-noise experts, lightx2v 4-step LoRAs,
  # umt5 text encoder, Wan 2.1 VAE (the 14B models use it). About 38 GB.
  wan22-i2v) LIST="
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors|diffusion_models
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors|diffusion_models
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors|loras
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors|loras
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors|text_encoders
Comfy-Org/Wan_2.2_ComfyUI_Repackaged|split_files/vae/wan_2.1_vae.safetensors|vae
" ;;
  # Krea 2 Turbo text-to-image, fp8 (8 steps, cfg 1), and SDXL base for the Pulp Cover Art LoRA. About 26 GB.
  krea2) LIST="
Comfy-Org/Krea-2|diffusion_models/krea2_turbo_fp8_scaled.safetensors|diffusion_models
Comfy-Org/Krea-2|text_encoders/qwen3vl_4b_fp8_scaled.safetensors|text_encoders
Comfy-Org/Krea-2|vae/qwen_image_vae.safetensors|vae
stabilityai/stable-diffusion-xl-base-1.0|sd_xl_base_1.0.safetensors|checkpoints
" ;;
  # MiniMax-H3-Image, int8 (6 steps, cfg 1; up to 16 reference pictures). About 38 GB. Workflow minimax-h3-image-edit.
  h3-image) LIST="
Comfy-Org/MiniMax-H3-Image|diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors|diffusion_models
Comfy-Org/MiniMax-H3-Image|text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors|text_encoders
Comfy-Org/MiniMax-H3-Image|vae/minimax_h3_image_vae_fp16.safetensors|vae
" ;;
  *) echo "unknown SET $SET"; exit 1 ;;
esac

head_of() { curl -sIL "$1" | tr -d '\r'; }

part() {  # $1 url, $2 out file, $3 first byte, $4 last byte
  local need=$(($4 - $3 + 1)) got
  for try in $(seq 1 20); do
    got=$(stat -c %s "$2" 2>/dev/null || echo 0)
    [ "$got" -ge "$need" ] && return 0
    curl -sL --speed-limit 10000000 --speed-time 20 -r "$(($3 + got))-$4" "$1" \
      | dd of="$2" bs=16M iflag=fullblock oflag=append conv=notrunc status=none
  done
  return 1
}

get() {  # $1 url, $2 out
  local url=$1 out=$2 h want chunk
  mkdir -p "$(dirname "$out")"
  h=$(head_of "$url")
  want=$(awk 'tolower($1)=="x-linked-size:"{print $2}' <<< "$h" | head -n1)
  [ -z "$want" ] && want=$(awk 'tolower($1)=="content-length:"{print $2}' <<< "$h" | tail -n1)
  [ "$(stat -c %s "$out" 2>/dev/null)" = "$want" ] && { echo "$(date -u +%H:%M:%S) have $(basename "$out")"; return 0; }
  echo "$(date -u +%H:%M:%S) get  $(basename "$out") ($want bytes)"
  rm -f "$out"; chunk=$(( (want + 3) / 4 ))
  for i in 0 1 2 3; do
    s=$((i * chunk)); e=$((s + chunk - 1)); [ $e -ge "$want" ] && e=$((want - 1))
    part "$url" "$out.p$i" $s $e &
  done
  wait
  cat "$out.p0" "$out.p1" "$out.p2" "$out.p3" > "$out" && rm -f "$out".p?
  echo "$(date -u +%H:%M:%S) done $(basename "$out") ($(stat -c %s "$out") of $want bytes)"
}

for line in $LIST; do
  IFS='|' read -r repo path dir <<< "$line"
  get "$HF/$repo/resolve/main/$path" "$DEST/$dir/$(basename "$path")" &
done
wait

ok=1
for line in $LIST; do
  IFS='|' read -r repo path dir <<< "$line"
  out="$DEST/$dir/$(basename "$path")"
  h=$(head_of "$HF/$repo/resolve/main/$path")
  want=$(awk 'tolower($1)=="x-linked-size:"{print $2}' <<< "$h" | head -n1)
  sha=$(awk 'tolower($1)=="x-linked-etag:"{print $2}' <<< "$h" | tr -d '"' | head -n1)
  [ "$(stat -c %s "$out" 2>/dev/null)" = "$want" ] || { echo "size mismatch $out"; ok=0; continue; }
  [ "$(sha256sum "$out" | cut -c1-64)" = "$sha" ] || { echo "sha256 mismatch $out"; ok=0; }
done
[ $ok = 1 ] && echo "$(date -u +%H:%M:%S) all done" || echo "$(date -u +%H:%M:%S) INCOMPLETE"
du -sh "$DEST"
