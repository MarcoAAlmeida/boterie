#!/usr/bin/env bash
# On the pod: stop training once the step 1000 checkpoint is written (or at 06:45 UTC), then test the newest checkpoint.
cd /workspace; OUT=lora-out/estela-v1
while true; do
  [ -s $OUT/estela-v1_000001000.safetensors ] && { sleep 25; why="step 1000"; break; }
  pgrep -f "[p]ython run.py" > /dev/null || { why="training gone"; break; }
  [ "$(date -u +%Y%m%d%H%M)" -ge 202612270645 ] && { why="time limit"; break; }
  sleep 15
done
echo "$(date -u +%T) stop training: $why"
pkill -f "[p]ython run.py"; sleep 12; pkill -9 -f "[p]ython run.py"; sleep 3
L=$(ls -t $OUT/*.safetensors | head -1); [ -s "$L" ] || { echo "NO CHECKPOINT"; exit 1; }
echo "testing $L"; mkdir -p /opt/comfyui-baked/models/loras; cp "$L" /opt/comfyui-baked/models/loras/estela-v1.safetensors
(cd /opt/comfyui-baked && nohup python3 main.py --listen 127.0.0.1 --port 18188 > /workspace/comfy.log 2>&1 < /dev/null &)
for i in $(seq 1 60); do curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue && break; sleep 3; done
cd /workspace/boterie
for b in moves likeness; do python3 studio/scripts/bulk.py studio/batches/estela-7-$b.json http://127.0.0.1:18188 2>&1 | tr '\r' '\n' | grep -E "FAILED|done:|Error"; done
echo "$(date -u +%T) TEST_DONE"
