# Installs ostris/ai-toolkit on a runpod/comfyui pod, downloads Qwen-Image-Edit-2511 and starts training.
# Usage (on the pod): nohup bash setup-aitoolkit.sh /workspace/dalva-v1.yaml > /workspace/setup.log 2>&1 &
# MODEL=Qwen/Qwen-Image-2512 MODEL_DIR=/workspace/qwen-image-2512 picks another base (default: the edit model).
# NO_TRAIN=1 stops after setup, so training can start later (e.g. once the dataset is final).
# Lessons (2026-12-06): the ComfyUI image sets PIP_CONSTRAINT (pins torch 2.13+cu132), and the README's
# torch 2.13 + torchaudio 2.11 pair doesn't resolve; torch 2.11 / torchvision 0.26 / torchaudio 2.11 (cu130) works.
set -e
unset PIP_CONSTRAINT PIP_BUILD_CONSTRAINT PIP_EXTRA_INDEX_URL
cd /workspace
[ -d ai-toolkit ] || git clone -q https://github.com/ostris/ai-toolkit.git
cd ai-toolkit
[ -d venv ] || python3 -m venv venv
. venv/bin/activate
pip install -q --no-cache-dir torch==2.11.0 torchvision==0.26.0 torchaudio==2.11.0 --index-url https://download.pytorch.org/whl/cu130
pip install -q -r requirements.txt
pip install -q --no-cache-dir torch==2.11.0 torchvision==0.26.0 torchaudio==2.11.0 --index-url https://download.pytorch.org/whl/cu130
pip install -q huggingface_hub hf_transfer
python -c "import torch,torchaudio;print('torch',torch.__version__,torchaudio.__version__,torch.cuda.is_available())"
HF_HUB_ENABLE_HF_TRANSFER=1 hf download "${MODEL:-Qwen/Qwen-Image-Edit-2511}" --local-dir "${MODEL_DIR:-/workspace/qwen-edit-2511}" > /workspace/download.log 2>&1
echo SETUP_DONE
[ -n "${NO_TRAIN:-}" ] && exit 0
python run.py "$1" > /workspace/train.log 2>&1
echo TRAIN_DONE
