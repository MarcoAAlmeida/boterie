#!/usr/bin/env bash
# On the pod: fetches MiniMax H3 (reference to video), starts ComfyUI, makes each take in turn and sends it to the studio at once.
# VARIANT=fl2va for clips between a first and a last picture (default: ref2va).
# Usage: nohup bash film-run.sh <studio run> <token file> <jobs folder> <plan-sN>... > run.log 2>&1 &
# Jobs folder: <plan-sN>.json (ComfyUI API) and in/*.png. A take lands in out/<plan>/<sN>.mp4. Ends with FILM_DONE <count>, or FAILED: at a dead stop.
RUN=$1; TOKEN=$2; JOBS=$3; shift 3; C=http://127.0.0.1:18188; cd /workspace; M=/opt/comfyui-baked; ok=0
say() { echo "$(date -u +%T) $*"; }
DEST=$M/models VARIANT=${VARIANT:-ref2va} bash fetch-h3.sh > fetch.log 2>&1
tail -3 fetch.log | grep -q "all done" || { say "FAILED: download"; tail -3 fetch.log; exit 1; }
say "models ready"
mkdir -p $M/input && cp "$JOBS"/in/*.png $M/input/
curl -s -m 3 -o /dev/null $C/queue || (cd $M && nohup python3 main.py --listen 127.0.0.1 --port 18188 --fp32-vae > /workspace/comfy.log 2>&1 < /dev/null &)
for i in $(seq 80); do curl -s -m 3 -o /dev/null $C/queue && break; sleep 3; done
curl -s -m 3 -o /dev/null $C/queue || { say "FAILED: ComfyUI didn't start"; tail -5 comfy.log; exit 1; }
HEAD=$(mktemp); chmod 600 "$HEAD"; printf 'Authorization: Bearer %s' "$(cat "$TOKEN")" > "$HEAD"
for t in "$@"; do
  cp "$JOBS"/in/*.png $M/input/   # a later take may bring its pictures while others run
  python3 -c 'import json,sys;print(json.dumps({"prompt":json.load(open(sys.argv[1]))}))' "$JOBS/$t.json" > body.json
  a=$(curl -s -m 60 -H 'Content-Type: application/json' --data-binary @body.json $C/prompt)
  id=$(python3 -c 'import json,sys;print(json.loads(sys.argv[1]).get("prompt_id",""))' "$a" 2>/dev/null)
  [ -n "$id" ] || { say "REFUSED $t: ${a:0:1500}"; continue; }
  say "started $t"
  while true; do
    sleep 5
    st=$(curl -s -m 20 $C/history/$id | python3 -c 'import json,sys
h=json.load(sys.stdin)
for r in h.values():
    s=r["status"]["status_str"]; f=[x for o in r["outputs"].values() for k in o.values() if isinstance(k,list) for x in k if isinstance(x,dict) and x.get("type")=="output" and str(x.get("filename","")).endswith(".mp4")]
    print(s, (f[0]["subfolder"]+"/"+f[0]["filename"]) if f else "-")' 2>/dev/null)
    [ -n "$st" ] && break
    pgrep -f "main.py --listen" > /dev/null || { say "FAILED: ComfyUI died during $t"; tail -5 comfy.log; exit 1; }
  done
  f=${st#* }
  [ "${st%% *}" = success ] && [ "$f" != - ] || { say "TAKE FAILED $t: $st"; tail -5 comfy.log; continue; }
  p=${t%-*}; n=${t##*-}; mkdir -p "out/$p"; cp "$M/output/$f" "out/$p/$n.mp4.part" && mv "out/$p/$n.mp4.part" "out/$p/$n.mp4"; ok=$((ok+1))
  # chained clips: the real last frame of this take is the first picture of the next clip
  [ -f "$JOBS/next-$p" ] && python3 -c 'import av,sys
f=None
for f in av.open(sys.argv[1]).decode(video=0): pass
f.to_image().save(sys.argv[2])' "out/$p/$n.mp4" "$JOBS/in/$(cat "$JOBS/next-$p")" && say "chained to $(cat "$JOBS/next-$p")"
  for i in 1 2 3; do
    code=$(curl -s -o /dev/null -w '%{http_code}' -m 180 -X PUT -H @"$HEAD" -H 'Content-Type: video/mp4' -A studio-send/1 --data-binary @"out/$p/$n.mp4" "https://jaime.stream/api/studio/runs/$RUN/files/tries/$p/take-$n.mp4")
    case $code in 200|201) break;; esac; sleep 5
  done
  say "TAKE $t $(stat -c %s "out/$p/$n.mp4") bytes, studio HTTP $code"
done
say "FILM_DONE $ok"
