# Animation pipeline (discussion notes, 2026-11-22)

Not built yet. Written before we pick practical next steps. Tools we looked at are in
animation-tools.md.

## Final target (Marco, 2026-11-22)

A jah portfolio:
1. A full character sheet: turnaround, poses, expressions.
2. A small side-scrolling platformer in PixiJS:
   - starts from the simplest scene: idle, run left and right, dash, jump;
   - simple but extensible.
A new LoRA (v3) is fine if it makes sense.

## Goal (earlier wording)

Animated characters in PixiJS, frame-by-frame (method 1: AnimatedSprite), starting with @jah.
The canon is the anthro pose sheet (characters/jah/canon.md). The look (pixel art or the soft
illustrated sheet look) is still open.

## What the reference sheet is for

- Good for:
  - identity reference (IP-Adapter input, or a future LoRA dataset);
  - stickers and emotes. Marco likes the idea of a sticker set;
  - the list of states (idle, walk, run, dash, wave, jump, laugh, sit, play guitar);
  - a pixel-art source (flat colours, strong silhouette, small palette).
- Poor for frames: the figures are separate moments with different scale and proportions, not
  steps of one movement.
- Crops: outputs/jah-crops/ (gitignored): 20 single figures, each keeping only its own pixels.
  Numbers in index.png. 14 = the run/dash pose Marco likes. 08b lost part of its guitar where a
  colour swatch covered it.

## Consistency (why frames flicker, and the fixes)

Each frame is drawn from scratch, so the ears (mint, orange, purple, rainbow) and leg length drift.
The fixes, used together:

1. Lock what the model may vary:
   - identity: IP-Adapter now, a LoRA later, trained only on figures that already agree;
   - pose: a skeleton per frame, through ControlNet. This is PixelLab's method, and it needs
     approval (a new model);
   - the same canvas, scale and seed.
2. Draw an animation's frames together in one image (strip or grid), then cut it up. A model
   keeps one image more consistent than several.
3. Normalize after generation, with a local script:
   - palette lock to exact canon colours, with region rules (inside the ear = mint);
   - the same head height, feet on one baseline.
   Pixel art hides the small differences that remain.
4. Hand-fix the final frames. Marco doesn't draw. Fixes are done by:
   - Claude's scripts: recolour, erase, shift, align;
   - inpainting on the pod: redraw a masked area;
   - Marco, who judges.

Alternative: cutout animation (method 3). Jah is drawn once, split into parts, and the parts move.
It is consistent by construction and suits a big-headed chibi (and the puppet-band inspiration).
Not decided.

## Animations wanted

- idle: still moves.
  - Vocabulary:
    - idle loop;
    - breathing or bob (small squash and stretch);
    - blink;
    - secondary motion: tail sway, mane bounce, ear flick.
  - Can be code-driven on one image (method 2) plus a blink frame.
- run: a sheet, looping cycle, 6-8 frames.
- dash: a sheet, a burst (wind-up, dash, recover), plays once, then idle. Crop 14 is the pose.
- later: walk (rpgchara grid gives front/side/back walk rows), wave, jump, laugh, play guitar.

## Structure (agreed concept)

```
studio/characters/<name>/anim/
  anim.json          manifest: one entry per animation
  frames/<anim>/     0001.png, 0002.png ...
  build/             <name>.png + <name>.json (generated; PixiJS reads these)
studio/scripts/
  clean-frames.py    transparent bg, palette lock, scale, baseline
  pack-atlas.py      frames/ + anim.json -> build/ (PixiJS JSON with "animations")
studio/demo/         PixiJS page, works for any character
```

anim.json sketch:

```json
{
  "fps": 12,
  "anchor": [0.5, 1],
  "animations": {
    "idle": { "loop": true,  "fps": 6, "motion": "breathe" },
    "run":  { "loop": true },
    "dash": { "loop": false, "next": "idle" }
  }
}
```

- "loop" / "next": repeat, or which animation follows. This is the start of a small state machine.
- "motion": code-driven movement on top of the frames.
- Band members later: the same layout per character, plus a character picker in the demo.

## Demo and viewer (wanted by Marco)

- One tab per animation. Each tab shows:
  - the composing frames as a filmstrip;
  - the animated result;
  - details: fps, loop, next, frame count, size.
- Controls: play/pause, step frame by frame, speed, onion skin (see neighbour frames faded),
  background toggle (white, dark, checkerboard for transparency).
- UI: an HTML panel next to the PixiJS canvas. Tabs are easy in plain HTML; Tweakpane also has
  tabs. In-canvas UI (@pixi/ui, @pixi/layout) only if this moves into a game or a Telegram mini app.
- PixiJS DevTools (browser extension): inspect the scene tree while developing. Marco wants it.

## Path to a frame editor

1. Viewer: tabs, filmstrip, play and step, onion skin.
2. Light editor:
   - drop or reorder frames;
   - per-frame duration;
   - nudge a frame by a few pixels to fix wobble;
   - set the anchor and baseline.
   Saves back to anim.json, plus per-frame offsets.
3. Pixel touch-up: embed or hand off to an existing open-source editor instead of building one.
   Candidates to check (license, embeddability): Piskel (web), Pixelorama (Godot, web build),
   miniPaint. Aseprite is the paid standard.

## UI references

- PixiJS v8 sprite sheets guide: https://pixijs.com/8.x/guides/components/sprite-sheets
- PixiJS examples (AnimatedSprite): https://pixijs.com/8.x/examples
- PixiJS ecosystem: https://pixijs.com/8.x/guides/getting-started/ecosystem
- @pixi/ui (v2 for PixiJS v8): Button, FancyButton, Slider, CheckBox, ProgressBar, ScrollBox,
  List, Select, Input, RadioGroup. https://github.com/pixijs/ui
- @pixi/layout (flexbox via Yoga): https://github.com/pixijs/layout
- PixiJS open games (sample projects, not checked yet): https://github.com/pixijs/open-games

## Open questions

- Pixel art or the illustrated look?
- Where jah lives first (Telegram, a web page, a game), and the first finished thing to show.
- Cutout for idle/wave, or everything frame-by-frame?
- Node.js locally (Vite project) or a single HTML file with PixiJS from a CDN?
- ControlNet pose model: look up the license and size for NoobAI before asking for approval.
