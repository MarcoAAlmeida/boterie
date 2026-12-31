"""Makes the vertical version (1080x1920, for phones) of a fight recorded from the game: the whole game across the middle, black above and below.

Usage: python studio/scripts/fight-vertical.py <recording.mp4> <vertical.mp4>
The sound is copied as it is. Needs PyAV.
"""
import sys

import av
from PIL import Image

import made

W, H, GAME = 1080, 1920, 608


def main(source, out):
    with av.open(source) as i, av.open(out, "w", options={"movflags": "faststart"}) as o:
        v, a = i.streams.video[0], i.streams.audio[0]
        v.thread_type = "AUTO"
        new = o.add_stream("libx264", rate=60, options={"crf": "18", "preset": "veryfast", "maxrate": "8000k", "bufsize": "16000k"})
        new.width, new.height, new.pix_fmt, new.codec_context.time_base = W, H, "yuv420p", v.time_base
        sound = o.add_stream_from_template(a)
        screen = Image.new("RGB", (W, H))
        for p in i.demux(a, v):
            if p.stream is a:
                if p.dts is not None:
                    p.stream = sound
                    o.mux(p)
                continue
            for f in p.decode():  # the last packet is empty and brings the frames still waiting
                screen.paste(f.to_image(width=W, height=GAME), (0, (H - GAME) // 2))
                g = av.VideoFrame.from_image(screen)
                g.pts, g.time_base = f.pts, f.time_base
                o.mux(new.encode(g))
        o.mux(new.encode(None))
    made.note(out, parts=[(source, None, "the recorded fight")])


main(*sys.argv[1:3])
