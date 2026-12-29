#!/usr/bin/env bash
# Runs locally: copies a batch's new pictures from the pod every 45 s until its log says EXAM_DONE or FAILED, then checks them all by SHA-256.
# Usage: bash bootleg-copy.sh <host> <port> <batch folder name> <log on the pod>
# KNOWN=<file> uses that known_hosts file, for a machine at an address an older one had.
H=root@$1; P=$2; B=$3; LOG=$4; O="-o BatchMode=yes -o ConnectTimeout=15 ${KNOWN:+-o UserKnownHostsFile=$KNOWN}"; bad=0
cd "$(dirname "$0")/../outputs/last-fare" && mkdir -p "$B" && cd "$B" || exit 1
R=/workspace/boterie/studio/outputs/last-fare/$B
while true; do
  L=$(timeout 60 ssh $O -p "$P" "$H" "grep -hoE 'EXAM_DONE|FAILED:.*' $LOG | tail -1 | sed 's/^/END /'; cd $R 2>/dev/null && find . -name '*.png' -mmin +0.1" < /dev/null); rc=$?
  if [ $rc -eq 255 ] || [ $rc -eq 124 ]; then bad=$((bad+1)); [ $bad -ge 12 ] && { echo "UNREACHABLE"; exit 1; }; sleep 30; continue; fi
  bad=0
  comm -23 <(echo "$L" | grep '^\./' | sort) <(find . -name '*.png' | sort) > .todo
  if [ -s .todo ]; then timeout 600 ssh $O -p "$P" "$H" "cd $R && tar c -T -" < .todo | tar x; fi
  if echo "$L" | grep -q '^END' && [ ! -s .todo ]; then break; fi
  sleep 45
done
echo "$L" | grep '^END'
timeout 120 ssh $O -p "$P" "$H" "cd $R && find . -name '*.png' | sort | xargs sha256sum" < /dev/null > sums
wc -l < sums; sha256sum -c --quiet sums && echo "all match"
