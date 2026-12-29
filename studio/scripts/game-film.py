"""Turns a finished film into the format Pulp Fight plays (VP9 and Opus, 1280 wide). Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/game-film.py <film.mp4> <out.webm>
"""
import sys

import av

src, out = av.open(sys.argv[1]), av.open(sys.argv[2], "w")
v, a = src.streams.video[0], src.streams.audio[0]
v.thread_type = "AUTO"
w = out.add_stream("libvpx-vp9", rate=v.average_rate, options={"crf": "33", "b": "0", "deadline": "good", "cpu-used": "5", "row-mt": "1", "tile-columns": "2", "threads": "3", "g": "96"})
w.width, w.height, w.pix_fmt = 1280, round(1280 * v.height / v.width / 2) * 2, "yuv420p"
o = out.add_stream("libopus", rate=48000, options={"b": "128000"})
o.layout = "stereo"
fix = av.AudioResampler("flt", "stereo", 48000, frame_size=960)
n = 0
for p in src.demux(v, a):
    for f in p.decode():
        if isinstance(f, av.VideoFrame):
            n += 1
            f = f.reformat(w.width, w.height, "yuv420p")
            f.pict_type = 0
            out.mux(w.encode(f))
        else:
            for g in fix.resample(f):
                out.mux(o.encode(g))
for g in fix.resample(None):
    out.mux(o.encode(g))
out.mux(w.encode(None))
out.mux(o.encode(None))
out.close()
print(sys.argv[2], n, "frames")
