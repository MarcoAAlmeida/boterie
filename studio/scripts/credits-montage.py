"""Build the image montage that plays behind the end credits (colour master).

Usage (needs Pillow and imageio-ffmpeg, e.g. in a throwaway venv):
  python studio/scripts/credits-montage.py studio/credits/last-fare.json out.mp4

The video stays in colour: the player greys it out in CSS, e.g.
  video.credits-bg { filter: grayscale(1) brightness(0.45) contrast(0.8); }

Config (paths relative to "src"):
  src, exclude   every image under src (png/jpg/webp) except these top folders, batches in the
                 order they were made (oldest file first), files by name inside a batch,
                 exact duplicate files played once;
  fps            main reel speed (images per second), each image fitted whole on black;
  finale.images  played after the reel, in this order, full frame, "hold" s each, slow zoom
                 to "zoom"; left out of the main reel;
  finale.star    the last picture: "hold" s, eased push-in to "zoom" toward "focus" (x, y as
                 fractions of the picture), then "rest" s still.
  fade_out       optional {start, duration} fade to black; length: optional cut (s).
Output: 1920x1080, 24 fps, H.264 yuv420p.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageOps

EXT = {".png", ".jpg", ".jpeg", ".webp"}
W, H, FPS = 1920, 1080, 24


def cover(im):
    """Scale so the picture fills the frame (crop later)."""
    s = max(W / im.width, H / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def zoom_frame(big, z, fx, fy):
    """Crop a W/z x H/z window from the covered picture, centred on (fx, fy) and clamped."""
    cw, ch = W / z, H / z
    cx = min(max(fx * big.width, cw / 2), big.width - cw / 2)
    cy = min(max(fy * big.height, ch / 2), big.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return big.resize((W, H), Image.BICUBIC, box=box)


def ease(t):
    return t * t * (3 - 2 * t)


def main():
    cfg_path, out = sys.argv[1], sys.argv[2]
    cfg = json.loads(Path(cfg_path).read_text(encoding="utf8"))
    src = Path(cfg["src"])
    fin = cfg.get("finale", {})
    special = {(src / p).resolve() for p in fin.get("images", [])}
    if fin.get("star"):
        special.add((src / fin["star"]["image"]).resolve())

    batches = {}
    for p in src.rglob("*"):
        if p.suffix.lower() in EXT and p.is_file() and p.resolve() not in special:
            batch = p.relative_to(src).parts[0]
            if batch not in cfg.get("exclude", []):
                batches.setdefault(batch, []).append(p)
    order = sorted(batches, key=lambda b: min(f.stat().st_mtime for f in batches[b]))
    files, seen = [], set()
    for f in (f for b in order for f in sorted(batches[b])):
        h = hashlib.md5(f.read_bytes()).hexdigest()
        if h not in seen:  # exact copies (e.g. a LoRA's repeated control image) read as a still
            seen.add(h)
            files.append(f)
    rep = round(FPS / cfg["fps"])
    print(f"reel: {len(files)} images from {len(order)} batches, {len(files) * rep / FPS:.0f} s")

    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-preset", "medium", "-movflags", "+faststart"]
    if cfg.get("fade_out"):  # fade to black: {"start": s, "duration": s}
        cmd += ["-vf", f"fade=t=out:st={cfg['fade_out']['start']}:d={cfg['fade_out']['duration']}"]
    if cfg.get("length"):  # cut the video here (s)
        cmd += ["-t", str(cfg["length"])]
    cmd.append(out)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    def put(b):
        try:
            proc.stdin.write(b)
        except BrokenPipeError:  # ffmpeg reached "length" and stopped reading: the rest is cut anyway
            pass

    for i, f in enumerate(files):
        try:
            im = Image.open(f).convert("RGB")
        except Exception as e:  # a broken file shouldn't stop the reel
            print("skip", f, e)
            continue
        im = ImageOps.contain(im, (W, H), Image.LANCZOS)
        frame = Image.new("RGB", (W, H))
        frame.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        b = frame.tobytes()
        for _ in range(rep):
            put(b)
        if i % 100 == 0:
            print(f"{i}/{len(files)}", flush=True)

    for p in fin.get("images", []):
        big = cover(Image.open(src / p).convert("RGB"))
        n = round(fin["hold"] * FPS)
        for k in range(n):
            put(zoom_frame(big, 1 + (fin["zoom"] - 1) * k / n, 0.5, 0.5).tobytes())
    if fin.get("star"):
        s = fin["star"]
        big = cover(Image.open(src / s["image"]).convert("RGB"))
        n = round(s["hold"] * FPS)
        fx, fy = s["focus"]
        for k in range(n):
            t = ease(k / (n - 1))
            # drift the centre from the middle to the focus while pushing in
            put(zoom_frame(big, 1 + (s["zoom"] - 1) * t, 0.5 + (fx - 0.5) * t, 0.5 + (fy - 0.5) * t).tobytes())
        last = zoom_frame(big, s["zoom"], fx, fy).tobytes()
        for _ in range(round(s.get("rest", 0) * FPS)):
            put(last)
    try:
        proc.stdin.close()
    except BrokenPipeError:
        pass
    proc.wait()
    print("done:", out)


if __name__ == "__main__":
    main()
