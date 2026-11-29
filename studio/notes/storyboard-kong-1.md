# Storyboard: Tantrum Beam (kong-board-1)

Private learning test (2026-11-29). Level and keyframes: `studio/scripts/compose-kong-board.py`,
renders in `studio/outputs/kong-board-1/` (k1.png to k4.png, board.png).

Three clips, each anchored at both ends (first frame + last frame), 175 frames each (7.3 s at 24 fps,
the model's 17k+5 grid), about 22 s in total. MiniMax H3 fl2va, 768x576, 20 steps, fp16 video VAE,
ComfyUI with --fp32-vae.

Rules for every prompt: one or two actions per clip, left and right spelled out, the cause of every
event on screen, the same style and HUD lock.

Shared opening (prefix for all three):

> Retro 8-bit arcade platformer gameplay. Maintain the original pixel art aesthetic, character
> designs, the jaime.stream title and HUD fixed at the top, red girders, white ladders and black
> background throughout. Authentic sprite-based animation with limited frames.

Shared ending (suffix for all three):

> All motion is rendered as low-resolution pixel sprites. No photorealism, no 3D rendering, no cuts.

## Clip 1: K1 → K2 (the throw and the scroll)

> [0s-3s] Fixed camera on the top level. The giant green monster bends down to the stack of red
> drums at its right, picks one up with both hands, lifts it over its head and hurls it down to the
> right; then grabs a second drum and throws it too. The drums land on the girder below and roll.
> [3s-6s] The camera scrolls smoothly straight down, following the two drums as they roll left along
> each girder and drop to the next level.
> [6s-7s] The scroll settles on the bottom level: the two drums roll in from the left along the
> bottom girder toward the lion with the huge crimson mane and denim jacket, who looks up.
> Audio: energetic chiptune music, a heavy grunt as the monster lifts, drum crashes and bounces.
> No voices.

## Clip 2: K2 → K3 (dodge and climb)

> Same game. The camera follows the lion upward.
> [0s-2s] The two drums roll in from the left; the lion jumps straight up and both drums roll under
> him and away to the right.
> [2s-6s] The lion runs right to the nearest ladder and climbs quickly; the camera scrolls up with
> him level by level, past the girders and ladders.
> [6s-7s] The camera settles on the top of the stage: the giant green monster on the top girder,
> two drums left in its stack, and the lion stepping off the ladder onto the girder below, seen
> from behind, facing the monster.
> Audio: chiptune speeding up, bouncy 8-bit jump sound, quick ladder-climbing blips. No voices.

## Clip 3: K3 → K4 (tantrum and beam)

> Fixed camera, no scrolling.
> [0s-3s] The giant green monster sees the lion and throws a tantrum: it stomps its feet left,
> right, left, pounding its fists; every stomp shakes the whole screen.
> [3s-4s] The monster's mouth glows bright green as it charges.
> [4s-5s] It fires a huge pixelated green energy beam from its mouth diagonally down and to the
> right, straight at the lion on the girder below; white flash on impact.
> [5s-7s] The lion is knocked down and sits on the girder, dazed, with a goofy grin and cartoon
> stars circling his head; a little smoke along the girder. The monster folds its arms, smug.
> Audio: music stops; heavy 8-bit stomp thuds with rumble; a rising charge sound; a big laser
> blast; a comedic descending wah-wah game-over jingle. No voices.

## Cost and run plan

Pod: Secure L40 or similar, models re-downloaded with `studio/scripts/fetch-h3.sh` (about 7 min),
first model load about 8 min, then about 4–5 min per 175-frame clip. Clips run in order, each one
waiting for the previous to finish only because K2 and K3 are fixed frames we already have, so all
three can be queued at once.
