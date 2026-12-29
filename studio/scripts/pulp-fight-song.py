"""Makes a song ready for Pulp Fight: silence off both ends, quieter, small fades. Runs locally; needs PyAV (pip install av), no ffmpeg.

Usage: python -X utf8 studio/scripts/pulp-fight-song.py <song> <pulp-fight/game/sound/name.mp3> [volume 0.5] [fade in 1.5] [fade out 4]
Then add it to pulp-fight's roster.toml, with its author and licence, and run scripts/pulp.py update.
"""
import sys
from fractions import Fraction

import av
import numpy as np


def read(path):
    with av.open(path) as c:
        rate = c.streams.audio[0].codec_context.sample_rate
        to = av.AudioResampler("fltp", "stereo", rate)
        parts = [g.to_ndarray() for f in c.decode(audio=0) for g in to.resample(f)]
    return np.concatenate(parts, 1), rate


def levels(x, rate, step=0.25):
    n = int(rate * step)
    return 20 * np.log10(np.sqrt((x[:, :x.shape[1] // n * n].reshape(2, -1, n) ** 2).mean((0, 2))) + 1e-6)


def main():
    source, dest = sys.argv[1:3]
    volume, fade_in, fade_out = (float(a) for a in (sys.argv[3:] + ["0.5", "1.5", "4"][len(sys.argv) - 3:]))
    x, rate = read(source)
    loud = np.where(np.abs(x).max(0) > 0.003)[0]
    y = x[:, loud[0]:loud[-1] + 1] * volume
    a, b = int(fade_in * rate), int(fade_out * rate)
    y[:, :a] *= np.linspace(0, 1, a) ** 1.5
    y[:, -b:] *= np.linspace(1, 0, b)
    with av.open(dest, "w") as out:
        s = out.add_stream("libmp3lame", rate=rate, layout="stereo")
        s.bit_rate = 192000
        for i in range(0, y.shape[1], 1152):
            f = av.AudioFrame.from_ndarray(np.ascontiguousarray(y[:, i:i + 1152], dtype=np.float32), format="fltp", layout="stereo")
            f.sample_rate, f.pts, f.time_base = rate, i, Fraction(1, rate)
            out.mux(s.encode(f))
        out.mux(s.encode(None))
    z, _ = read(dest)
    for name, w in (("original", x), ("game", z)):
        e = levels(w, rate)
        print(f"{name}: {w.shape[1] / rate:.1f} s, average {20 * np.log10(np.sqrt((w ** 2).mean())):.1f} dB, peak {np.abs(w).max():.2f}\n  start {e[:10].round().astype(int)}\n  end   {e[-18:].round().astype(int)}")


if __name__ == "__main__":
    main()
