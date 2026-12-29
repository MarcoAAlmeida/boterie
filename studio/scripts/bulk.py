"""Bulk generation against a running ComfyUI (runs on my machine).

Usage:
  python studio/scripts/bulk.py studio/batches/jah-explore-1.json https://<POD_ID>-8188.proxy.runpod.net
  python studio/scripts/bulk.py <batch.json> <url> --dry-run   # print the plan and image count only

What it does:
  1. Reads the batch file: models x concepts x batches_per_cell. A "model"
     entry may carry a "style" string added after the prefix, so one
     checkpoint can appear twice with two styles; "negative" overrides the
     batch negative for that entry; "denoise" (img2img) and "ipa_weight"
     (IP-Adapter) set those nodes. A batch "reference" image is uploaded to
     ComfyUI first and fed to the LoadImage node. A concept "reference2" goes to
     the LoadImage titled "Image 2" (Qwen edit's second input).
  2. Fills studio/workflows/<workflow> (API format) per job: checkpoint, CFG,
     prompts (SFW prefix + concept, @jah negative), size, random seed.
  3. Queues every job on ComfyUI (/prompt), waits on /history, downloads each
     image from /view into studio/outputs/<name>/<model>/<concept>/, where
     name is "<project>/<batch>" (e.g. "last-fare/last-fare-chars-1") so outputs group by project.
  4. Writes manifest.csv (file, model, concept, seed, prompt) and one contact
     sheet per model/concept (needs Pillow; skipped if missing).
Re-running skips jobs whose images are already downloaded (resume after a drop).
Standard library only, except Pillow for contact sheets.
"""
import csv
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# The RunPod proxy (Cloudflare) answers 403 to urllib's default User-Agent.
UA = {"User-Agent": "Mozilla/5.0 (bulk-runner)"}
# ComfyUI images 2.x put a password proxy on 8188: pass the pod's COMFYUI_PASSWORD in the env.
if os.environ.get("COMFYUI_PASSWORD"):
    UA["Authorization"] = "Bearer " + os.environ["COMFYUI_PASSWORD"]


def http_json(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **UA})
    for tries in range(1 if data else 60):  # reading may be repeated: a dropped tunnel must not end a long run
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError:
            raise
        except OSError:
            if data or tries == 59:
                raise
            time.sleep(10)


def upload_image(base, path):
    """POST a local image to ComfyUI's /upload/image; returns the stored name.
    The name includes the two parent folders: two references with the same file name
    (nina/ref.png, aurelio/ref.png; qasr/drill/master.png, dunes/drill/master.png) would
    otherwise overwrite each other on the pod, and jobs would edit the wrong image."""
    boundary = uuid.uuid4().hex
    data = Path(path).read_bytes()
    crlf = "\r\n"
    head = (f"--{boundary}{crlf}Content-Disposition: form-data; name=\"overwrite\"{crlf}{crlf}true{crlf}"
            f"--{boundary}{crlf}Content-Disposition: form-data; name=\"image\"; filename=\"{Path(path).parent.parent.name}-{Path(path).parent.name}-{Path(path).name}\"{crlf}"
            f"Content-Type: image/png{crlf}{crlf}")
    body = head.encode() + data + f"{crlf}--{boundary}--{crlf}".encode()
    req = urllib.request.Request(f"{base}/upload/image", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}", **UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["name"]


def build_jobs(cfg):
    rng = random.Random(cfg.get("seed_base", 20261116))
    # "seed": N uses one fixed seed for every job (to re-create a sheet you liked).
    # "same_seeds": true gives every model the same seed per concept/batch,
    # so rows differ only by the model (fair A/B comparisons).
    shared = {(c, b): rng.randrange(1, 2**32) for c in cfg["concepts"]
              for b in range(cfg["batches_per_cell"])} if cfg.get("same_seeds") else None
    jobs = []
    for mkey in cfg["models"]:
        for ckey, concept in cfg["concepts"].items():
            # a concept is a prompt string, or {"text": ..., "reference": image} for a per-concept
            # img2img / IP-Adapter source
            ctext = concept["text"] if isinstance(concept, dict) else concept
            for b in range(cfg["batches_per_cell"]):
                jobs.append({"model": mkey, "concept": ckey, "batch": b,
                             "reference": concept.get("reference") if isinstance(concept, dict) else None,
                             "reference2": concept.get("reference2") if isinstance(concept, dict) else None,
                             "reference3": concept.get("reference3") if isinstance(concept, dict) else None,
                             "seed": cfg["seed"] if "seed" in cfg else shared[(ckey, b)] if shared else rng.randrange(1, 2**32),
                             "positive": cfg["prefix"] + cfg["models"][mkey].get("style", "") + ctext})
    return jobs


def fill(wf_template, cfg, job, ref_name=None, ref2_name=None, ref3_name=None):
    wf = json.loads(json.dumps(wf_template))
    m = cfg["models"][job["model"]]
    for node in wf.values():
        ct, inp = node["class_type"], node["inputs"]
        title = node.get("_meta", {}).get("title", "")
        if ct == "CheckpointLoaderSimple":
            inp["ckpt_name"] = m["ckpt"]
        elif ct == "CLIPTextEncode":
            inp["text"] = job["positive"] if title == "Positive" else m.get("negative", cfg["negative"])
        elif ct == "TextEncodeQwenImageEditPlus":
            # Qwen-Image-Edit: positive carries the instruction; the negative stays empty (cfg 1)
            inp["prompt"] = job["positive"] if title == "Positive" else m.get("negative", cfg.get("negative", ""))
        elif ct == "MiniMaxH3ImageConditioning":  # H3-Image: prompt and size live in one node
            inp.update(prompt=job["positive"], width=cfg["width"], height=cfg["height"])
        elif ct in ("EmptyLatentImage", "EmptySD3LatentImage"):  # SD3 kind: 16-channel latents (Qwen-Image)
            inp.update(width=cfg["width"], height=cfg["height"], batch_size=cfg["batch_size"])
        elif ct == "KSampler":
            inp.update(seed=job["seed"], steps=cfg["steps"], cfg=m["cfg"],
                       sampler_name=cfg["sampler"], scheduler=cfg["scheduler"],
                       denoise=m.get("denoise", 1.0))
        elif ct == "RepeatLatentBatch":
            inp["amount"] = cfg["batch_size"]
        elif ct == "LoadImage" and title == "Image 2":
            # second input for Qwen edit (a dress photo or a pose skeleton): concept "reference2"
            inp["image"] = ref2_name
        elif ct == "LoadImage" and title == "Image 3":  # details, such as faces and hands: concept "reference3"
            inp["image"] = ref3_name
        elif ct == "LoadImage" and ref_name:
            inp["image"] = ref_name
        elif ct == "LoraLoader" and title == "LoRA 2":
            # second LoRA for stacking (workflow sdxl-lora2): "lora2" + "lora2_strength"
            inp.update(lora_name=m.get("lora2", m.get("lora")), strength_model=m.get("lora2_strength", 0.0),
                       strength_clip=m.get("lora2_strength", 0.0))
        elif ct == "LoraLoader" and "lora" in m:
            inp.update(lora_name=m["lora"], strength_model=m["lora_strength"],
                       strength_clip=m["lora_strength"])
        elif ct == "LoraLoaderModelOnly" and title == "Character LoRA":
            # a character LoRA on top of Lightning (workflow qwen-edit-2511-charlora): "char_lora" + "char_lora_strength"
            inp.update(lora_name=m.get("char_lora", inp["lora_name"]), strength_model=m.get("char_lora_strength", 1.0))
        elif ct == "ControlNetApplyAdvanced":  # stick figures (workflow sdxl-lora-openpose): 0 turns them off
            inp["strength"] = m.get("control_strength", inp["strength"])
        elif ct == "IPAdapterAdvanced":
            inp["weight"] = m.get("ipa_weight", inp["weight"])
            inp.update(m.get("ipa", {}))
        elif ct == "SaveImage":
            inp["filename_prefix"] = f"{cfg['name']}/{job['model']}/{job['concept']}"
    return wf


def contact_sheets(out_dir, rows):
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed; skipping contact sheets")
        return
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["concept"]), []).append(out_dir / r["file"])
    for (m, c), files in groups.items():
        ims = [Image.open(f).convert("RGB") for f in files if f.exists()]
        if not ims:
            continue
        w, h = ims[0].size
        s = 256 / w
        tw, th = int(w * s), int(h * s)
        cols = min(len(ims), 10)
        rows_n = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (tw * cols, th * rows_n), "white")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        sheet.save(out_dir / f"sheet-{m}-{c}.jpg", quality=85)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cfg = json.loads(Path(sys.argv[1]).read_text())
    base = sys.argv[2].rstrip("/")
    dry = "--dry-run" in sys.argv
    jobs = build_jobs(cfg)
    total = len(jobs) * cfg["batch_size"]
    print(f"{len(jobs)} jobs, {total} images")
    if dry:
        return
    wf_template = json.loads((ROOT / cfg["workflow"]).read_text())
    out_dir = ROOT / "studio" / "outputs" / cfg["name"]
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = out_dir / "manifest.csv"
    rows = list(csv.DictReader(manifest.open())) if manifest.exists() else []
    done = {(r["model"], r["concept"], int(r["batch"])) for r in rows}

    ref_name = upload_image(base, ROOT / cfg["reference"]) if cfg.get("reference") else None
    uploaded = {}  # per-concept references, uploaded once each
    client = str(uuid.uuid4())
    pending = {}
    for job in jobs:
        if (job["model"], job["concept"], job["batch"]) in done:
            continue
        ref = ref_name
        if job["reference"]:
            if job["reference"] not in uploaded:
                uploaded[job["reference"]] = upload_image(base, ROOT / job["reference"])
            ref = uploaded[job["reference"]]
        ref2 = None
        if job["reference2"]:
            if job["reference2"] not in uploaded:
                uploaded[job["reference2"]] = upload_image(base, ROOT / job["reference2"])
            ref2 = uploaded[job["reference2"]]
        ref3 = None
        if job["reference3"]:
            if job["reference3"] not in uploaded:
                uploaded[job["reference3"]] = upload_image(base, ROOT / job["reference3"])
            ref3 = uploaded[job["reference3"]]
        r = http_json(f"{base}/prompt", {"prompt": fill(wf_template, cfg, job, ref, ref2, ref3), "client_id": client, "front": cfg.get("front", False)})
        pending[r["prompt_id"]] = job
    print(f"queued {len(pending)} jobs ({len(jobs) - len(pending)} already done)")

    start = time.time()
    with manifest.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "model", "concept", "batch", "seed", "prompt"])
        if not rows:
            w.writeheader()
        while pending:
            time.sleep(5)
            for pid in list(pending):
                h = http_json(f"{base}/history/{pid}").get(pid)
                if not h:
                    continue
                job = pending.pop(pid)
                status = h.get("status", {}).get("status_str")
                if status != "success":
                    print(f"FAILED {job['model']}/{job['concept']} #{job['batch']}: {status}")
                    continue
                sub = out_dir / job["model"] / job["concept"]
                sub.mkdir(parents=True, exist_ok=True)
                for o in h["outputs"].values():
                    for im in o.get("images", []):
                        q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                        dest = sub / im["filename"]
                        for tries in range(60):
                            try:
                                with urllib.request.urlopen(urllib.request.Request(f"{base}/view?{q}", headers=UA), timeout=120) as r:
                                    data = r.read()
                                break
                            except OSError:
                                if tries == 59:
                                    raise
                                time.sleep(10)
                        dest.write_bytes(data)
                        row = {"file": str(dest.relative_to(out_dir)).replace("\\", "/"), "model": job["model"],
                               "concept": job["concept"], "batch": job["batch"], "seed": job["seed"],
                               "prompt": job["positive"]}
                        w.writerow(row)
                        rows.append(row)
                fh.flush()
            n_done = len(jobs) - len(pending)
            print(f"\r{n_done}/{len(jobs)} jobs, {time.time() - start:.0f}s", end="", flush=True)
    print()
    contact_sheets(out_dir, rows)
    print(f"done: {len(rows)} images in {out_dir}")


if __name__ == "__main__":
    main()
