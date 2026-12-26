"""Archives weights, datasets and picked images in the private R2 bucket boterie-studio.

Runs locally, with wrangler logged in to Cloudflare (wrangler comes from the sibling jaime-games
or jaime clone, or set WRANGLER_JS to its bin/wrangler.js). Strategy: AGENTS.md, "R2 archive".

  python studio/scripts/archive-r2.py lora <character> <name> <folder> [--config <yaml>]
      <folder>/out/*.safetensors  -> loras/<character>/<name>/
      the training config         -> loras/<character>/<name>/
      <folder>/{targets,control}  -> datasets/<character>/<name>/dataset.zip
  python studio/scripts/archive-r2.py images <project>/<batch> <file>...
      the picked files and the batch's manifest.csv -> images/<project>/<batch>/
  python studio/scripts/archive-r2.py file <key> <file>
  python studio/scripts/archive-r2.py get <key> <file>

Add --dry-run to print the plan only. Every object is listed in studio/r2-manifest.json (commit it).
An object never changes: a key that already holds other bytes is refused, so use a new name.
Each upload is downloaded again and its SHA-256 compared before it is listed. Safe to run again:
objects already there with the same bytes are not uploaded twice.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "studio/outputs"
MANIFEST = ROOT / "studio/r2-manifest.json"
BUCKET = "boterie-studio"
MAX_BYTES = 300_000_000  # wrangler sends one PUT of at most 315 MB; bigger files need rclone
WORKERS = 2  # wrangler holds a whole file in memory
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9][A-Za-z0-9._-]*)+")
lock = threading.Lock()


def find_wrangler():
    paths = [os.environ.get("WRANGLER_JS")] + [
        ROOT.parent / repo / "node_modules/wrangler/bin/wrangler.js" for repo in ("jaime-games", "jaime")]
    for p in paths:
        if p and Path(p).is_file():
            return str(p)
    sys.exit("wrangler not found: run pnpm install in jaime-games, or set WRANGLER_JS")


def wrangler(*args):
    # run outside the repos, so no wrangler.jsonc is picked up
    return subprocess.run(["node", find_wrangler(), "r2", "object", *args, "--remote"], cwd=tempfile.gettempdir(),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"bucket": BUCKET, "objects": {}}


def record(key, entry):
    with lock:
        data = load()
        data["objects"][key] = entry
        data["objects"] = dict(sorted(data["objects"].items()))
        MANIFEST.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def download(key, dest):
    """True when fetched, False when the key doesn't exist; any other failure raises."""
    r = wrangler("get", f"{BUCKET}/{key}", "--file", str(dest))
    if r.returncode == 0:
        return True
    out = r.stdout + r.stderr
    if "The specified key does not exist" in out:
        return False
    raise RuntimeError(f"get {key} failed:\n{out[-800:]}")


def remote_hash(key):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "object"
        return sha256(dest) if download(key, dest) else None


def archive(key, path):
    size, digest = path.stat().st_size, sha256(path)
    known = load()["objects"].get(key)
    if known:
        if known["sha256"] != digest:
            raise RuntimeError(f"{key} is already archived with other bytes: use a new name")
        return f"already archived  {key}"
    there = remote_hash(key)
    if there and there != digest:
        raise RuntimeError(f"{key} is in the bucket with other bytes: use a new name")
    if not there:
        r = wrangler("put", f"{BUCKET}/{key}", "--file", str(path))
        if r.returncode:
            raise RuntimeError(f"put {key} failed:\n{(r.stdout + r.stderr)[-800:]}")
        if remote_hash(key) != digest:
            raise RuntimeError(f"{key} came back different after the upload")
    source = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name
    record(key, {"bytes": size, "sha256": digest, "source": source, "verified": date.today().isoformat()})
    return f"{'found, verified' if there else 'uploaded, verified'}  {key}"


def make_zip(folder, dest):
    """Same input, same bytes: fixed dates and order, no compression (the pictures are PNG)."""
    files = [f for sub in ("targets", "control") for f in sorted((folder / sub).glob("*")) if f.is_file()]
    if not files:
        sys.exit(f"no dataset under {folder}")
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_STORED) as z:
        for f in files:
            info = zipfile.ZipInfo(f.relative_to(folder).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            z.writestr(info, f.read_bytes())
    return len(files)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lora")
    p.add_argument("character")
    p.add_argument("name")
    p.add_argument("folder", type=Path)
    p.add_argument("--config", type=Path)
    p = sub.add_parser("images")
    p.add_argument("batch")
    p.add_argument("files", nargs="+", type=Path)
    for name in ("file", "get"):
        p = sub.add_parser(name)
        p.add_argument("key")
        p.add_argument("path", type=Path)
    a = ap.parse_args()

    if a.cmd == "get":
        known = load()["objects"].get(a.key)
        if a.path.exists():
            sys.exit(f"{a.path} exists: not overwriting it")
        if a.dry_run:
            return print(f"{a.key} -> {a.path}")
        if not download(a.key, a.path.resolve()):
            sys.exit(f"{a.key} is not in the bucket")
        if not known:
            return print("downloaded, but not in the manifest: hash not checked")
        if sha256(a.path) != known["sha256"]:
            sys.exit("downloaded, but the SHA-256 does NOT match the manifest")
        return print("downloaded, SHA-256 matches the manifest")

    with tempfile.TemporaryDirectory() as tmp:
        if a.cmd == "lora":
            folder, base = a.folder.resolve(), f"{a.character}/{a.name}"
            weights = sorted((folder / "out").glob("*.safetensors"))
            if not weights:
                sys.exit(f"no weights under {folder / 'out'}")
            jobs = [(f"loras/{base}/{w.name}", w) for w in weights]
            if a.config:
                jobs.append((f"loras/{base}/{a.config.name}", a.config.resolve()))
            dataset = Path(tmp) / "dataset.zip"
            print(f"dataset.zip: {make_zip(folder, dataset)} files")
            jobs.append((f"datasets/{base}/dataset.zip", dataset))
        elif a.cmd == "images":
            home = (OUTPUTS / a.batch).resolve()
            files = [f.resolve() for f in a.files]
            if (home / "manifest.csv").is_file():
                files.append(home / "manifest.csv")
            # keep the subfolder: file names repeat across a batch's variants
            jobs = list(dict.fromkeys(
                (f"images/{a.batch}/{f.relative_to(home).as_posix() if f.is_relative_to(home) else f.name}", f)
                for f in files))
        else:
            jobs = [(a.key, a.path.resolve())]

        if len({k for k, _ in jobs}) != len(jobs):
            sys.exit("two files would get the same key")
        for key, path in jobs:
            if not KEY.fullmatch(key):
                sys.exit(f"bad key {key}: plain names only")
            if not path.is_file():
                sys.exit(f"no such file: {path}")
            if path.stat().st_size > MAX_BYTES:
                sys.exit(f"{path} is over {MAX_BYTES // 10**6} MB: use rclone")
        print(f"{len(jobs)} objects, {sum(p.stat().st_size for _, p in jobs) / 1e9:.2f} GB")
        if a.dry_run:
            for key, path in jobs:
                print(f"  {key}  {path.stat().st_size}")
            return
        failed = 0
        with ThreadPoolExecutor(WORKERS) as pool:
            for job in [pool.submit(archive, *j) for j in jobs]:
                try:
                    print(job.result(), flush=True)
                except Exception as e:
                    failed += 1
                    print(f"FAILED  {e}", flush=True)
        if failed:
            sys.exit(f"{failed} of {len(jobs)} failed; run it again to retry")


if __name__ == "__main__":
    main()
