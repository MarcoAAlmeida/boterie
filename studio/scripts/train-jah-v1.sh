#!/usr/bin/env bash
# Trains @jah LoRA v1 on the pod. Settings: sd-scripts SDXL example values,
# rank/alpha shrunk for a 12-image dataset (agreed with Marco 2026-11-17).
# Saves one LoRA per epoch straight into ComfyUI's models/loras for testing.
set -euo pipefail
COMFY="${COMFY_DIR:-/workspace/runpod-slim/ComfyUI}"
cd /workspace/sd-scripts
venv/bin/accelerate launch --num_cpu_threads_per_process 1 --num_processes 1 --num_machines 1 \
  --mixed_precision bf16 --dynamo_backend no \
  sdxl_train_network.py \
  --pretrained_model_name_or_path="$COMFY/models/checkpoints/NoobAI-XL-v1.0.safetensors" \
  --dataset_config=/workspace/lora/dataset.toml \
  --output_dir="$COMFY/models/loras" --output_name=jah-v1 --save_model_as=safetensors \
  --network_module=networks.lora --network_dim=16 --network_alpha=8 \
  --learning_rate=1e-4 --unet_lr=1e-4 --text_encoder_lr1=1e-5 --text_encoder_lr2=1e-5 \
  --optimizer_type=AdamW8bit --lr_scheduler=constant \
  --max_train_epochs=12 --save_every_n_epochs=1 \
  --mixed_precision=bf16 --gradient_checkpointing --cache_latents --seed=42
