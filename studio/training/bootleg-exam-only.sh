#!/usr/bin/env bash
# On the pod: fetches the edit model, starts ComfyUI and draws batches/${BATCH:-bootleg-exam}.json. The LoRA is copied to models/loras beforehand.
# Usage: nohup bash bootleg-exam-only.sh > run.log 2>&1 &    Ends with EXAM_DONE or FAILED.
cd /workspace
DEST=/opt/comfyui-baked/models SET=qwen-edit bash fetch-models-hf.sh > fetch.log 2>&1
tail -3 fetch.log | grep -q "all done" || { echo "FAILED: download"; tail -3 fetch.log; exit 1; }
curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue || (cd /opt/comfyui-baked && nohup python3 main.py --listen 127.0.0.1 --port 18188 > /workspace/comfy.log 2>&1 < /dev/null &)
for i in $(seq 60); do curl -s -m 3 -o /dev/null http://127.0.0.1:18188/queue && break; sleep 3; done
cd boterie && python3 -u studio/scripts/bulk.py studio/batches/${BATCH:-bootleg-exam}.json http://127.0.0.1:18188 || { echo "FAILED: bulk"; exit 1; }
echo "$(date -u +%T) EXAM_DONE"
