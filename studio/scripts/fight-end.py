"""Adds a last shot to a vertical fight film: Bootleg Dalva on one knee, getting up, and a thought balloon that pops in. The song goes on under it.

Usage: python studio/scripts/fight-end.py <film.mp4> <out.mp4> "<thought>" <cut the film at, seconds> <song.mp3> <second of the song at the film's start> <font.ttf>
       python studio/scripts/fight-end.py --still <out.png> "<thought>" <font.ttf>
The picture is "continue" of studio/characters/nina/bootleg/pictures.json. Its room is black above, so the shot grows upwards to make space for the balloon.
Font used: Comic Neue Bold (SIL Open Font License), https://fonts.google.com/specimen/Comic+Neue. Needs PyAV.
"""
import sys
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
W, H, FPS = 1080, 1920, 60
SHOT, POP, DARK = 4.6, 1.0, .3  # seconds: the last shot, when the balloon comes, and the fades around the cut
SIZE = 1290  # the square picture, enlarged


def room():
    """The picture, 1080 wide, with the black room and the lamp's cord carried on to the top"""
    pic = import_module("bootleg-build").picture("continue").resize((SIZE, SIZE), Image.LANCZOS)
    left, top = round(SIZE * .53 - W / 2), H - SIZE - 40
    pic = pic.crop((left, 0, left + W, SIZE))
    im = Image.new("RGB", (W, H), "black")
    im.paste(pic, (0, top))
    a = np.asarray(im, float).copy()
    fade = np.clip((np.arange(H) - top) / 90, 0, 1)[:, None, None]  # the room comes out of the dark
    cord = slice(round(SIZE * .478) - left, round(SIZE * .506) - left)
    keep = a[top + 2:top + 3, cord].copy()
    lamp = slice(round(SIZE * .41) - left, round(SIZE * .575) - left)
    bright = a[top:top + 90, lamp].copy()
    a *= fade
    a[top:top + 90, lamp] = bright
    a[:top + 3, cord] = keep
    below = np.clip((H - 40 - np.arange(H)) / 60, 0, 1)[:, None, None]
    return Image.fromarray((a * below).clip(0, 255).astype(np.uint8)), top


def balloon(text, font):
    """A thought balloon, 2x drawn: a cloud, and three bubbles down to her head"""
    k, w, h = 2, 860, 520
    im = Image.new("RGBA", (w * k, h * k))
    d = ImageDraw.Draw(im)
    puffs = [(430 + 330 * np.cos(t), 165 + 82 * np.sin(t), 74 + 10 * np.cos(3 * t)) for t in np.linspace(0, 2 * np.pi, 13)[:-1]]
    bubbles = [(300, 335, 34), (262, 405, 23), (240, 460, 14)]
    for grow, fill in ((7, "black"), (0, "white")):
        for x, y, r in puffs + bubbles:
            d.ellipse([v * k for v in (x - r - grow, y - r * .92 - grow, x + r + grow, y + r * .92 + grow)], fill=fill)
        d.ellipse([v * k for v in (110 - grow, 80 - grow, 750 + grow, 250 + grow)], fill=fill)
    size = 92
    while d.textlength(text, ImageFont.truetype(font, size * k)) > 690 * k:
        size -= 2
    d.text((430 * k, 165 * k), text, fill="black", font=ImageFont.truetype(font, size * k), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


def shot(t, base, cloud):
    """The last shot at t seconds: a slow push in, and the balloon popping in from her head"""
    z = 1 + .05 * t / SHOT
    w, h = W / z, H / z
    x, y = (W - w) * .45, (H - h) * .62
    im = base.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
    if t >= POP:
        s = np.interp(t - POP, (0, .1, .18, .26), (.3, 1.08, .97, 1))
        c = cloud.resize((round(cloud.width * s), round(cloud.height * s)), Image.BICUBIC)
        im.paste(c, (round(110 + 240 - 240 * s), round(190 + 460 - 460 * s)), c)
    if t < DARK or t > SHOT - DARK:
        im = Image.blend(Image.new("RGB", im.size), im, min(t, SHOT - t) / DARK)
    return im


def main(source, out, text, cut, song, song_at, font):
    cut, song_at, rate = float(cut), float(song_at), 48000

    def sound(path):
        with av.open(path) as c:
            r = av.AudioResampler("fltp", "stereo", rate)
            return np.concatenate([y.to_ndarray() for x in c.decode(audio=0) for y in r.resample(x)], 1)
    fight, music = sound(source)[:, :round(cut * rate)], sound(song)
    total = round((cut + SHOT) * rate)
    # The song's place to the sample, or its volume can't be measured: the best match within a quarter of a second of the one given
    a, b, reach = fight.mean(0), music.mean(0), rate // 4
    take = np.arange(len(a))
    ref = b[(take + round(song_at * rate)) % len(b)]
    size = 2 ** int(np.ceil(np.log2(2 * len(a))))
    match = np.fft.irfft(np.fft.rfft(ref, size) * np.conj(np.fft.rfft(a, size)), size)
    lags = np.arange(-reach, reach + 1)
    lag = int(lags[np.argmax(match[lags])])
    first = round(song_at * rate) + lag
    under = music[:, (np.arange(total) + first) % music.shape[1]]
    part = slice(round(.5 * rate), fight.shape[1])
    gain = float((fight[:, part] * under[:, part]).sum() / (under[:, part] ** 2).sum())  # how loud the game played it
    alike = float(np.corrcoef(fight[0, part], under[0, part])[0, 1])
    print("song starts at", round(first / rate, 4), "s, played at", round(gain, 3), "likeness", round(alike, 2))
    if gain < .05 or alike < .1:
        raise SystemExit("The song was not found in the film: check the second given")
    mix, soft = under * gain, round(.25 * rate)
    turn = np.concatenate([np.ones(fight.shape[1] - soft), np.linspace(1, 0, soft)])
    mix[:, :fight.shape[1]] = fight * turn + mix[:, :fight.shape[1]] * (1 - turn)
    mix[:, -rate:] *= np.linspace(1, 0, rate)
    (base, _), cloud = room(), balloon(text, font)
    with av.open(source) as i, av.open(out, "w", options={"movflags": "faststart"}) as o:
        i.streams.video[0].thread_type = "AUTO"
        v = o.add_stream("libx264", rate=FPS, options={"crf": "19", "preset": "veryfast", "maxrate": "6800k", "bufsize": "13600k"})
        v.width, v.height, v.pix_fmt = W, H, "yuv420p"
        a = o.add_stream("aac", rate=rate, options={"b": "192k"})
        n, last = 0, round(cut * FPS)

        def put(im):
            nonlocal n
            f = av.VideoFrame.from_image(im)
            f.pts, n = n, n + 1
            o.mux(v.encode(f))
        for f in i.decode(video=0):
            if n >= last:
                break
            im, left = f.to_image(), (last - n) / FPS
            put(im if left > DARK else Image.blend(Image.new("RGB", im.size), im, left / DARK))
        for k in range(round(SHOT * FPS)):
            put(shot(k / FPS, base, cloud))
        o.mux(v.encode(None))
        for p in range(0, total, 1024):
            f = av.AudioFrame.from_ndarray(np.ascontiguousarray(mix[:, p:p + 1024], np.float32).clip(-1, 1), format="fltp", layout="stereo")
            f.rate, f.pts = rate, p
            o.mux(a.encode(f))
        o.mux(a.encode(None))


if __name__ == "__main__":
    if sys.argv[1] == "--still":
        shot(3, room()[0], balloon(sys.argv[3], sys.argv[4])).save(sys.argv[2])
    else:
        main(*sys.argv[1:8])
