#!/usr/bin/env bash
# Downloads MiniMax H3 files (ComfyUI native) into a models folder. Public Hugging Face repo,
# no token needed. Runs on the pod:
#   DEST=/path/to/ComfyUI/models VARIANT=fl2va nohup bash fetch-h3.sh > /workspace/fetch-h3.log 2>&1 &
# VARIANT: fl2va (image-to-video with first/last frame) or ref2va (reference-to-video and
# Multiframe Reference, ComfyUI 0.34+). Files: docs.comfy.org/tutorials/video/minimax/, about 54 GB.
# Use the fp16 video VAE (the template's): the int8 one gave black, then garbage frames.
# Run ComfyUI with --fp32-vae.
#
# Each file downloads in parallel with large writes (curl | dd bs=16M; wget's small writes ran at
# ~13-30 MB/s on a global volume, this at ~200 MB/s). A transfer slower than 5 MB/s for 30 s is
# dropped and resumed from the current size (2026-11-29: transfers stalled at ~9.6 GB).
# Ends with "all done" only when every file has its exact Hugging Face size.
set -u
DEST=${DEST:-/models}
VARIANT=${VARIANT:-fl2va}
REPO=https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main
FILES="
diffusion_models/minimax_h3_${VARIANT}_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors
vae/minimax_h3_video_vae_fp16.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
"

get() {
  local f=$1 want have
  mkdir -p "$DEST/$(dirname "$f")"
  want=$(curl -sIL "$REPO/$f" | tr -d '\r' | awk 'tolower($1)=="x-linked-size:"{print $2}' | head -n1)
  for try in $(seq 1 30); do
    have=$(stat -c %s "$DEST/$f" 2>/dev/null || echo 0)
    [ "$have" = "$want" ] && { echo "$(date -u +%H:%M:%S) done $f ($want bytes)"; return 0; }
    echo "$(date -u +%H:%M:%S) get  $f from $have of $want (try $try)"
    curl -sL --speed-limit 5000000 --speed-time 30 -r "${have}-" "$REPO/$f" \
      | dd of="$DEST/$f" bs=16M iflag=fullblock oflag=append conv=notrunc status=none
  done
  echo "$(date -u +%H:%M:%S) FAILED $f"; return 1
}

for f in $FILES; do get "$f" & done
wait
ok=1
for f in $FILES; do
  want=$(curl -sIL "$REPO/$f" | tr -d '\r' | awk 'tolower($1)=="x-linked-size:"{print $2}' | head -n1)
  [ "$(stat -c %s "$DEST/$f" 2>/dev/null)" = "$want" ] || ok=0
done
[ $ok = 1 ] && echo "$(date -u +%H:%M:%S) all done" || echo "$(date -u +%H:%M:%S) INCOMPLETE"
du -sh "$DEST"
