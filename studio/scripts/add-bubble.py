"""Overlays a speech bubble PNG on a video from a given time, with a small pop-in (scale 0.6 -> 1.1
-> 1.0 over 4 frames), keeping the original audio. Runs locally (PyAV + Pillow), no GPU.

Usage: python studio/scripts/add-bubble.py <in.mp4> <bubble.png> <start-seconds> <x> <y> <out.mp4>
"""
import sys
import av
from PIL import Image

src, bubble_path, start, x, y, dst = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
bubble = Image.open(bubble_path).convert("RGBA")
POP = [0.6, 0.9, 1.1, 1.0]

inp = av.open(src)
vin = inp.streams.video[0]
ain = inp.streams.audio[0] if inp.streams.audio else None
out = av.open(dst, "w")
vout = out.add_stream("libx264", rate=vin.average_rate)
vout.width, vout.height, vout.pix_fmt = vin.codec_context.width, vin.codec_context.height, "yuv420p"
vout.options = {"crf": "16"}
aout = out.add_stream_from_template(ain) if ain else None   # copy audio as-is (PyAV 14+ API)

fps = float(vin.average_rate)
first = round(start * fps)
for packet in inp.demux(*( [vin, ain] if ain else [vin] )):
    if packet.stream.type == "audio":
        if packet.dts is None:
            continue
        packet.stream = aout
        out.mux(packet)
        continue
    for frame in packet.decode():
        n = round(frame.time * fps) if frame.time is not None else 0
        img = frame.to_image().convert("RGBA")
        if n >= first:
            k = POP[min(n - first, len(POP) - 1)]
            b = bubble if k == 1.0 else bubble.resize((max(1, int(bubble.width * k)), max(1, int(bubble.height * k))), Image.NEAREST)
            # grow from the tail corner (bottom right) so the pop looks anchored
            img.alpha_composite(b, (x + bubble.width - b.width, y + bubble.height - b.height))
        nf = av.VideoFrame.from_image(img.convert("RGB"))
        for p in vout.encode(nf):
            out.mux(p)
for p in vout.encode():
    out.mux(p)
out.close()
print("wrote", dst)
