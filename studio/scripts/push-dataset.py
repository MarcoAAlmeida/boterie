"""Pushes the LoRA dataset to the pod through ComfyUI's /upload/image endpoint
(the proxy is the only way in; exec-pod can't carry files). Files land in
ComfyUI/input/<subfolder>/; move them to /workspace/lora/dataset on the pod.

Usage: python studio/scripts/push-dataset.py <dataset_dir> <comfy_url> [subfolder]
"""
import sys
import uuid
import json
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (bulk-runner)"}


def upload(base, path, subfolder):
    boundary = uuid.uuid4().hex
    crlf = "\r\n"
    parts = ""
    for k, v in (("overwrite", "true"), ("subfolder", subfolder)):
        parts += f"--{boundary}{crlf}Content-Disposition: form-data; name=\"{k}\"{crlf}{crlf}{v}{crlf}"
    parts += (f"--{boundary}{crlf}Content-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"{crlf}"
              f"Content-Type: application/octet-stream{crlf}{crlf}")
    body = parts.encode() + path.read_bytes() + f"{crlf}--{boundary}--{crlf}".encode()
    req = urllib.request.Request(f"{base}/upload/image", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}", **UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def main():
    src, base = Path(sys.argv[1]), sys.argv[2].rstrip("/")
    sub = sys.argv[3] if len(sys.argv) > 3 else "jah-dataset"
    files = sorted(p for p in src.iterdir() if p.suffix in (".png", ".txt"))
    for p in files:
        print(upload(base, p, sub))
    print(f"uploaded {len(files)} files to input/{sub}")


if __name__ == "__main__":
    main()
