#!/usr/bin/env bash
# On the pod: sends every finished picture, film or sound to the review page as it is drawn, so nothing depends on Marco's computer being awake.
# Usage: nohup bash studio-send.sh <run> <batch folder/model> <token file> <run.log> > send.log 2>&1 &
# Ends with SENT <count> once run.log says EXAM_DONE or "FAILED:" (one failed picture, "FAILED a/...", doesn't end it) and everything has arrived.
RUN=$1; DIR=$2; TOKEN=$3; LOG=$4; URL=${STUDIO_URL:-https://jaime.stream}; SENT=${SENT_LIST:-$PWD/sent-$RUN-$(basename "$DIR").txt}
touch "$SENT"
made() { find "$DIR" -type f \( -name '*.png' -o -name '*.mp4' -o -name '*.webm' -o -name '*.wav' -o -name '*.mp3' -o -name '*.ogg' -o -name '*.flac' -o -name '*.m4a' \) "$@"; }
HEAD=$(mktemp); chmod 600 "$HEAD"; printf 'Authorization: Bearer %s' "$(cat "$TOKEN")" > "$HEAD"  # a file, so the token isn't in the process list
while true; do
  end=$(grep -oE 'EXAM_DONE|FAILED:' "$LOG" 2>/dev/null | tail -1); left=0
  while IFS= read -r f; do
    grep -qxF "$f" "$SENT" && continue
    n=$(basename "$(dirname "$f")"); n=${n#frame-}
    code=$(curl -s -o /dev/null -w '%{http_code}' -m 90 -X PUT -H @"$HEAD" -H 'Content-Type: application/octet-stream' -A studio-send/1 --data-binary @"$f" \
      "$URL/api/studio/runs/$RUN/files/tries/$n/$(basename "$DIR")-$(basename "$f")" < /dev/null)
    case $code in 200|201) echo "$f" >> "$SENT";; *) echo "$(date -u +%T) HTTP $code $f"; left=$((left+1));; esac
  done < <(made -mmin +0.05 | sort)
  if [ -n "$end" ] && [ $left = 0 ] && [ "$(made | wc -l)" = "$(grep -c "^$DIR/" "$SENT")" ]; then break; fi
  sleep 10
done
echo "SENT $(grep -c "^$DIR/" "$SENT")"
