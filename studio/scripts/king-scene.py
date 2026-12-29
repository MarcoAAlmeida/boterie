"""The training film with King in it (Marco, 2026-12-28): King watches from the back of the gym, walks up and mocks Dalva. MiniMax H3.

Usage: python -X utf8 studio/scripts/king-scene.py watch            two takes of the first clip, 15 s, with King in the background
       python -X utf8 studio/scripts/king-scene.py taunt <watch.mp4>  two takes of the second, 13 s: starts on the last 22 frames of that
           clip and ends on the first 22 of the strong punches (bootleg-film/take/intro/s1.mp4), so all three run on without a cut
       python -X utf8 studio/scripts/king-scene.py kick             two takes of the last one, 10 s: from the last 22 frames of the punches, a
           roundhouse splits the bag and sand pours out
       python -X utf8 studio/scripts/king-scene.py last             two takes of the punchline, 10 s: from the last 22 frames of the kick; King's voice
           is the one of the taunt, given as a reference sound
       python -X utf8 studio/scripts/king-scene.py kick2 react      remakes, 7 s each: the roundhouse with a sound body (the game's own drawing 240,3
           has the chest on her back, so the impact pose is gym-8), and Dalva's contained answer, going on from King's line
       python -X utf8 studio/scripts/king-scene.py answer <react.mp4>       no GPU: King's line from last/s1, then Dalva's answer, the smirk held, as take/last/answer.mp4
       python -X utf8 studio/scripts/king-scene.py sand <kick2.mp4> <frame> no GPU: the new kick up to that frame, then the sand from kick/s1, as take/kick2/sand.mp4
       python -X utf8 studio/scripts/king-scene.py mix              no GPU: the punchline cut from both takes, as take/last/mix.mp4
       python -X utf8 studio/scripts/king-scene.py left             no GPU: taunt take 1 with King's hair at the left border only, as take/taunt/s1-left.mp4
Writes outputs/last-fare/king-scene/<clip>-s<n>.json and in/. Join: film-join.py out.mp4 watch.mp4 taunt.mp4:22 intro/s1.mp4:22
"""
import json
import shutil
import sys
import wave
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

film = import_module("bootleg-film")
OUT = film.ROOT / "studio/outputs/last-fare/king-scene"
PUNCHES = film.ROOT / "studio/outputs/last-fare/bootleg-film/take/intro/s1.mp4"
LAP = 22
LINE = "Hummm... você chuta como uma garota. Problema é... soca como uma garota."
REFS = ["gym-1-face", "gym-2-her-front", "gym-3-her-side", "gym-4-her-three-quarter-back", "gym-5-her-back", "gym-0-open-gloves", "gym-8-open-kick"]

WHO = """subject_definitions:
<Subject 1> is Dalva, the woman whose face comes from <Picture 1> and whose clothes and hair come from <Picture 2>, <Picture 3>, <Picture 4> and <Picture 5>: jet-black 1950s waves to the shoulder, a plain matte black mask band with almond eyeholes, a belted black leather jacket over a charcoal turtleneck, thin fitted dark oxblood-red leather gloves, slim charcoal trousers, tall shiny black boots.
<Subject 2> is King, the woman in <Picture 8>: tall and lean, short straight snow-white hair with a side parting that falls to the cheekbones, no mask, a white shirt with full sleeves, a black bow tie, a burgundy waistcoat and burgundy trousers. She is drawn in the same inked comic style as <Subject 1>.
<Subject 3> is the abandoned warehouse gym in <Picture 6>: one heavy leather punching bag on a chain, an old boxing ring, crates, cracked concrete, tall broken skylights with shafts of pale yellow light and dust.
"""
KEEP = """
retention_analysis:
<Subject 1>: fully_preserved - the same face, mask, hair, jacket, gloves, trousers and boots in every frame.
<Subject 2>: fully_preserved - the same short white hair, white shirt, bow tie and burgundy waistcoat. She never wears a mask or leather.
<Subject 3>: fully_preserved - the same single bag, ring, crates and skylights.
The drawing style of the pictures of <Subject 1>: fully_preserved for everything - a moving comic drawing with ink outlines, flat colours and solid blacks; never a photograph, never 3D.
"""
STYLE = """
detailed_description:
The whole video is a hand-inked 1950s pulp crime comic in motion: bold black outlines, flat blue-grey and pale yellow colours, deep solid black shadows. It is fluid traditional animation, with no text. Only these two women are in it. """
WATCH = WHO + """<Picture 7> shows the pose of the kick in [Shot 4].

summary:
[reference generation] A 15-second scene in five shots: <Subject 1> trains half-heartedly at the heavy bag in <Subject 3> while <Subject 2> watches her from the shadows at the back of the hall; a fine high kick at the end, and then she turns back to the bag, seen from behind the white hair of <Subject 2>.
""" + KEEP + STYLE + """Nobody speaks in this scene; all mouths stay closed.
[Shot 1] A wide view of <Subject 3>. <Subject 1> stands by the bag in the foreground, pulling her red gloves tight, not noticing anyone. The camera pans slowly sideways past her, and the pan uncovers <Subject 2> in the background, far behind her: leaning against the corner post of the ring at the edge of a shaft of light, arms folded, ankles crossed, quietly watching her from a distance. Her white hair stands out against the shadow.
[Shot 2] At 00:04.000, the shot cuts to the side of <Subject 1> at the bag. She throws a few lazy, half-hearted punches: loose arms, no weight behind them, slow light taps that barely move the bag, her shoulders slack. Deep in the background, small between her and the bag, <Subject 2> still leans on the ring post and watches.
[Shot 3] At 00:07.500, the shot cuts to a close view of <Subject 2>, arms folded, half her face in shadow under the white hair: unimpressed, one eyebrow rises, a thin closed-mouth smile.
[Shot 4] At 00:09.000, the shot cuts to a low view from the floor, looking up at <Subject 1>. This time she means it: she pivots on her left boot and drives a beautiful, powerful high side kick into the bag, her leg fully extended as in <Picture 7>; the bag flies away on its chain, dust pouring through the light.
[Shot 5] At 00:11.500, the shot cuts to the view from directly behind the head of <Subject 2>, at the back of the hall: the dark edge of her short white hair fills the left border of the picture, close and out of the way, and far beyond it, small in the pool of light, <Subject 1> lowers her leg. She turns her back to us, faces the bag and rests one red glove on it to still it. The view holds quietly on her back until the end. """ + film.BODY + """

overall_soundscape:
A large empty hall with a long echo. Leather creaks, a few weak, dull pats on the bag, boots shifting on concrete, then one huge clean impact for the kick and the chain rattling to rest. No voices.

non_diegetic_music:
No music.
"""
TAUNT = WHO + """
summary:
[keyframe completion + reference generation] One continuous first-person shot through the eyes of <Subject 2>: from the back of the hall she walks up behind <Subject 1>, strands of her own white hair at the borders of the picture, and mocks her in Portuguese; <Subject 1> sighs angrily, turns round to glare, then turns back to the bag, ready to hit it. It ends exactly on the last guide frames, close behind the head of <Subject 1>.
""" + KEEP + STYLE + f"""It is one unbroken shot with no cuts, seen through the eyes of <Subject 2>. Her face is never in the picture: of her we only see loose strands of white hair hanging at the left and right borders, very close to the eye, swaying as she walks.
[Shot 1] It continues from the opening frames, seen past the white hair of <Subject 2>: far away in the pool of light <Subject 1> stands with her back to us, one red glove on the bag. In the first second the view glides forward into the eyes of <Subject 2>: her head and shoulder slip out of the picture at the left, and only thin loose strands of her white hair stay hanging at the left and right borders. The view moves forward in slow, confident steps across the concrete, swaying gently, the white strands of hair swinging at the borders, and <Subject 1> grows larger.
From 00:02.000 to 00:07.500 <Subject 2> (S1), the only person who speaks, says off screen, close to us, low, husky and amused: <d>[Portuguese] {LINE}</d> <Subject 1> keeps her back to us all this time; her face is not visible. She does not move until the last words.
At 00:07.500, at the words "soca como uma garota", <Subject 1> stiffens. She lets out a loud, angry sigh through her nose: her shoulders rise high and drop hard, her glove closes into a fist. At 00:08.500 she turns round sharply and glares straight into our eyes, mouth shut tight, brow furrowed over the mask, furious.
At 00:10.000 she swings back round to the bag, lifting both fists, while the view swings to her left and closes in right behind her head, so that the bag now hangs on the right, the white strands leave the picture, and it arrives at the closing frames: the back of her head, the knot of the mask, the black waves and the leather shoulders filling the foreground, the heavy bag waiting beyond her in the pale yellow light. """ + film.BODY + """

overall_soundscape:
A large empty hall with a long echo. Slow heels on concrete, close to us; the chain creaking; the voice of <Subject 2>, near, clear and loud; then a loud angry sigh, the creak of leather, boots turning on concrete.

non_diegetic_music:
No music.
"""

KICK = WHO.replace("<Picture 8>", "<Picture 9>") + """<Picture 7> and <Picture 8> are two moments of the signature roundhouse of <Subject 1> in [Shot 2]: <Picture 7> is the middle of the spin, her back to us, the leg already sweeping round; <Picture 8> is the impact. Only the poses are taken from them, one after the other: there is only one of her.

summary:
[video continuation + reference generation] The end of the training, in three shots: after her last punch <Subject 1> spins into a tremendous roundhouse kick that splits the heavy bag open in <Subject 3>; sand pours out of it, while <Subject 2> looks on from the ring.
""" + KEEP + STYLE + """Nobody speaks in this scene; all mouths stay closed.
[Shot 1] It continues from the opening frames, close on the sweating, furious face of <Subject 1>. Until 00:02.000 she breathes out hard, her eyes fix on the bag, and she drops her shoulder to wind up.
[Shot 2] At 00:02.000, the shot cuts to a low, wide side view of the whole of her, head to boots, and the bag hanging at the right. She does her own signature spinning roundhouse: she steps across and turns her back to the bag, looking over her shoulder; she whips all the way round on her left boot with her right leg sweeping in a wide horizontal arc, as in <Picture 7>; and at 00:03.500 the leg lands at full stretch, straight and horizontal at chest height, body upright and leaning slightly back, both red fists up by her face, exactly as in <Picture 8>. The shiny black boot crashes into the side of the bag. Bold black impact lines flash; the bag folds in the middle round her boot, the leather splits open in a long tear, and a burst of pale yellow sand sprays through the light. She follows the kick through and lands in her guard, both boots firm on the floor. Far in the background <Subject 2> stands by the ring post, small, arms folded, watching.
[Shot 3] At 00:06.000, the shot cuts to a view from the floor, close to the torn bag, which swings slowly on its chain in the foreground: a steady thin stream of sand runs out of the tear and builds a small heap on the cracked concrete, glowing in the shaft of light. Beyond it <Subject 1> lowers her fists, breathing hard, and looks at the bag with a small, satisfied, closed-mouth smile. The view holds quietly on the running sand until the end. """ + film.BODY + """

overall_soundscape:
A large empty hall with a long echo. Hard breathing, a boot scraping round on concrete, a whoosh, one enormous crack of leather and a deep thud, sand spraying on the floor, the chain groaning as the bag swings, then the soft, steady hiss of running sand. No voices.

non_diegetic_music:
No music.
"""

a = KICK.index("\n[Shot 2]") + 1
KICK2 = (KICK[:a] + """[Shot 2] At 00:02.000, the shot cuts to a low, wide side view of the whole of her, head to boots, and the bag hanging at the right. She does her own signature spinning roundhouse: she turns her back to us and to the bag, as in <Picture 7>, and whips on round until the front of her body is turned to us. It is one single turn and one single kick: her boot stays away from the bag during the turn and touches it only once. At 00:03.500 the leg lands at full stretch, straight and horizontal at chest height, exactly as in <Picture 8>. At the impact her body is sound and natural: the open lapels, the buttons, the chest and the belt buckle are all on the front of her torso, which is turned to us and towards the bag, the same way as her face; her back is hidden from us, straight and smooth; shoulders, waist and hips face one way, without any twist. The shiny black boot crashes into the side of the bag. Bold black impact lines flash; the bag folds in the middle round her boot, the leather splits open in a long tear, and a burst of pale yellow sand sprays through the light. At 00:05.000 she draws the leg back and lands in her guard, facing the bag, both boots firm on the floor, sand pouring from the tear, and holds her guard until the end. The gym is the one in <Picture 6>, seen from the same side. Far in the background at the left <Subject 2> stands by the ring post, small, arms folded, watching. """ + KICK[KICK.index(film.BODY):]).replace("in three shots", "in two shots").replace(", then the soft, steady hiss of running sand", ", the hiss of running sand")

PUNCHLINE = "O saco não soca de volta."
LAST = WHO.replace("<Picture 8>", "<Picture 7>") + f"""<Audio 1> is the voice of <Subject 2>: low, husky, amused, speaking Brazilian Portuguese.

summary:
[video continuation + reference generation] A comic ending in three shots: <Subject 1> is proud of the bag she has just torn open in <Subject 3>; from the ring behind her <Subject 2> spoils it with one dry remark in Portuguese, and <Subject 1> groans in despair and throws her fists down.
""" + KEEP + "<Audio 1>: fully_preserved - <Subject 2> speaks with exactly this voice.\n" + STYLE + f"""
[Shot 1] It continues from the opening frames: the last of the sand runs out of the torn bag onto the heap in the light, and <Subject 1> looks at it, proud, while <Subject 2> stands by the ring post in the background. Until 00:02.000 nobody speaks.
[Shot 2] At 00:02.000, the shot cuts to the two of them, waist up: <Subject 1> in the foreground at the left, turned towards us, with a proud closed-mouth half smile, the torn, empty bag beside her; behind her at the right, sharp and well lit, <Subject 2> leans on the ring post with folded arms. <Subject 2> (S1) lifts one eyebrow and says, dry and calm, with her own lips moving, in the voice of <Audio 1>: <d>[Portuguese] {PUNCHLINE}</d> The lips of <Subject 1> stay closed; as she hears it her half smile freezes and her eyes slide sideways towards the voice.
[Shot 3] At 00:05.500, the shot cuts to the front of <Subject 1>, from the knees up, with <Subject 2> small and smirking behind her. Her smile collapses. She squeezes her eyes shut, throws her head back towards the skylights and lets out one long, loud, wordless groan of despair, mouth wide open; at 00:06.500 she flings both red fists down hard to her sides, her whole body jerking with it, black hair bouncing, one boot stamping on the concrete. Then her shoulders drop, her head hangs, her arms dangle, and she stays like that, beaten, until the end. """ + film.BODY.replace("Every punch starts from her hips and feet. ", "") + """

overall_soundscape:
A large empty hall with a long echo. The soft hiss of the last sand; silence; the voice of <Subject 2>, clear and close; a short pause; then the loud groan of <Subject 1>, a boot stamping on concrete, the creak of leather, and quiet again, with the chain creaking.

non_diegetic_music:
No music.
"""

REACT = WHO.replace("<Picture 8>", "<Picture 7>") + """
summary:
[video continuation + reference generation] One quiet, continuous shot: <Subject 1> has just been mocked by <Subject 2>, who stands behind her by the ring in <Subject 3>. She answers only with her face: contempt, a little rage held in, then a smirk.
""" + KEEP + STYLE + """Nobody speaks in this scene; all mouths stay closed from beginning to end.
[Shot 1] It is one single shot without any cut, going on from the opening frames: <Subject 1> waist up in the foreground, the torn, empty bag beside her, <Subject 2> behind her at the right, leaning on the ring post with folded arms. The view moves in very slowly on the face of <Subject 1>. Her acting is small, dry and controlled, all in the eyes, the jaw and one corner of the mouth. Until 00:02.500 the smile leaves her lips; she does not turn round, she only looks sideways towards <Subject 2> through half-closed eyes, cold and full of contempt. From 00:02.500 to 00:04.500 she holds her rage in: her eyes go back to the front, her jaw tightens, her brows sink, her nostrils widen, and she breathes out slowly through her nose; one red fist comes up to her chest and squeezes until the leather creaks, then opens. From 00:04.500 her brows ease, one eyebrow rises, and one corner of her closed, dark red lips curls slowly into a sly, dangerous smirk. She keeps that smirk, looking straight ahead, still and sure of herself, until the end. She never shouts, never opens her mouth, never throws her head back and never raises her arms. <Subject 2> stays where she is, arms folded, and only lifts an eyebrow. """ + film.BODY.replace("Every punch starts from her hips and feet. ", "") + """

overall_soundscape:
A large empty hall with a long echo, almost silent. The chain creaks softly; one long, slow breath out through the nose; the creak of a leather glove squeezed tight. No voices.

non_diegetic_music:
No music.
"""


def voice():
    """King's line in the taunt, without the steps before it and the sigh after it, as a WAV file"""
    with av.open(str(OUT / "take/taunt/s1.mp4")) as c:
        a = np.concatenate([f.to_ndarray() for f in c.decode(audio=0)], 1)
        rate = c.streams.audio[0].rate
    a = a[:, round(2.4 * rate):round(8.7 * rate)]
    a = (a / abs(a).max() * .9 * 32767).astype(np.int16)
    with wave.open(str(OUT / "in/king-voice.wav"), "wb") as w:
        w.setnchannels(a.shape[0]), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(a.T.tobytes())


def king():
    """Her portrait from the game, with the blond hair made white"""
    sff = import_module("ikemen_sff").read(Path("C:/Games/Pulp-Fight/chars/King/Sprite.sff"), {(9000, 2)})
    im = sff[9000, 2][0].convert("RGBA").crop((0, 0, 130, 177))
    im = im.resize((im.width * 5, im.height * 5), Image.LANCZOS)
    flat = Image.new("RGBA", im.size, (112, 128, 150, 255))
    flat.alpha_composite(im)
    hsv = np.array(flat.convert("RGB").convert("HSV")).astype(float)
    yy, xx = np.mgrid[:im.height, :im.width]
    face = ((xx - 345) / 88) ** 2 + ((yy - 195) / 122) ** 2 < 1
    ear = ((xx - 462) / 20) ** 2 + ((yy - 200) / 45) ** 2 < 1
    hair = (hsv[..., 0] > 8) & (hsv[..., 0] < 50) & (hsv[..., 1] > 20) & (yy < 275) & ((~face & ~ear) | ((hsv[..., 0] > 26) & (yy < 215)))
    hair |= (hsv[..., 0] > 16) & (hsv[..., 0] < 50) & (hsv[..., 1] > 95) & (yy < 275) & ((xx < 290) | (xx > 395))
    hsv[hair, 1] *= .08
    hsv[hair, 2] = (hsv[hair, 2] * 1.06).clip(0, 255)
    Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB").save(OUT / "in/king.png")



def own_kick():
    """Two drawings of her roundhouse in the game (action 240): the spin and the impact"""
    sff = import_module("ikemen_sff").read(Path("C:/Games/Pulp-Fight/chars/Bootleg/Sprite.sff"), {(240, 2), (240, 3)})
    for k, name in ((2, "kick-spin"), (3, "kick-impact")):
        im = sff[240, k][0].convert("RGBA")
        z = 760 / im.height
        im = im.resize((round(im.width * z), 760), Image.LANCZOS)
        flat = Image.new("RGBA", (max(864, im.width + 100), 860), (112, 128, 150, 255))
        flat.alpha_composite(im, ((flat.width - im.width) // 2, 50))
        flat.convert("RGB").save(OUT / f"in/{name}.png")


def sound_kick():
    """gym-8's figure alone on a flat ground: with its background the clip took over that other gym"""
    im = Image.open(OUT / "in/gym-8-open-kick.png").convert("RGB")
    k = 1.0766
    line = [(1684, 95), (1740, 85), (1790, 70), (1840, 72), (1853, 100), (1850, 135), (1874, 140), (1905, 135), (1928, 150), (1932, 218), (1905, 224),
            (1845, 205), (1836, 255), (1868, 262), (1990, 264), (2120, 262), (2162, 224), (2176, 232), (2168, 312), (2130, 318), (1990, 318), (1880, 345),
            (1880, 470), (1845, 505), (1735, 625), (1700, 600), (1698, 540), (1735, 530), (1820, 470), (1818, 350), (1765, 345), (1755, 240), (1740, 218),
            (1640, 212), (1640, 180), (1700, 160)]
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon([((x - 1605) * k, y * k) for x, y in line], fill=255)
    flat = Image.new("RGB", im.size, (112, 128, 150))
    flat.paste(im, (0, 0), mask)
    flat.crop((0, 40, 680, 720)).resize((1024, 1024), Image.LANCZOS).save(OUT / "in/kick-sound.png")


def piece(src, name, last, end=None):
    frames = [f.to_image() for f in av.open(str(src)).decode(video=0)]
    frames = frames[:end]
    frames = frames[-LAP:] if last else frames[:LAP]
    with av.open(str(OUT / "in" / name), "w") as c:
        v = c.add_stream("libx264", rate=24, options={"crf": "8"})
        v.width, v.height, v.pix_fmt = film.W, film.H, "yuv420p"
        for i, im in enumerate(frames):
            f = av.VideoFrame.from_image(im)
            f.pts, f.time_base = i, Fraction(1, 24)
            c.mux(v.encode(f))
        c.mux(v.encode())


def job(clip, seed, prompt, length, guides):
    refs = REFS[:-1] + ["kick-spin", "kick-sound" if clip.startswith("kick2") else "kick-impact"] if clip.startswith("kick") else REFS[:-1] if clip.startswith(("last", "react")) else REFS
    g = film.job("behind", seed, [f"{s}.png" for s in refs] + ["king.png"])
    g["104"]["inputs"] |= {"prompt": prompt, "length": length}
    if clip.startswith("last"):
        g["VO"] = {"class_type": "LoadAudio", "inputs": {"audio": "king-voice.wav"}}
        g["104"]["inputs"]["ref_audios.ref_audio_0"] = ["VO", 0]
    last = ["104", 0]
    for i, (name, at) in enumerate(guides):
        g[f"V{i}"] = {"class_type": "LoadVideo", "inputs": {"file": name}}
        g[f"C{i}"] = {"class_type": "GetVideoComponents", "inputs": {"video": [f"V{i}", 0]}}
        g[f"G{i}"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": last, "latent": ["104", 1], "vae": ["11", 0], "image": [f"C{i}", 0], "frame_idx": at}}
        last = [f"G{i}", 0]
    g["16"]["inputs"]["conditioning"] = last
    g["92"]["inputs"]["filename_prefix"] = f"video/{clip}"
    return g


def left_only():
    """Marco: King's head came from the left, so hair on the right is wrong. It hangs still in the outer 15%: push in, held at the top left
    corner, while she starts to walk, and back out while Dalva whips round and that hair leaves by itself."""
    src, out = OUT / "take/taunt/s1.mp4", OUT / "take/taunt/s1-left.mp4"
    ease = lambda t: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, t)))
    with av.open(str(src)) as a, av.open(str(src)) as b, av.open(str(out), "w") as c:
        v = c.add_stream("libx264", rate=24, options={"crf": "10", "preset": "slow"})
        v.width, v.height, v.pix_fmt = film.W, film.H, "yuv420p"
        s = c.add_stream_from_template(b.streams.audio[0])
        for i, f in enumerate(a.decode(video=0)):
            k = 1 - .175 * ease((i - 24) / 38) * (1 - ease((i - 270) / 16))
            f = av.VideoFrame.from_image(f.to_image().resize((film.W, film.H), Image.LANCZOS, box=(0, 0, film.W * k, film.H * k)))
            f.pts, f.time_base = i, Fraction(1, 24)
            c.mux(v.encode(f))
        c.mux(v.encode())
        for p in b.demux(audio=0):
            if p.dts is not None:
                p.stream = s
                c.mux(p)
    print(out)


def mix():
    """King's line and the slump by the sand from take 1; the outburst from take 2, where it is one movement. In take 2 the sand is
    gone, so the floor stays out of the picture: Dalva in the middle, King watching behind, and the frame sinks with her."""
    join = import_module("film-join")
    f1, s1 = join.read(str(OUT / "take/last/s1.mp4"), 0)
    f2, s2 = join.read(str(OUT / "take/last/s2.mp4"), 0)
    cut = lambda f, a, b: max(range(a, b), key=lambda i: np.abs(f[i].astype(int) - f[i - 1]).mean())
    c1, c2, c3 = cut(f1, 110, 130), cut(f2, 110, 130), cut(f1, 135, 160)
    end2, w, h = c2 + 58, 640, 356
    close = []
    for i in range(c2, end2):
        t = min(1, max(0, (i - 148) / 10))
        y = 8 + 62 * t * t * (3 - 2 * t)
        im = Image.fromarray(f2[i]).resize((film.W, film.H), Image.LANCZOS, box=(84, y, 84 + w, y + h))
        close.append(np.asarray(im.filter(ImageFilter.UnsharpMask(2, 70, 2))))
    slump = c3 + 14
    at = lambda i: i * join.RATE // join.FPS
    parts = [s1[:, :at(c1)], s2[:, at(c2):at(end2)], s1[:, at(slump):]]
    n = round(join.SOFT * join.RATE)
    for q in parts[:2]:
        q[:, -n:] *= np.linspace(1, 0, n)
    print("cuts", c1, c2, c3)
    join.write(str(OUT / "take/last/mix.mp4"), f1[:c1] + close + f1[slump:], np.concatenate(parts, 1), fade=False)


def splice(out, parts, hold=0, melt=0):
    """Join (clip, first frame, last frame) with their sound; `melt` frames of a clip that repeats the end of the one before are blended in; the last picture can be held, still moving in slowly"""
    join = import_module("film-join")
    at = lambda i: i * join.RATE // join.FPS
    frames, sound = [], []
    for src, a, b in parts:
        f, s = join.read(str(src), 0)
        b = b or len(f)
        for i in range(1, melt + 1 if frames else 1):
            k = i / (melt + 1)
            frames[i - melt - 1] = (frames[i - melt - 1] * (1 - k) + f[a - melt - 1 + i] * k).astype(np.uint8)
        frames += f[a:b]
        s = s[:, at(a):at(b)].copy()
        n = round(join.SOFT * join.RATE)
        s[:, :n] *= np.linspace(0, 1, n)
        s[:, -n:] *= np.linspace(1, 0, n)
        sound.append(s)
    last = Image.fromarray(frames[-1])
    for i in range(1, hold + 1):
        d = .0003 * i * min(1, i / 24)
        frames.append(np.asarray(last.resize(last.size, Image.LANCZOS, box=(film.W * d, film.H * d, film.W * (1 - d), film.H * (1 - d)))))
    sound.append(np.zeros((sound[0].shape[0], at(hold)), sound[0].dtype))
    join.write(str(out), frames, np.concatenate(sound, 1), fade=False)


if __name__ == "__main__":
    if sys.argv[1] == "answer":
        sys.exit(splice(OUT / "take/last/answer.mp4", [(OUT / "take/last/s1.mp4", 0, 122), (sys.argv[2], LAP, None)], 44, 14))
    if sys.argv[1] == "sand":
        sys.exit(splice(OUT / "take/kick2/sand.mp4", [(sys.argv[2], 0, int(sys.argv[3])), (OUT / "take/kick/s1.mp4", 162, None)]))
    if sys.argv[1] == "mix":
        sys.exit(mix())
    if sys.argv[1] == "left":
        sys.exit(left_only())
    clip = sys.argv[1]
    (OUT / "in").mkdir(parents=True, exist_ok=True)
    for s in REFS:
        shutil.copy(film.OUT / "in" / f"{s}.png", OUT / "in")
    king()
    guides = []
    if clip == "taunt":
        piece(sys.argv[2], "taunt-first.mp4", True)
        piece(PUNCHES, "taunt-last.mp4", False)
        guides = [("taunt-first.mp4", 0), ("taunt-last.mp4", -LAP)]
    if clip in ("kick", "kick2"):
        own_kick()
        sound_kick()
        piece(PUNCHES, "kick-first.mp4", True)
        guides = [("kick-first.mp4", 0)]
    if clip == "last":
        voice()
        piece(OUT / "take/kick/s1.mp4", "last-first.mp4", True)
        guides = [("last-first.mp4", 0)]
    if clip == "react":  # King's line ends at 4.2 s of last/s1, the shot at frame 122
        piece(OUT / "take/last/s1.mp4", "react-first.mp4", True, 122)
        guides = [("react-first.mp4", 0)]
    prompt, length = {"watch": (WATCH, 362), "taunt": (TAUNT, 311), "kick": (KICK, 243), "last": (LAST, 243), "kick2": (KICK2, 175), "react": (REACT, 175)}[clip]
    for k, seed in enumerate((*film.SEEDS, 303) if clip == "kick2" else film.SEEDS, 1):
        g = job(f"{clip}-s{k}", seed, prompt, length, guides)
        (OUT / f"{clip}-s{k}.json").write_text(json.dumps({"prompt": g}, indent=1, ensure_ascii=False), "utf-8", newline="\n")
    print(k, "takes ->", OUT)
