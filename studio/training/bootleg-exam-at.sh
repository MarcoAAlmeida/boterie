#!/usr/bin/env bash
# On the pod: stops the training once the checkpoint of step STEP is written (before its slow samples), then draws the Hadouken exam
# with the checkpoints of steps 250 and 500. Training can go on afterwards: ai-toolkit continues from the newest checkpoint.
# Usage: STEP=500 nohup bash bootleg-exam-at.sh > run.log 2>&1 &
cd /workspace; STEP=${STEP:-500}; OUT=lora-out/bootleg-v1; M=/opt/comfyui-baked/models/loras
F=$OUT/bootleg-v1_$(printf %09d "$STEP").safetensors
while [ ! -s "$F" ]; do pgrep -f "[p]ython run.py" > /dev/null || { sleep 5; [ -s "$F" ] || { echo "FAILED: training ended early"; tail -5 train.log; exit 1; }; }; sleep 10; done
sleep 20; echo "$(date -u +%T) step $STEP saved, stopping the training"
pkill -f "[p]ython run.py"; sleep 10; pkill -9 -f "[p]ython run.py"; sleep 3
for s in 250 500; do cp "$OUT/bootleg-v1_000000$s.safetensors" "$M/bootleg-v1-$s.safetensors"; done
curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue || (cd /opt/comfyui-baked && nohup python3 main.py --listen 127.0.0.1 --port 18188 > /workspace/comfy.log 2>&1 < /dev/null &)
for i in $(seq 60); do curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue && break; sleep 3; done
cd /workspace/boterie && python3 -u studio/scripts/bulk.py studio/batches/bootleg-exam.json http://127.0.0.1:18188
echo "$(date -u +%T) EXAM_DONE"
