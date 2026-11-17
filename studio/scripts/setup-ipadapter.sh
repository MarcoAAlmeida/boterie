#!/usr/bin/env bash
# Installs the IP-Adapter custom node (pinned commit) and its two SDXL model
# files into ComfyUI on the pod. Approved by Marco on 2026-11-17 for the
# session-5 trial. Restart ComfyUI afterwards so it loads the node.
#
# Usage on the pod:  bash setup-ipadapter.sh   (COMFY_DIR overrides the path)
set -euo pipefail

COMFY_DIR="${COMFY_DIR:-/workspace/runpod-slim/ComfyUI}"
REPO=https://github.com/cubiq/ComfyUI_IPAdapter_plus
COMMIT=a0f451a5113cf9becb0847b92884cb10cbdec0ef   # HEAD on 2026-11-17 (repo in maintenance-only mode since 2025-04-14)
HF=https://huggingface.co/h94/IP-Adapter/resolve/main   # Apache-2.0

node="$COMFY_DIR/custom_nodes/ComfyUI_IPAdapter_plus"
if [ ! -d "$node/.git" ]; then
  git clone --quiet "$REPO" "$node"
fi
git -C "$node" fetch --quiet origin "$COMMIT"
git -C "$node" checkout --quiet "$COMMIT"
echo "node at $(git -C "$node" rev-parse HEAD)"

fetch() {  # url dest
  if [ -s "$2" ]; then echo "have $(basename "$2")"; return; fi
  mkdir -p "$(dirname "$2")"
  curl -fL --retry 3 -C - -o "$2.part" "$1" && mv "$2.part" "$2"
  echo "got $(basename "$2") $(stat -c %s "$2") bytes"
}
# Names must match exactly for the Unified Loader (README of the node).
fetch "$HF/sdxl_models/ip-adapter-plus_sdxl_vit-h.safetensors" \
      "$COMFY_DIR/models/ipadapter/ip-adapter-plus_sdxl_vit-h.safetensors"
fetch "$HF/models/image_encoder/model.safetensors" \
      "$COMFY_DIR/models/clip_vision/CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors"
