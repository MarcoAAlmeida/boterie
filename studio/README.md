# studio

My notes for generating character art on RunPod. AGENTS.md has the rules and
the runbook; this file holds what I learn along the way.

## RunPod MCP tools worth knowing

Found on the hosted server (https://mcp.runpod.io/) on 2026-11-16.

| Tool | What for |
| --- | --- |
| list-pods / get-pod | What's running, pod status, ports |
| create-pod | Rent a pod (run describe-tool create-pod for the full schema first) |
| pod-action | Start / stop a pod |
| delete-pod | Terminate (deletes container and volume disk) |
| list-network-volumes | Should be empty for us |
| list-gpu-types / get-gpu-type | Price, and stock with include=AVAILABILITY, product=POD, cloud=COMMUNITY |
| get-capacity | Stock per host CUDA version |
| list-public-templates | Official templates (ComfyUI is source=official) |
| list-secrets | Secret names (values are never returned) |
| get-ssh-keys / update-ssh-keys | SSH public keys put on new pods (update replaces the whole set) |
| list-billing / list-pod-billing | Spend per hour/day/month |
| exec-pod / stream-pod-logs | Run a command / read logs on a pod |
| read-guide / search-docs | RunPod's own playbooks and docs |

The `runpod-docs` MCP (https://docs.runpod.io/mcp) has search_runpod_documentation.

## Facts learned

- 2026-11-16: the official ComfyUI template comes in two variants. Pick the one
  that matches the host CUDA in stock:
  - "ComfyUI - CUDA 12.8", id `cw3nka7d08`
  - "ComfyUI - CUDA 13.0", id `wgd3p4n4o6`

  Both use image `runpod/comfyui:1.3.3-comfyuiv0.30.0-cuda*`, a 150 GB
  container disk, and a 50 GB volume at /workspace.
- Stock changes by the hour. On 2026-11-15, Community 4090s were out and
  4080 SUPERs (16 GB, USD 0.28/h) were available.
- RunPod no longer accepts new Community Cloud hosts; existing capacity stays
  (docs.runpod.io/pods/choose-a-pod). So Community stock can only shrink.
- Prices are fixed list prices, not an auction: scarcity shows up as NONE
  stock, not as a higher price. Stock is per GPU type × cloud × host CUDA
  version × data center.
- 2026-11-16: every create that used the ComfyUI template (which adds a
  host-local volume disk, `mounts.persistent`, marked deprecated in the API)
  failed with "no instances available", 9 times on 8 GPU types. The first
  create without a template and without a volume disk succeeded at once. So:
  create from the image directly, container disk only (80 GB), and pass
  `dataCenterIds` from the stock read. Working body:
  image runpod/comfyui:1.3.3-comfyuiv0.30.0-cuda13.0, ports 8188/http,
  8080/http, 22/tcp, disk 80, startSsh true, gpu.minCudaVersion 13.0.
- The image puts ComfyUI at /workspace/runpod-slim/ComfyUI; checkpoints go in
  models/checkpoints/ under it. Illustrious (6.9 GB) downloads in about 2 min.
- exec-pod (MCP) runs commands in the pod without SSH.
- 2026-11-16: a Community 4090 host booted with a broken GPU: nvidia-smi saw
  it, but torch failed with "CUDA unknown error" and ComfyUI exited. Right
  after every create, run a CUDA check before downloading anything:
  `cd /workspace/runpod-slim/ComfyUI && .venv-cu128/bin/python -c "import torch; print(torch.cuda.get_device_name(0))"`
  If it fails, stop the pod and get another one.
- Secrets are referenced in pod env as `{{ RUNPOD_SECRET_<name> }}`.
- 2026-11-17: moving files without SSH: push to the pod with ComfyUI's
  /upload/image (any file type, `subfolder` field; lands in ComfyUI/input/),
  pull with /view?type=output&subfolder=...&filename=... after copying into
  ComfyUI/output/. Works for .safetensors; check with sha256sum both sides.
- After installing a custom node, restart ComfyUI: kill the `python main.py`
  started by /start.sh and relaunch it from ComfyUI/ with
  `.venv-cu128/bin/python main.py --listen 0.0.0.0 --port 8188 --enable-cors-header`.
  New LoRA files are picked up without a restart.
- /upload/image refuses bodies over 100 MB. Bigger files (a 228 MB LoRA): `split -b 90M -d file part.`
  locally, upload each part, then `cat part.* > models/loras/<name>` on the pod and compare sha256.
- A40 speeds: SDXL batch of 4 at 832x1216, 28 steps, about 22-27 s; LoRA
  training (rank 16, batch 2, 1024 px) about 2.35 s/step.
- Background jobs (training) log to their own file, not the console log tab:
  watch with `ssh <pod-ssh-user>@ssh.runpod.io` then `tail -f <log>`.

## Reviewing pictures on jaime.stream/studio

Any batch of `bulk.py` (faces, costume sheets, covers) can be a run there, not only a fighter's frames.

1. `studio-run.py pictures <run> "<title>" <batch.json> [...]`, before the pod: it checks the names and
   puts the references there. A concept is a group; a model is a variant, and its `"label"` (such as
   the LoRA strength) is on every picture.
2. On the pod, `studio-send.sh` once per model folder. Pictures already here: `studio-run.py send <run> <batch>/<model>`.
3. `studio-run.py marks <run> [out.json]`: each picture has its own verdict and note
   (`picture/<group>/<file>`), and each group a note (`group/<id>`).
