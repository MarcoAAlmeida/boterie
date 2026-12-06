"""Queue ACE-Step 1.5 text-to-music jobs on a running ComfyUI and download the results.

Usage:
  COMFYUI_PASSWORD=... python studio/scripts/audio_batch.py studio/batches/<batch>.json https://<POD>-8188.proxy.runpod.net

Batch file: {"name", "steps", "cfg", "shift", "duration", "lora", "seeds": [...],
             "variants": {"<key>": {"lora_strength": x, "prefix": "..."}},
             "cues": {"<key>": {"tags", "bpm", "key", "timesig"}}}
Every cue runs for every variant and seed. Output: studio/outputs/<name>/<variant>/<cue>_<seed>.mp3,
plus manifest.csv. Re-running skips files already downloaded. Standard library only.
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = {"User-Agent": "Mozilla/5.0 (audio-batch)"}
if os.environ.get("COMFYUI_PASSWORD"):
    H["Authorization"] = "Bearer " + os.environ["COMFYUI_PASSWORD"]


def call(url, body=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **H})
    with urllib.request.urlopen(req, timeout=120) as r:
        b = r.read()
        return b if raw else json.loads(b)


def workflow(cfg, cue, variant, seed, prefix):
    v = cfg["variants"][variant]
    c = cfg["cues"][cue]
    wf = {
        "104": {"class_type": "UNETLoader", "inputs": {"unet_name": cfg["model"], "weight_dtype": "default"}},
        "120": {"class_type": "LoraLoaderModelOnly",
                "inputs": {"model": ["104", 0], "lora_name": cfg["lora"], "strength_model": v["lora_strength"]}},
        "78": {"class_type": "ModelSamplingAuraFlow",
               "inputs": {"model": ["120", 0] if v.get("lora_strength") else ["104", 0], "shift": cfg["shift"]}},
        "105": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "qwen_0.6b_ace15.safetensors",
                "clip_name2": "qwen_1.7b_ace15.safetensors", "type": "ace", "device": "default"}},
        "106": {"class_type": "VAELoader", "inputs": {"vae_name": "ace_1.5_vae.safetensors"}},
        "94": {"class_type": "TextEncodeAceStepAudio1.5", "inputs": {
            "clip": ["105", 0], "tags": v.get("prefix", "") + c["tags"], "lyrics": "[Instrumental]",
            "seed": seed, "bpm": c["bpm"], "duration": cfg["duration"], "timesignature": c.get("timesig", "4"),
            "language": "en", "keyscale": c["key"], "generate_audio_codes": True, "cfg_scale": 2.0,
            "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0}},
        "47": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["94", 0]}},
        "98": {"class_type": "EmptyAceStep1.5LatentAudio", "inputs": {"seconds": cfg["duration"], "batch_size": 1}},
        "3": {"class_type": "KSampler", "inputs": {"model": ["78", 0], "positive": ["94", 0], "negative": ["47", 0],
              "latent_image": ["98", 0], "seed": seed, "steps": cfg["steps"], "cfg": cfg["cfg"],
              "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "18": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["3", 0], "vae": ["106", 0]}},
        "9": {"class_type": "SaveAudioMP3", "inputs": {"audio": ["18", 0], "filename_prefix": prefix, "quality": "V0"}},
    }
    if not v.get("lora_strength"):
        del wf["120"]  # no LoRA file needed on the pod
    return wf


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    base = sys.argv[2].rstrip("/")
    out = ROOT / "studio" / "outputs" / cfg["name"]
    jobs = [(v, c, s) for v in cfg["variants"] for c in cfg["cues"] for s in cfg["seeds"]]
    pending = {}
    for v, c, s in jobs:
        dest = out / v / f"{c}_{s}.mp3"
        if dest.exists():
            continue
        r = call(f"{base}/prompt", {"prompt": workflow(cfg, c, v, s, f"{cfg['name']}/{v}/{c}_{s}")})
        pending[r["prompt_id"]] = (v, c, s, dest)
    print(f"{len(jobs)} jobs, {len(pending)} queued")
    start = time.time()
    rows = []
    while pending:
        time.sleep(10)
        for pid in list(pending):
            h = call(f"{base}/history/{pid}").get(pid)
            if not h:
                continue
            v, c, s, dest = pending.pop(pid)
            if h.get("status", {}).get("status_str") == "error":
                print(f"error {v}/{c}_{s}: {json.dumps(h['status'].get('messages', []))[:400]}")
                continue
            for node in h["outputs"].values():
                for a in node.get("audio", []):
                    q = urllib.parse.urlencode({"filename": a["filename"], "subfolder": a["subfolder"], "type": a["type"]})
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(call(f"{base}/view?{q}", raw=True))
                    rows.append({"file": str(dest.relative_to(out)), "variant": v, "cue": c, "seed": s,
                                 "tags": cfg["variants"][v].get("prefix", "") + cfg["cues"][c]["tags"]})
            print(f"{len(jobs) - len(pending)}/{len(jobs)} done, {int(time.time() - start)} s", flush=True)
    if rows:
        new = not (out / "manifest.csv").exists()
        with (out / "manifest.csv").open("a", newline="", encoding="utf8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            if new:
                w.writeheader()
            w.writerows(rows)
    print(f"done: {out}")


if __name__ == "__main__":
    main()
