"""Builds the one-take MiniMax H3 Multiframe Reference workflow for the "Tantrum Beam" storyboard
(2026-11-29): the four keyframes from compose-kong-board.py go in as reference pictures (so the text
encoder sees them) and as guides pinned at fixed frames, in ONE generation, so motion is continuous.
Needs ComfyUI 0.34+ and the ref2va model. Private learning test.

Usage: python studio/scripts/kong-multiframe.py [seconds]   (default 10; writes the API workflow and
       a request body with the keyframes inlined as base64, for upload through the exec channel)
"""
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "outputs/kong/kong-board-2"
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
FPS = 24
LENGTH = (lambda n: n + (5 - n % 17) % 17)(max(5, round(SECS * FPS)))     # snap up to 17k+5
# keyframe times for a 10 s take, scaled for other lengths; the last one is pinned to the final frame
TIMES = [0.0, 3.0, 7.0, None]
TIMES = [None if t is None else t * SECS / 10 for t in TIMES]
ts = lambda t: f"00:{t:06.3f}"   # MM:SS.mmm as in the template

PROMPT = f"""subject_definitions:
<Subject 1> is the lion in <Picture 2>: a small chibi pixel-art sprite with a huge fluffy crimson red mane, orange fur, a light blue denim jacket, white t-shirt, dark jeans and red sneakers.
<Subject 2> is the giant green muscular monster in <Picture 1>, with a dark red tuft on its head.
<Picture 1> is the first frame: the top of the stage, <Subject 2> on the top girder beside a stack of five red drums, the pink party hat on a small platform at the right.
<Picture 2> is the keyframe at {ts(TIMES[1])}: the bottom level, <Subject 1> standing on the bottom girder looking up, two drums rolling toward him from the left.
<Picture 3> is the keyframe at {ts(TIMES[2])}: the top of the stage again, <Subject 2> on the top girder with two drums left in its stack, <Subject 1> on the girder just below at the right, facing the viewer.
<Picture 4> is the last frame: the same view, <Subject 1> sitting dazed on the girder with a goofy grin and yellow stars circling his head, a scorch line on the girder, <Subject 2> unchanged.

summary:
[keyframe completion] One continuous {SECS:.0f}-second shot of retro 8-bit arcade platformer gameplay. It starts from <Picture 1>: <Subject 2> picks up drums and throws them down. The camera scrolls down after the drums to the bottom level of <Picture 2>, where <Subject 1> jumps over the rolling drums and climbs ladder after ladder while the camera scrolls back up with him, arriving at <Picture 3>. <Subject 2> throws a tantrum, stomping so hard the screen shakes, then fires a green energy beam from its mouth that knocks <Subject 1> down, ending on <Picture 4>.

retention_analysis:
<Picture 1> (first frame): fully_preserved - the video starts exactly from its layout, sprites, HUD and black background.
<Picture 2>, <Picture 3> (keyframes): fully_preserved - the camera and the characters pass through these exact compositions at their times.
<Picture 4> (last frame): fully_preserved - the video ends on this exact composition.
The jaime.stream title and the score HUD stay fixed at the top of the screen for the whole video. The level layout (red sloped girders, white ladders) never changes.

detailed_description:
Authentic low-resolution 8-bit pixel art, sprite-based animation with limited frames, crisp square pixels, flat colours, black background. One continuous shot with no cuts; the camera only scrolls vertically.
[{ts(0)}-{ts(TIMES[1])}] From <Picture 1>. <Subject 2> bends down, grabs a red drum from its stack with both hands, lifts it over its head and hurls it down to the right; it grabs a second drum and throws it too. The two drums bounce onto the girder below and roll left. The camera scrolls smoothly straight down, following the two drums level by level as they roll and drop, and settles on the bottom level as in <Picture 2>: the two drums rolling in from the left toward <Subject 1>, who looks up.
[{ts(TIMES[1])}-{ts(TIMES[2])}] <Subject 1> jumps straight up; both drums roll under him and away to the right, off screen. He runs right to the nearest ladder and climbs quickly, then the next ladder; the camera scrolls up with him level by level until the top of the stage is in view as in <Picture 3>, <Subject 1> stepping onto the girder below <Subject 2>.
[{ts(TIMES[2])}-{ts(SECS)}] <Subject 2> sees <Subject 1> and throws a tantrum: it stomps left, right, left, pounding its fists, and every stomp shakes the whole screen. <Subject 1> flinches and covers his head. The monster's mouth glows bright green and it fires a huge pixelated green energy beam from its mouth diagonally down to the right, straight at <Subject 1>; white flash on impact. <Subject 1> is knocked down and sits dazed with stars circling his head, a little smoke along the girder, as in <Picture 4>.

overall_soundscape:
8-bit arcade sound effects synchronized to the action: a heavy grunt as the monster lifts, drum crashes and bounces, a bouncy jump blip, quick ladder-climbing blips, heavy stomp thuds with rumble, a rising charge sound, a big laser blast, a comedic descending wah-wah. No voices.

non_diegetic_music:
Energetic retro chiptune that speeds up during the climb, cuts out for the tantrum, and ends with a short game-over jingle.
"""


def wf():
    g = {
        "13": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
                                                       "type": "minimax", "device": "default"}},
        "6": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
                                                     "weight_dtype": "default"}},
        "11": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
        "24": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
        "15": {"class_type": "RandomNoise", "inputs": {"noise_seed": 627367481}},
        "17": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["6", 0], "scheduler": "simple", "steps": 20, "denoise": 1.0}},
        "14": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["15", 0], "guider": ["16", 0], "sampler": ["17", 0],
                                                                 "sigmas": ["9", 0], "latent_image": ["104", 1]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["11", 0]}},
        "23": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["14", 0], "vae": ["24", 0]}},
        "91": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "audio": ["23", 0], "fps": float(FPS)}},
        "92": {"class_type": "SaveVideo", "inputs": {"video": ["91", 0], "filename_prefix": "video/tantrum-1take",
                                                     "format": "auto", "format.codec": "auto"}},
    }
    refs = {}
    for i in range(4):
        g[f"L{i}"] = {"class_type": "LoadImage", "inputs": {"image": f"mf-k{i + 1}.png"}}
        refs[f"ref_images.ref_image_{i}"] = [f"L{i}", 0]
    g["104"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {
        "clip": ["13", 0], "vae": ["11", 0], "audio_vae": ["24", 0], "prompt": PROMPT,
        "width": 768, "height": 576, "length": LENGTH, "ref_image_size": "match", **refs}}
    prev = ["104", 0]
    for i, t in enumerate(TIMES):
        idx = -1 if t is None else round(t * FPS)
        g[f"G{i}"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {
            "positive": prev, "latent": ["104", 1], "vae": ["11", 0], "audio_vae": ["24", 0],
            "image": [f"L{i}", 0], "frame_idx": idx}}
        prev = [f"G{i}", 0]
    g["16"] = {"class_type": "BasicGuider", "inputs": {"model": ["6", 0], "conditioning": prev}}
    return g


def main():
    g = wf()
    (ROOT / "workflows/kong-multiframe.api.json").write_text(json.dumps(g, indent=1))
    imgs = {f"mf-k{i}.png": base64.b64encode((BOARD / f"k{i}.png").read_bytes()).decode() for i in range(1, 5)}
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else BOARD / "multiframe-request.json"
    out.write_text(json.dumps({"prompt": {"prompt": g, "client_id": "boterie"}, "images": imgs}))
    print(f"{SECS}s -> {LENGTH} frames; guides at", [("end" if t is None else round(t * FPS)) for t in TIMES], out)


if __name__ == "__main__":
    main()
