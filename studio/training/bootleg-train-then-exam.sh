#!/usr/bin/env bash
# On the pod: installs ai-toolkit, trains bootleg-v1 and then draws the Hadouken exam. Ends with EXAM_DONE or FAILED.
# The Lightning, edit-model and VAE files for ComfyUI are fetched while it trains.
cd /workspace; OUT=lora-out/bootleg-v1
bash setup-aitoolkit.sh /workspace/bootleg-v1.yaml > setup.log 2>&1 &
T=$!
(DEST=/opt/comfyui-baked/models SET=qwen-edit bash /workspace/fetch-models-hf.sh > /workspace/fetch.log 2>&1)
wait $T
ls -la $OUT/*.safetensors || { echo "FAILED: no checkpoint"; tail -5 setup.log train.log; exit 1; }
sleep 5; mkdir -p /opt/comfyui-baked/models/loras
cp $OUT/bootleg-v1_000000750.safetensors /opt/comfyui-baked/models/loras/bootleg-v1-750.safetensors
cp "$(ls -t $OUT/*.safetensors | head -1)" /opt/comfyui-baked/models/loras/bootleg-v1-1000.safetensors
grep -qiE "mismatch|INCOMPLETE" fetch.log && { echo "FAILED: download"; exit 1; }
(cd /opt/comfyui-baked && nohup python3 main.py --listen 127.0.0.1 --port 18188 > /workspace/comfy.log 2>&1 < /dev/null &)
for i in $(seq 60); do curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue && break; sleep 3; done
cd /workspace/boterie && python3 -u studio/scripts/bulk.py studio/batches/bootleg-exam.json http://127.0.0.1:18188
echo EXAM_DONE
