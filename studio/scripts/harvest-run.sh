#!/usr/bin/env bash
# Copies checkpoints and test images of a train-then-test run (studio/training/train-then-test.sh) here until the test ends,
# and keeps Windows awake meanwhile. Safe to run again: files already here with the right size are skipped.
# Usage: bash studio/scripts/harvest-run.sh <host> <port> <lora name> <project> <test batch prefix>
set -u
H=root@$1; P=$2; N=$3; D=studio/outputs/$4/lora-$N/out; T=studio/outputs/$4/$5
O="-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=20"
mkdir -p "$D/samples"
powershell.exe -NoProfile -Command "Add-Type -Namespace W -Name P -MemberDefinition '[DllImport(\"kernel32.dll\")] public static extern uint SetThreadExecutionState(uint f);'; for(\$i=0;\$i -lt 420;\$i++){ [void][W.P]::SetThreadExecutionState([uint32]2147483649); if(-not (Get-Process -Id $(cat /proc/$$/winpid) -ErrorAction SilentlyContinue)){break}; Start-Sleep 50 }" > /dev/null 2>&1 &
AWAKE=$!; trap 'kill $AWAKE 2>/dev/null' EXIT
bad=0
while true; do
  l=$(timeout 60 ssh $O -p "$P" "$H" "cd /workspace/lora-out/$N && find . -maxdepth 1 -name '*.safetensors' -size +1M -mmin +1 -printf '%P %s\n'; find samples -maxdepth 1 -name '*.jpg' -printf '%p %s\n'; echo \"END \$(grep -oE '[0-9]+/[0-9]+ \[[^,]*' /workspace/train.log | tail -1) \$(tail -1 /workspace/after.log)\"" < /dev/null 2>/dev/null)
  if [ -z "$l" ]; then
    bad=$((bad+1)); echo "$(date -u +%T) unreachable $bad"; [ $bad -ge 8 ] && { echo POD_UNREACHABLE; exit 1; }; sleep 60; continue
  fi
  bad=0
  while read -r f s; do
    [ "$(stat -c %s "$D/$f" 2>/dev/null)" = "$s" ] && continue
    timeout 900 scp -q $O -P "$P" "$H:/workspace/lora-out/$N/$f" "$D/$f" < /dev/null && echo "$(date -u +%T) got $f"
  done < <(echo "$l" | grep -v ^END)
  e=$(echo "$l" | grep ^END)
  case "$e" in
    *TEST_DONE*|*"NO CHECKPOINT"*)
      echo "$e"; timeout 900 ssh $O -p "$P" "$H" "cd /workspace/boterie && tar cf - $T*" < /dev/null | tar xf -
      find $T* -name '*.png' | wc -l; echo HARVESTED; exit 0;;
  esac
  sleep 240
done
