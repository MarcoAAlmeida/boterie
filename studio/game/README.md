# jah platformer

A small side-scroller in PixiJS v8. Target: studio/notes/animation-pipeline.md.

## Run

    cd studio/game
    pnpm install       # first time only
    pnpm dev           # opens on http://localhost:5173

Keys:
- left/right or A/D: run
- Space/W/up: jump (hold for higher)
- Shift/X: dash (one dash in the air)
- F2: hitboxes

PixiJS DevTools (browser extension) finds the app automatically. In the browser console,
`__game.player` shows the player state.

## Art pipeline (from studio/)

    python scripts/make-placeholders.py   # placeholders only: crops -> characters/jah/anim/raw/
    python scripts/clean-frames.py        # raw/ -> frames/ (transparent, 64x64 cell, shared palette, outline)
    python scripts/pack-atlas.py          # frames/ + anim.json -> game/public/atlas/jah.png + jah.json

Real frames replace the files in `characters/jah/anim/raw/<anim>/`; then rerun the last two steps.
Animation settings (fps, loop, next, motion) live in `characters/jah/anim/anim.json`.

## Code

- src/config.js: all tuning numbers (speeds, gravity, jump, dash, coyote time)
- src/input.js: keys -> actions (left, right, jump, dash)
- src/level.js: tile level from public/levels/*.json ('#' ground, '=' platform, 'P' start)
- src/player.js: physics, collision, state machine (idle, run, jump, fall, dash), animation
- src/main.js: app, fixed 60 Hz step, camera, parallax background
