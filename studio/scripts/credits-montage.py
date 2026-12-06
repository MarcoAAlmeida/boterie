"""Build the greyed-out image montage that plays behind the end credits.

Usage (needs Pillow and imageio-ffmpeg, e.g. in a throwaway venv):
  python studio/scripts/credits-montage.py studio/outputs/last-fare out.mp4 [--fps 6] [--size 1920x1080]
      [--exclude refs] [--level 0.45] [--colour]

Every image under the folder (png/jpg/webp), batches in the order they were made (oldest file
first), files by name inside a batch. Each image is one frame, fitted whole on black, turned
grey and dimmed ("level" = brightness kept), so text can scroll over it. H.264, yuv420p.
"""
import argparse
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageEnhance, ImageOps

EXT = {".png", ".jpg", ".jpeg", ".webp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=6)
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--exclude", nargs="*", default=["refs"])
    ap.add_argument("--level", type=float, default=0.45)
    ap.add_argument("--colour", action="store_true", help="keep colour (for checking)")
    a = ap.parse_args()
    W, H = map(int, a.size.split("x"))

    batches = {}
    for p in Path(a.src).rglob("*"):
        if p.suffix.lower() in EXT and p.is_file():
            batch = p.relative_to(a.src).parts[0]
            if batch not in a.exclude:
                batches.setdefault(batch, []).append(p)
    order = sorted(batches, key=lambda b: min(f.stat().st_mtime for f in batches[b]))
    files = [f for b in order for f in sorted(batches[b])]
    print(f"{len(files)} images from {len(order)} batches, {len(files) / a.fps:.0f} s at {a.fps:g} fps")

    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-preset", "medium", "-r", "24", "-movflags", "+faststart", a.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, f in enumerate(files):
        try:
            im = Image.open(f).convert("RGB")
        except Exception as e:  # a broken file shouldn't stop the reel
            print("skip", f, e)
            continue
        im = ImageOps.contain(im, (W, H), Image.LANCZOS)
        if not a.colour:
            im = ImageOps.grayscale(im).convert("RGB")
            im = ImageEnhance.Contrast(im).enhance(0.8)
        im = ImageEnhance.Brightness(im).enhance(a.level)
        frame = Image.new("RGB", (W, H))
        frame.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        proc.stdin.write(frame.tobytes())
        if i % 100 == 0:
            print(f"{i}/{len(files)}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done:", a.out)


if __name__ == "__main__":
    main()
