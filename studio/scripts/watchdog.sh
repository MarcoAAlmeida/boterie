#!/usr/bin/env bash
# Pod watchdog: stops this pod when it has been idle too long, or when a hard time limit is reached,
# so a pod never bills overnight while nobody is watching (2026-11-23: an A40 idled ~10 h).
#
# Runs ON the pod. Start it right after bootstrap:
#   nohup bash watchdog.sh > /workspace/watchdog.log 2>&1 &
# Check it:    tail /workspace/watchdog.log
# Test auth:   bash watchdog.sh --check   (reads this pod's status with the pod-scoped key)
# Disarm:      pkill -f watchdog.sh
# Busy is: ComfyUI has running or pending prompts, or a training or download process runs.
#
# It STOPS the pod (never terminates). Our pods have no volume disk, so a stop also clears the
# container disk: harvest after every batch. Stopped pods without a volume cost nothing.
# Uses RUNPOD_POD_ID and RUNPOD_API_KEY (pod-scoped, set by RunPod). The key is never printed.
set -u

IDLE_MIN=${IDLE_MIN:-20}     # stop after this many minutes idle
MAX_HOURS=${MAX_HOURS:-3}    # stop after this many hours, busy or not
EVERY=60                     # seconds between checks
# ComfyUI images 2.x put a password proxy on 8188 (401 without auth) and run ComfyUI itself
# on 18188; checking 8188 there made every queue look empty, and the watchdog stopped a busy
# pod on 2026-12-06. Use 18188 when it answers.
if [ -z "${COMFY:-}" ]; then
  if curl -s --max-time 5 -o /dev/null http://127.0.0.1:18188/queue; then
    COMFY=http://127.0.0.1:18188
  else
    COMFY=http://127.0.0.1:8188
  fi
fi
# training or model downloads also count as busy
TRAIN_PATTERN=${TRAIN_PATTERN:-sdxl_train_network|train_network\.py|accelerate launch|python run\.py|setup-aitoolkit|pip install|wget |aria2c|hf download|huggingface-cli|fetch-models}

# SSH shells may not inherit the container env: fall back to PID 1's environment.
envof() { tr '\0' '\n' < /proc/1/environ 2>/dev/null | sed -n "s/^$1=//p" | head -n1; }
POD=${RUNPOD_POD_ID:-$(envof RUNPOD_POD_ID)}
KEY=${RUNPOD_API_KEY:-$(envof RUNPOD_API_KEY)}
[ -n "$POD" ] && [ -n "$KEY" ] || { echo "watchdog: RUNPOD_POD_ID or RUNPOD_API_KEY missing"; exit 1; }
API=https://api.runpod.io/v2/pods/$POD   # REST v2: GET pod, POST action
now() { date -u +%H:%M:%SZ; }

if [ "${1:-}" = "--check" ]; then
  code=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $KEY" "$API")
  echo "watchdog: read pod $POD -> HTTP $code (200 means the key works)"
  exit 0
fi

busy() {
  pgrep -f "$TRAIN_PATTERN" > /dev/null 2>&1 && return 0
  q=$(curl -s --max-time 5 "$COMFY/queue") || return 1
  # busy when either list is non-empty
  echo "$q" | grep -Eq '"queue_(running|pending)": *\[ *[^] ]'
}

stop_pod() {
  echo "$(now) watchdog: $1 -> stopping pod $POD"
  code=$(curl -s -o /dev/null -w '%{http_code}' -X POST -H "Authorization: Bearer $KEY"     -H 'Content-Type: application/json' -d '{"action":"stop"}' "$API/action")
  echo "$(now) watchdog: stop request -> HTTP $code"
  [ "$code" = 200 ] && exit 0
  sleep 300   # failed (key not allowed?): retry on the next round in 5 min
}

start=$(date +%s); last_busy=$start
echo "$(now) watchdog: armed for $POD, idle ${IDLE_MIN} min, hard limit ${MAX_HOURS} h"
while true; do
  t=$(date +%s)
  if busy; then last_busy=$t; fi
  idle=$(( (t - last_busy) / 60 )); up=$(( (t - start) / 60 ))
  [ $(( up % 10 )) -eq 0 ] && echo "$(now) up ${up} min, idle ${idle} min"
  [ "$up" -ge $(( MAX_HOURS * 60 )) ] && stop_pod "hard limit ${MAX_HOURS} h reached"
  [ "$idle" -ge "$IDLE_MIN" ] && stop_pod "idle ${idle} min"
  sleep "$EVERY"
done
