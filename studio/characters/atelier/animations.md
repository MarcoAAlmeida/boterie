# Tia Retrô: animation list

Agreed 2026-11-30. This is the order sheet our own PixelLab-style pipeline works from: one
reference image of Tia in → these frames out. No manual pixel touch-up.

- Sprite height: 128 px, in a 960x540 landscape game screen shown at 2x on 1080p phones.
- Master art: the flat-style chibi from Qwen-Image-Edit 2511 (outputs/tia-explore-1-qwen/flat,
  local only).
- Every frame carries a foot anchor and its own duration, so she doesn't slide between frames.
  The structure comes from IKEMEN GO's .air files. PixiJS plays the frames with AnimatedSprite.
- The rose is on one side of her head: facing E (right) it shows, toward the camera; facing W
  (left) it is on the far side, hidden (Marco, 2026-11-30). So W is not a plain mirror of E.
  Plan: mirror the E frames and lock a W head without the rose onto every frame (sprite-studio's
  head lock), made from a W master. Directions: E first, others later.
- A fixed Tia palette for every frame, so the green eyes, red rose and outline colour never
  flicker.

| Animation | Frames | Notes |
|---|---|---|
| idle | 4 | breathing; play back and forth (1-2-3-4-3-2) |
| walk | 6 | |
| run | 6–8 | the skirt swings: the hardest test of frame consistency |
| turn | 2 | instead of an instant flip |
| jump start | 1–2 | crouch before take-off; shares a frame with land |
| rise | 1–2 | the game picks rise or fall from her vertical speed |
| peak / fall | 2 | |
| land | 2 | a small squash |
| dash | 3–4 | the jah platformer already has a dash state |
| hurt | 2 | knocked back, nothing graphic |
| twirl | 6–8 | shows off the dress; used for outfit changes and in short clips |
| wave / talk | 3–4 | story scenes and dialogue |
| happy | 4 | story reactions |

About 50–60 frames per outfit. Each new outfit repeats the whole set, so keep the list short.

## How the frames are made (decided 2026-12-01)

- One short Wan 2.2 image-to-video clip per action, not one long performance (long clips drift,
  and each animation needs its own clean loop or ending).
- Every clip starts from the same picture: the 128 px sprite enlarged exactly 4x, same spot,
  flat bright blue background (0x0064ff). Blue, not green: Tia has green eyes and green rose
  leaves; magenta clashes with the red skirt and the pink dress.
- Processing: shrink each frame by exactly 4 (back onto her own pixel grid), key the blue, map
  onto the fixed palette. No added outline: her own 1 px line from the sprite carries through
  (Marco preferred it over an extra ring and over a thinned line). No head pasting: sprite-studio's
  re-snap and head lock made the frames mushy, so it is not used for this.
- Loops (idle, walk, run) are cut to one full cycle. One-offs start and end standing: given a
  long enough clip the skirt settles on its own, and Wan's first-and-last-frame mode pins the
  ending to the start pose.
- 3 seeds per action; keep the one where she stays most herself. Nothing is touched by hand.

## Clip list, direction E, red gingham

Round 1 (now): playable.

| Clip | Kind | What she does |
|---|---|---|
| idle | loop | stands relaxed, gentle breathing, a soft blink |
| walk | loop | easy walk in place, arms relaxed close to the body, swinging gently and evenly |
| run | loop | light quick run in place, leaning slightly forward, knees up, both feet briefly off the ground |
| jump | back to standing | small crouch, springs straight up, skirt puffs on the way down, soft landing, skirt settles |

Later rounds (agreed, not made yet):
- Idle extras, played after a few idle seconds, each back to standing: yawn (hand over mouth),
  look around (head toward the camera and back), smooth skirt (brushes it flat, a little proud),
  sway (as if humming).
- Round 2: dash (lunge forward, skirt trailing), turn (ends facing left, so the rose ends out of
  view), hurt (small startled stumble back, nothing violent).
- Round 3: twirl (full spin, skirt flares and settles; the outfit-change moment), wave, talk,
  happy (little hop with clasped hands).

## Outfits

Real dresses from the store, photos in outfits/ (`*-orig.jpg` as received; `*.png` with the
Photoroom watermark painted out, used as Qwen edit input). All three share the store's cut:
sweetheart neckline with a folded collar, high waistband, full circle skirt. So the animations
are built once in one outfit, then each frame gets the new fabric: Qwen edit with the frame as
image1 and the dress photo as image2 ("dress her in this dress, keep the pose").

| Outfit | File | At 128 px |
|---|---|---|
| Red gingham, red bodice, fabric buttons, red ruffle | gingham-red | simplify (agreed with Marco 2026-11-30): bigger, fewer checks |
| Pink polka dot, white halter top and ruffle | polka-pink | a few fixed dots, the same in every frame, so they don't shimmer |
| Navy, plain, bows on the straps | navy-solid | lighter edge so the outline doesn't vanish into the dress |

Sprites simplify patterns; dialogue portraits stay close to the real fabric.

How to keep the frame count down (borrowed from IKEMEN):
1. Hold a frame with a longer duration instead of drawing near-identical frames.
2. Reuse frames: jump start and land share a crouch; rise and fall share poses with only the
   hair and skirt changed.
3. Play animations back and forth (idle, happy).
