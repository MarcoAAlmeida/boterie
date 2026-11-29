#!/usr/bin/env bash
# Downloads MiniMax H3 image-to-video files (ComfyUI native, 0.30.0+) into a models folder,
# by default the global volume at /models. Public Hugging Face repo, no token needed.
# Skips files already complete (size matches Hugging Face). Runs on the pod:
#   nohup bash fetch-h3.sh > /workspace/fetch-h3.log 2>&1 &
# Files (docs.comfy.org/tutorials/video/minimax/minimax-h3, I2V section), about 56 GB.
# Use the fp16 video VAE (the template's): the int8 one gave black, then garbage frames. Run ComfyUI with --fp32-vae.
set -u
DEST=${DEST:-/models}
REPO=https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main
FILES="
diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors
vae/minimax_h3_video_vae_fp16.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
"
for f in $FILES; do
  mkdir -p "$DEST/$(dirname "$f")"
  want=$(curl -sIL "$REPO/$f" | tr -d '\r' | awk 'tolower($1)=="x-linked-size:"{print $2} tolower($1)=="content-length:"{c=$2} END{if(!NR)print 0}' | head -n1)
  have=$(stat -c %s "$DEST/$f" 2>/dev/null || echo 0)
  if [ -n "$want" ] && [ "$have" = "$want" ]; then echo "skip $f (complete)"; continue; fi
  # large writes, resumed from the current size: wget's small writes ran at ~13-30 MB/s on the
  # global volume, curl | dd bs=16M at ~200 MB/s (2026-11-28). Files download in parallel.
  (echo "$(date -u +%H:%M:%S) get  $f from $have of $want bytes"
   curl -sL -r "${have}-" "$REPO/$f" | dd of="$DEST/$f" bs=16M iflag=fullblock oflag=append conv=notrunc status=none
   echo "$(date -u +%H:%M:%S) done $f ($(stat -c %s "$DEST/$f") of $want bytes)") &
done
wait
echo "$(date -u +%H:%M:%S) all done"; du -sh "$DEST"
