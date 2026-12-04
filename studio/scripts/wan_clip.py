"""Wan 2.2 image-to-video clips against a running ComfyUI (runs on my machine, over the SSH tunnel).
Saves every frame as PNG, ready for sprite-studio's Video -> Sheet (drop the folder in).

Usage:
  python studio/scripts/wan_clip.py studio/batches/<clips>.json http://127.0.0.1:18188 [--dry-run]

Batch file: {"name", "workflow", "width", "height", "frames" (4n+1), "negative",
             "clips": {"<clip>": {"start": <png>, "prompt": <text>, "seeds": [..]}}}
A clip may override "workflow" and "frames", and add "end": <png> (last frame, for
studio/workflows/wan22-flf.api.json: the clip returns to that pose).
Frames land in studio/outputs/<name>/<clip>-s<seed>/. A clip folder that already has frames is
skipped (resume after a drop). Workflow: studio/workflows/wan22-i2v.api.json (after
sprite-studio's tools/wan_gen.py: two experts, lightx2v 4 steps, 2 per expert, cfg 1, shift 5).
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bulk import ROOT, UA, http_json, upload_image  # noqa: E402


def fill(wf_template, cfg, clip, seed, start_name, end_name=None):
    wf = json.loads(json.dumps(wf_template))
    for node in wf.values():
        ct, inp, title = node["class_type"], node["inputs"], node.get("_meta", {}).get("title", "")
        if ct == "CLIPTextEncode":
            inp["text"] = clip["prompt"] if title == "Positive" else cfg["negative"]
        elif ct == "LoadImage":
            inp["image"] = end_name if title == "End" else start_name
        elif ct in ("WanImageToVideo", "WanFirstLastFrameToVideo"):
            inp.update(width=cfg["width"], height=cfg["height"], length=clip.get("frames", cfg["frames"]))
        elif ct == "KSamplerAdvanced" and inp["add_noise"] == "enable":
            inp["noise_seed"] = seed
        elif ct == "SaveImage":
            inp["filename_prefix"] = f"{cfg['name']}/{clip['key']}-s{seed}"
    return wf


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    base = sys.argv[2].rstrip("/")
    jobs = [(k, c, s) for k, c in cfg["clips"].items() for s in c["seeds"]]
    print(f"{len(jobs)} clips of {cfg['frames']} frames at {cfg['width']}x{cfg['height']}")
    if "--dry-run" in sys.argv:
        return
    templates = {}
    out_dir = ROOT / "studio" / "outputs" / cfg["name"]
    uploaded = {}
    for key, clip, seed in jobs:
        dest = out_dir / f"{key}-s{seed}"
        if dest.exists() and any(dest.glob("*.png")):
            print(f"skip {dest.name} (already has frames)")
            continue
        for img in filter(None, (clip["start"], clip.get("end"))):
            if img not in uploaded:
                uploaded[img] = upload_image(base, ROOT / img)
        wf_path = clip.get("workflow", cfg["workflow"])
        if wf_path not in templates:
            templates[wf_path] = json.loads((ROOT / wf_path).read_text())
        wf = fill(templates[wf_path], cfg, dict(clip, key=key), seed, uploaded[clip["start"]],
                  uploaded.get(clip.get("end")))
        pid = http_json(f"{base}/prompt", {"prompt": wf})["prompt_id"]
        t0 = time.time()
        while True:
            time.sleep(5)
            h = http_json(f"{base}/history/{pid}").get(pid)
            if h:
                break
            print(f"\r{key} seed {seed}: {time.time() - t0:.0f}s", end="", flush=True)
        print()
        if h.get("status", {}).get("status_str") != "success":
            print(f"FAILED {key} seed {seed}: {json.dumps(h.get('status'))[:800]}")
            continue
        dest.mkdir(parents=True, exist_ok=True)
        n = 0
        for o in h["outputs"].values():
            for im in o.get("images", []):
                q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                with urllib.request.urlopen(urllib.request.Request(f"{base}/view?{q}", headers=UA), timeout=120) as r:
                    (dest / im["filename"]).write_bytes(r.read())
                n += 1
        print(f"{key} seed {seed}: {n} frames in {time.time() - t0:.0f}s -> {dest}")


if __name__ == "__main__":
    main()
