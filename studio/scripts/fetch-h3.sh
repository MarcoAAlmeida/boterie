#!/usr/bin/env bash
# Downloads MiniMax H3 files (ComfyUI native) into a models folder. Public Hugging Face repo,
# no token needed. Runs on the pod:
#   DEST=/path/to/models VARIANT=ref2va nohup bash fetch-h3.sh > /workspace/fetch-h3.log 2>&1 &
# VARIANT: fl2va (image-to-video with first/last frame) or ref2va (reference-to-video and
# Multiframe Reference, ComfyUI 0.34+). About 54 GB. Use the fp16 video VAE (the template's; the
# int8 one gave black, then garbage frames) and run ComfyUI with --fp32-vae.
#
# Every file is split into 4 byte ranges downloaded in parallel (curl | dd bs=16M), then joined.
# One stream for a 21 GB file stalled at ~5 GB twice (2026-11-29); 4 ranges did 7.5 GB in ~20 s.
# A range slower than 10 MB/s for 20 s is dropped and resumed on a new connection (a straggler
# at ~1 MB/s hovered around a 3 MB/s limit on 2026-11-29; a fresh connection did 77 MB/s). Ends with "all done" only when every
# file has its exact Hugging Face size and SHA-256 (x-linked-etag); otherwise "INCOMPLETE".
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
head_of() { curl -sIL "$REPO/$1" | tr -d '\r'; }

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

get() {
  local f=$1 h want sha out chunk
  out="$DEST/$f"; mkdir -p "$(dirname "$out")"
  h=$(head_of "$f")
  want=$(awk 'tolower($1)=="x-linked-size:"{print $2}' <<< "$h" | head -n1)
  [ "$(stat -c %s "$out" 2>/dev/null)" = "$want" ] && { echo "$(date -u +%H:%M:%S) have $f"; return 0; }
  echo "$(date -u +%H:%M:%S) get  $f ($want bytes, 4 ranges)"
  rm -f "$out"; chunk=$(( (want + 3) / 4 ))
  for i in 0 1 2 3; do
    s=$((i * chunk)); e=$((s + chunk - 1)); [ $e -ge "$want" ] && e=$((want - 1))
    part "$REPO/$f" "$out.p$i" $s $e &
  done
  wait
  cat "$out.p0" "$out.p1" "$out.p2" "$out.p3" > "$out" && rm -f "$out".p?
  echo "$(date -u +%H:%M:%S) done $f ($(stat -c %s "$out") of $want bytes)"
}

for f in $FILES; do get "$f" & done
wait
ok=1
for f in $FILES; do
  h=$(head_of "$f")
  want=$(awk 'tolower($1)=="x-linked-size:"{print $2}' <<< "$h" | head -n1)
  sha=$(awk 'tolower($1)=="x-linked-etag:"{print $2}' <<< "$h" | tr -d '"' | head -n1)
  [ "$(stat -c %s "$DEST/$f" 2>/dev/null)" = "$want" ] || { echo "size mismatch $f"; ok=0; continue; }
  [ "$(sha256sum "$DEST/$f" | cut -c1-64)" = "$sha" ] || { echo "sha256 mismatch $f"; ok=0; }
done
[ $ok = 1 ] && echo "$(date -u +%H:%M:%S) all done" || echo "$(date -u +%H:%M:%S) INCOMPLETE"
du -sh "$DEST"
