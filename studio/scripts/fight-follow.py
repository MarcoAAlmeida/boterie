"""Cuts a vertical film (1080x1920) out of a fight recorded with fight-record.py --track: a camera that follows one fighter, at the picture's full height.

Usage: python studio/scripts/fight-follow.py <recording.mp4> <out.mp4> <1 or 2: who to follow>
The whole fight plays in a small window in the top right corner. <recording>.json, beside the film, says where the fighter is; its "start" is the
film's frame of the first position. The camera glides: it averages her place over about half a second, but never lets her get far from the middle.
The sound is copied as it is. Needs PyAV.
"""
import json
import sys
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

import made

W, H, SMALL, EDGE = 1080, 1920, (540, 304), 28
GLIDE, LOOSE = 12, 100  # ticks; pixels of the 1920 wide recording


def camera(x, half, wide):
    """Where the middle of the picture is at every tick"""
    k = np.exp(-(np.arange(-3 * GLIDE, 3 * GLIDE + 1) / GLIDE) ** 2 / 2)
    glide = lambda v: np.convolve(np.pad(v, 3 * GLIDE, "edge"), k / k.sum(), "valid")
    c = np.clip(glide(x), x - LOOSE, x + LOOSE)
    k = np.exp(-(np.arange(-3 * GLIDE, 3 * GLIDE + 1) / 4) ** 2 / 2)  # rounds the corners the limit makes
    return np.clip(glide(c), half, wide - half)


def main(source, out, who):
    track = json.loads(Path(source).with_suffix(".json").read_text())
    col = track["columns"].index(f"x{who}")
    with av.open(source) as i, av.open(out, "w", options={"movflags": "faststart"}) as o:
        v, a = i.streams.video[0], i.streams.audio[0]
        v.thread_type = "AUTO"
        wide, high = v.width, v.height
        part = high * W / H
        middle = camera(np.array([r[col] for r in track["rows"]]) * wide, part / 2, wide)
        new = o.add_stream("libx264", rate=60, options={"crf": "19", "preset": "veryfast", "maxrate": "7000k", "bufsize": "14000k"})
        new.width, new.height, new.pix_fmt, new.codec_context.time_base = W, H, "yuv420p", v.time_base
        sound, n = o.add_stream_from_template(a), 0
        for p in i.demux(a, v):
            if p.stream is a:
                if p.dts is not None:
                    p.stream = sound
                    o.mux(p)
                continue
            for f in p.decode():
                im = f.to_image()
                left = middle[min(max(n - track["start"], 0), len(middle) - 1)] - part / 2
                screen = im.resize((W, H), Image.BICUBIC, box=(left, 0, left + part, high))
                x = W - SMALL[0] - EDGE
                ImageDraw.Draw(screen).rectangle((x - 4, EDGE - 4, x + SMALL[0] + 3, EDGE + SMALL[1] + 3), fill="black")
                screen.paste(im.resize(SMALL, Image.BILINEAR), (x, EDGE))
                g = av.VideoFrame.from_image(screen)
                g.pts, g.time_base, n = f.pts, f.time_base, n + 1
                o.mux(new.encode(g))
        o.mux(new.encode(None))
    made.note(out, parts=[(source, None, "the recorded fight")])


if __name__ == "__main__":
    main(*sys.argv[1:4])
