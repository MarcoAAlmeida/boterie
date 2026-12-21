# Tiny Atelier: game notes

Chosen by Marco on 2026-12-01 from three mockups (Tiny Atelier, Rooftop Deliveries, Runway Rush;
the mockup page is local only, in outputs/game-mockups/, because it shows Tia).

## The idea

Tia Retrô is shrunk to thimble size in her own sewing room. Spools, thimbles, a ruler bridge and a
pincushion trampoline are the platforms. Simple, but cute.

- One screen per level (no scrolling camera): find the 3 lost buttons, then reach the pattern.
- Cozy, no enemies. The only hazard is the cat's paw that sweeps in now and then.
- Ties to the store: finishing a room "sews" a real dress from the store, shown with a link to it.
  The store sells real products; the game is only the playful layer on top.
- Landscape phone: 960x540 view, shown at 2x on 1080p. Tia is 128 px tall.

## Decisions

- A new game of its own, not mixed into studio/game (jah's platformer) or studio/hub. Code is shared
  only for technical reasons (for example the fixed-step loop, input or the atlas loader), by
  copying or extracting a small module, never by making one game depend on the other.
- PixiJS, like the other games.
- Tia's frames come from the clip pipeline in characters/atelier/animations.md. Round 1 (idle,
  walk, run, jump) first; later rounds as listed there.

## Status

- Room 1 (the runner) lives in jaime-games (games/atelier) and is live at
  https://games.jaime.stream/atelier/ (moved 2026-12-20; until then studio/tiny-atelier, copied
  into jaime/public/atelier).
- Controls there: she runs right on her own; tap to jump, hold for a higher jump.
- Free assets checked (licences still to verify per page): unholymoly "Platformer with a mellow
  theme" (CC0), OpenGameArt 200+ Tiny Buttons (CC0). No sewing-prop packs exist, so props are ours.

## The mini room: Tia's Atelier Room (built 2026-12-04)

A second game, not a replacement: jaime-games games/atelier-room (until 2026-12-20
studio/atelier-room), live at https://games.jaime.stream/atelier-room/.
- One screen, free movement E and W: tap a spot = walk, double tap or hold = run, tap above her
  head = jump (hold for higher). Keyboard: arrows/A-D, Shift, Space.
- Changing direction plays a turn, picked at random: frontal (face to camera) or back (face away).
- On the ground, running into a wall: bump, turn, walk back the way she came.
- Wall slide and wall jump; two slide styles (back to the wall, facing it) with a toggle to compare.
- Idle rotates three takes, plus random extras (yawn, look around, smooth skirt, sway).
- W frames are generated (rose hidden), never mirrored.
- Phones: fullscreen + landscape lock on the first tap (Android); rotate overlay when upright;
  manifest for "Add to Home Screen" (the only fullscreen on iPhone).
- Frames: studio/scripts/room_frames.py <out> (picks, trimming, jump split, spritesheets).

## Later

- A gallery that shows Tia's evolution (Marco, 2026-12-04). Keep every round's outputs.

## Open

- Tiled map for the rooms.
- Number of rooms for a first version, and what each room teaches.
- Whether a Runway Rush bonus round comes later (the mix suggested on 2026-12-01).
