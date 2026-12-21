#!/usr/bin/env bash
# Copies ai-toolkit checkpoints and samples from the pod to this machine every few minutes, and
# exits once training has ended (run.py gone) and the last files are copied. Runs locally:
#   bash studio/scripts/harvest-lora.sh <host> <port> <job name> <local dir>
set -u
H=$1; P=$2; JOB=$3; DEST=$4
O="-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=30"
mkdir -p "$DEST/samples"
pull() {
  rsync_list=$(timeout 60 ssh $O -p "$P" "root@$H" "cd /workspace/lora-out/$JOB 2>/dev/null && ls *.safetensors samples/* 2>/dev/null" < /dev/null) || return 1
  for f in $rsync_list; do
    [ -s "$DEST/$f" ] && continue
    timeout 900 scp -q $O -P "$P" "root@$H:/workspace/lora-out/$JOB/$f" "$DEST/$f.part" && mv "$DEST/$f.part" "$DEST/$f" && echo "$(date -u +%H:%M) got $f"
  done
}
while true; do
  running=$(timeout 30 ssh $O -p "$P" "root@$H" 'pgrep -f "[p]ython run.py" >/dev/null && echo yes || echo no; grep -o "[0-9]*/[0-9]* \[" /workspace/train.log | tail -1' < /dev/null 2>/dev/null)
  echo "$(date -u +%H:%M) $(echo $running)"
  pull
  case "$running" in no*) sleep 20; pull; echo "TRAINING ENDED"; ls "$DEST"; exit 0;; "") echo "pod unreachable";; esac
  sleep 300
done
