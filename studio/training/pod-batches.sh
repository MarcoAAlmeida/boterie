#!/usr/bin/env bash
# On the pod, with ComfyUI running (bootleg-exam-only.sh starts it): draws each batch in turn. Ends with ALL_DONE.
# Usage: bash pod-batches.sh <batch>...
cd /workspace/boterie
for b in "$@"; do python3 -u studio/scripts/bulk.py studio/batches/$b.json http://127.0.0.1:18188 || echo "FAILED: $b"; done
echo "$(date -u +%T) EXAM_DONE"
