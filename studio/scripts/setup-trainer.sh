#!/usr/bin/env bash
# Installs kohya-ss/sd-scripts v0.12.3 in its own venv on the pod (approved by
# Marco 2026-11-17). Separate from ComfyUI's venv so neither breaks the other.
set -euo pipefail
cd /workspace
[ -d sd-scripts/.git ] || git clone --quiet https://github.com/kohya-ss/sd-scripts.git
cd sd-scripts
git fetch --quiet --tags
git checkout --quiet v0.12.3
echo "sd-scripts at $(git describe --tags)"
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q --upgrade pip
# README: PyTorch 2.6.0 or later; cu128 build matches the pod's CUDA 12.8+ hosts.
venv/bin/pip install -q torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
venv/bin/pip install -q -r requirements.txt
venv/bin/python -c "import torch; print('trainer torch', torch.__version__, torch.cuda.get_device_name(0))"
