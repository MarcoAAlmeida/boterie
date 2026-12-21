# @jah: catalogue of outfits, sheets, illustrations and animations

Agreed with Marco 2026-12-20. This is the order sheet for everything jah: the LoRA's dataset
(chapter 2 of the LoRA notes on jaime.stream), the character sheets, the illustrations for the
site, and the sprites of the platformer and the fighting game. The look itself is in
[canon.md](canon.md); this file says what to make of it.

Every item has an id. Files, batches and sprite folders use these ids, so a picture can always
be traced back to its line here.

## Rules

- **LoRA first.** The LoRA draws the stills: sheets, illustrations and the key poses of every
  animation. The games can wait for it (Marco, 2026-12-20).
- **Key poses, then motion.** Every animation below is listed as key poses (K1, K2, ...). The LoRA
  draws each key pose; Wan 2.2 animates only between neighbouring key poses (first-and-last-frame
  mode). Never one clip from standing to standing across a whole move.
- **Real turns.** Tia Retrô's turns were one clip between her E and W standing sprites, and she
  spins like a doll hung by a thread (Marco hates it). A real turn: the head and eyes lead, one
  foot steps out so the legs are apart, the arms go out for balance, the body comes round over
  the planted foot, the feet close. The same goes for twirls and pivots.
- **Not lopsided.** Nothing on jah is on one side only, so W (facing left) is E mirrored. Sprites
  are made facing E. Outfits must keep it that way (no one-sided badge or pocket that matters).
- **Cartoon, never cruel.** jah is a nod to the Lion of Judah. Hits, falls and knock-outs are
  cartoon: a bounce, stars when dizzy, a sulk when he loses. Never anything that looks injured
  or dead. No blood, no weapons beyond the blowpipe that fires seeds.
- **Eye rule** from the canon: solid black dot eyes with one white highlight; in fighting and
  aiming poses he looks at the target, not at the viewer.
- **Few frames.** As for Tia: hold a frame instead of drawing near-copies, reuse frames between
  animations (the "same as" column), play some animations back and forth.

## Outfits

| Id | Outfit | What he wears | Status | Sprites |
|---|---|---|---|---|
| `jeans` | Relaxed jeans (default) | light denim jacket, white t-shirt, dark blue jeans with rolled cuffs, red sneakers with white soles | in canon ("Neutral"), picks exist | full platformer set |
| `gi` | Karate gi | gi in jah's colours, barefoot. Proposal: mint gi `#4ed8af` (his ears), crimson belt `#d6313b` (his mane), black trim; sleeves on. Not Ken's red sleeveless gi | new; colours to confirm | full fighter set |
| `beach` | Beachwear | Hawaiian shirt (light blue, red hibiscus), khaki shorts, flip-flops, dark glasses | in canon, add the glasses | later |
| `suit` | Corporate | charcoal suit, white shirt, black tie, black shoes; variant `suit-bun` with the mane tied in a bun | in canon, picks exist | later |
| `nerd` | Corporate nerd | short-sleeved button shirt with a pocket full of pens and a pocket calculator, khakis, round glasses, a badge on a lanyard. No logo, no real company's name | new | later |
| `fatigues` | Fatigues | olive field jacket with pockets, cargo trousers, black combat boots, no insignia | in canon, fight picks exist | later (platform shooter) |

"Later" outfits get sheets and illustrations through the LoRA at once; their sprite sets come
after the two full sets, whole or for a few moves.

## Character sheets

| Id | Sheet | Per outfit |
|---|---|---|
| `sheet-turn` | Turnaround: 8 directions (front, front-3/4 E, side E, back-3/4 E, back, and the mirrors) | yes |
| `sheet-faces` | Expressions: calm smile, big smile, laugh, surprised, puzzled, determined, sulky, sleepy, dizzy (stars), shouting (roar) | jeans only |
| `sheet-poses` | The key poses of the animations below, on one page per group | jeans, gi |
| `sheet-outfits` | All six outfits standing, side by side, same scale | one sheet |

## Illustrations (notes and site navigation)

Scenes, not white backgrounds: these are what the 35 current picks lack, and chapter 2 needs a
few of them in the dataset so the LoRA learns that jah lives in rooms too.

| Id | Scene | Outfit | Use |
|---|---|---|---|
| `ill-computer` | working on a computer at a desk, the screen lit, a mug | nerd | research topics, the notes index |
| `ill-keyboard` | typing on a keyboard, close, paws on the keys | nerd | code-heavy notes, changelogs |
| `ill-presentation` | giving a presentation, pointing at a chart on a screen | suit | introductions, topic overviews |
| `ill-report` | scratching his head over the results in a printed report | jeans | "what failed" sections, results that disappoint |
| `ill-sunbathing` | sunbathing on a beach towel, dark glasses, a drink with an umbrella | beach | holidays, quiet pages, "nothing here yet" |
| `mascot-front`, `mascot-portrait`, `mascot-thumbs-up`, `mascot-two-thumbs-up` | the mascots | jeans | in `keep/mascot/` already |

## Animations

Columns: **Id**; **Use** (P platformer, F fighting game, S story and site); **IK** the IKEMEN GO /
M.U.G.E.N action number where there is one (from KFM's `kfm.air`, the engine's sample fighter);
**Kind** (loop, once, or hold for a single pose); **Key poses**; **Same as**: frames shared with
another animation; **Have**: a pick in `picks/` that can serve as a key pose already.

### Standing and moving

| Id | Use | IK | Kind | Key poses | Same as | Have |
|---|---|---|---|---|---|---|
| `idle` | P S | | loop | K1 relaxed stand, K2 breath in (chest up, mane lifts) | | `pose-idle` |
| `idle-hips` | P S | | loop | K1 paws on hips, K2 breath in | | |
| `idle-arms` | P S | | loop | K1 arms crossed, K2 breath in, a slow blink | | |
| `stance` | F | 0 | loop | K1 fighting stance (side on, fists up, knees bent), K2 bob down | | `pose-defend-standing` (close) |
| `walk` | P | | loop | K1 contact R, K2 passing, K3 contact L, K4 passing | | |
| `walk-fwd` | F | 20 | loop | K1–K4 as `walk`, in stance | | |
| `walk-back` | F | 21 | loop | K1–K4 stepping back in stance | | |
| `run` | P F | 100 | loop | K1 contact, K2 push-off, K3 flight (both feet off), K4 contact other foot | | `pose-run` |
| `dash` | P | | once | K1 crouch-lean, K2 lunge (body low, mane streaming back), K3 brake | | `pose-dash` |
| `hop-back` | F | 105 | once | K1 crouch, K2 hop back in the air, K3 land in stance | | |
| `crouch-down` | P F | 10 | once | K1 stand, K2 crouch | | |
| `crouch` | P F | 11 | loop | K1 crouch, K2 breath | | `pose-crouch` |
| `crouch-up` | P F | 12 | once | `crouch-down` backwards | `crouch-down` | |
| `crouch-low` | P | | hold | ultra-low crouch, to slip under things | | `pose-ultra-low-crouch` |

### Turns

All real turns: no clip from E straight to W.

| Id | Use | IK | Kind | Key poses | Same as | Have |
|---|---|---|---|---|---|---|
| `turn-front` | P | | once | K1 stand E, K2 head and eyes turn to the camera, K3 front foot steps out toward the camera (legs apart, arms out), K4 facing the camera, weight on the planted foot, K5 other foot swings round, K6 feet close, standing W | | |
| `turn-back` | P | | once | as `turn-front`, but turning away: K4 seen from the back | | |
| `turn-run` | P | | once | K1 running E, K2 skid (front foot planted, body leaning back, arms out), K3 pivot on the planted foot, K4 push off running W | | |
| `turn-fight` | F | 5 | once | K1 stance E, K2 hop-pivot (feet switch, fists stay up), K3 stance W | | |
| `turn-crouch` | F | 6 | once | K1 crouch E, K2 shuffle-pivot low, K3 crouch W | | |

### Jumps and walls

| Id | Use | IK | Kind | Key poses | Same as | Have |
|---|---|---|---|---|---|---|
| `jump-start` | P F | 40 | once | K1 crouch before take-off | `land` K1 | `pose-jump-takeoff` |
| `jump-up` | P F | 41 | once | K1 push-off, K2 rising, legs tucked, arms up | | `pose-jump-air` |
| `jump-fwd` | F | 42 | once | K1 push-off, K2 rising forward, a knee up | | |
| `jump-back` | F | 43 | once | K1 push-off, K2 rising backward, arms back | | |
| `jump-peak` | P | | hold | K1 top of the jump, mane floating | | |
| `fall` | P F | | loop | K1 falling, arms up, mane lifted, K2 legs reaching down | | |
| `land` | P F | 47 | once | K1 squash (knees bent, paws down), K2 stand | `jump-start` K1 | `pose-landing` |
| `leap-rise` | P | | once | K1 running push-off, K2 long stride in the air, body forward | | |
| `leap-fall` | P | | loop | K1 stride, front leg reaching, K2 mane streaming | | |
| `leap-land` | P | | once | K1 land on the front foot, K2 run on | `run` K1 | |
| `bump` | P | | once | K1 bonk into a wall (face squashed, stars), K2 step back rubbing his nose, K3 stand | | |
| `wall-slide-face` | P | | loop | K1 clinging, facing the wall, paws and feet on it, K2 slip a little | | |
| `wall-slide-away` | P | | loop | K1 back to the wall, one foot against it, K2 slip | | `pose-wall-slide` |
| `wall-kick` | P | | once | K1 push off the wall, body stretched, K2 in the air facing away | | |

### Guarding

| Id | Use | IK | Kind | Key poses | Same as | Have |
|---|---|---|---|---|---|---|
| `guard-start` | F | 120 | once | K1 stance, K2 arms crossed up in front | | |
| `guard-start-crouch` | F | 121 | once | K1 crouch, K2 crouching guard | | |
| `guard-start-air` | F | 122 | once | K1 air guard, arms crossed, knees up | | |
| `guard` | F | 130 | loop | K1 standing guard | | `pose-defend-standing` |
| `guard-crouch` | F | 131 | loop | K1 crouching guard | | `pose-defend-crouch` |
| `guard-air` | F | 132 | loop | K1 air guard | `guard-start-air` K1 | |
| `guard-end` | F | 140 | once | `guard-start` backwards | `guard-start` | |
| `guard-end-crouch` | F | 141 | once | `guard-start-crouch` backwards | `guard-start-crouch` | |
| `guard-end-air` | F | 142 | once | `guard-start-air` backwards | `guard-start-air` | |
| `guard-hit` | F | 150 | once | K1 pushed back, arms still up, feet sliding | | |
| `guard-hit-crouch` | F | 151 | once | K1 pushed back low | | |
| `guard-hit-air` | F | 152 | once | K1 pushed back in the air | | |
| `guard-break` | F | (IKEMEN state) | once | K1 arms knocked apart, eyes wide, K2 stagger | `hit-high-hard` | |

### Getting hit (cartoon)

Light, medium and hard are the same poses held for longer and pushed further: draw `hard`, take
the lighter ones from its first frames.

| Id | Use | IK | Kind | Key poses | Same as | Have |
|---|---|---|---|---|---|---|
| `hit-high-light` / `-medium` / `-hard` | F | 5000 / 5001 / 5002 | once | K1 head snaps back, eyes squeezed, mane flying, K2 lean back | | `pose-hurt` |
| `hit-high-recover-light` / `-medium` / `-hard` | F | 5005 / 5006 / 5007 | once | K1 lean back, K2 stance | | |
| `hit-low-light` / `-medium` / `-hard` | F | 5010 / 5011 / 5012 | once | K1 doubled over, paws at his tummy | | |
| `hit-low-recover-light` / `-medium` / `-hard` | F | 5015 / 5016 / 5017 | once | K1 doubled over, K2 stance | | |
| `hit-crouch-light` / `-medium` / `-hard` | F | 5020 / 5021 / 5022 | once | K1 crouching, knocked back | | |
| `hit-crouch-recover-light` / `-medium` / `-hard` | F | 5025 / 5026 / 5027 | once | K1 knocked back, K2 crouch | | |
| `hit-back` | F | 5030 | once | K1 thrown back, arms forward, feet off the ground | | |
| `hit-transition` | F | 5035 | once | K1 between hit and fall | `hit-back` | |
| `air-recover` | F | 5040 | once | K1 tuck and flip, K2 land in stance | | |
| `fall-up` | F | 5050 | once | K1 knocked into the air, flat, K2 rising | | |
| `fall-up-high` | F | 5051 | once | K1 knocked high, spinning slowly | `fall-up` | |
| `fall-down-high` | F | 5061 | once | K1 coming down from high | `fall-up-high` | |
| `tripped` | F | 5070 | once | K1 feet swept, K2 falling on his back | | |
| `lie-hit` | F | 5080 | once | K1 lying, bounced a little | `lie-down` | |
| `lie-hit-up` | F | 5090 | once | K1 lying, knocked up into the air | `fall-up` | |
| `ground-hit` | F | 5100 | once | K1 lands flat, dust puff | | |
| `ground-hit-high` | F | 5101 | once | K1 lands flat from high, bigger puff | `ground-hit` | |
| `bounce` | F | 5160 | once | K1 bounces up off the ground, limbs loose | | |
| `bounce-land` | F | 5170 | once | K1 lands again | `ground-hit` | |
| `lie-down` | F | 5110 | hold | K1 on his back, eyes closed, mane spread | | |
| `get-up` | F | 5120 | once | K1 lying, K2 sitting up shaking his mane, K3 kneeling, K4 stance | | |
| `ko` | F | 5150 | hold | K1 out cold on his back, stars circling: cartoon, never "dead" | | `pose-knocked-out` |
| `recover-low` | F | 5200 | once | K1 roll on the ground, K2 stance | | |
| `recover-air` | F | 5210 | once | K1 flip in the air, K2 land in stance | `air-recover` | |
| `dizzy` | F | 5300 | loop | K1 swaying, stars over his head, eyes as spirals, K2 sway the other way | | `pose-dazed` |
| `dizzy-fall` | F | (IKEMEN state) | once | K1 dizzy, K2 sits down hard | | |
| `hurt` | P | | once | K1 knocked back a step, startled, K2 stand | `hit-high-light` | `pose-hurt` |

### Attacks

The basic hits are the same set every IKEMEN fighter has. Light and strong differ in reach and
wind-up. Key poses: K1 wind-up, K2 hit (arm or leg fully out), K3 back to stance.

| Id | Use | IK | Kind | Key poses | Have |
|---|---|---|---|---|---|
| `punch-light` | F | 200 | once | jab | `pose-punch` |
| `punch-strong` | F | 210 | once | straight punch, whole body behind it | |
| `kick-light` | F | 230 | once | front kick, knee height | |
| `kick-strong` | F | 240 | once | roundhouse kick | `pose-roundhouse-kick` |
| `crouch-punch-light` | F | 400 | once | low jab | |
| `crouch-punch-strong` | F | 410 | once | rising paw (to the chin, cartoon) | |
| `crouch-kick-light` | F | 430 | once | low poke kick | |
| `crouch-kick-strong` | F | 440 | once | sweep | |
| `jump-punch-light` | F | 600 | once | quick paw jab in the air | |
| `jump-punch-strong` | F | 610 | once | downward paw swipe | |
| `jump-kick-light` | F | 630 | once | knee | |
| `jump-kick-strong` | F | 640 | once | flying kick, leg straight | |
| `throw-try` | F | 800 | once | K1 reach forward, paws open | |
| `throw` | F | 810 | once | K1 grab, K2 judo-style hip throw, K3 stance | |

When the other fighter throws jah, IKEMEN shows jah in his own hit and fall poses (KFM's 820 is
drawn with the thrown character's sprites), so no extra action is needed for that.

### Specials and supers

KFM's are kung fu; jah's are his own. The first two come from Marco's pictures (2026-12-20); the
rest are proposals. Each special has light, strong and fast versions that share frames. Big
effects (beam, flames, waves, seeds) are separate effect sprites drawn over jah, so his own
frames stay clean and the effect can loop or stretch on its own.

| Id | Use | What it is | Key poses | Effect |
|---|---|---|---|---|
| `super-roar` | F | **The roar beam.** Feet planted wide, he leans in and roars a huge cone of energy across the whole screen: crimson at the edges, yellow, a white-hot core, sparks flying off it | K1 inhale: chest up, head back, mane puffed; K2 lean in, jaw wide open, the beam starts; K3 hold the roar (the beam at full length), mane blown back by it; K4 close the mouth, back to stance | `fx-roar-beam` |
| `super-blaze` | F P | **The mane blaze.** Powering up: wide stance, fists clenched at his sides, his mane flares into a column of flame (red outside, yellow, white core), eyes still solid dots. In the fighter it charges the super meter; in the platformer it can be a power-up | K1 stance, K2 crouch a little, fists down, K3 straighten, chest out, the flame rises (hold while charging), K4 the flame dies down, stance | `fx-mane-flame` |
| `sp-roar` | F | the small roar: a short shout that sends a sound wave along the floor (the everyday projectile; `super-roar` is its big brother) | K1 inhale, K2 roar, mouth wide, K3 stance | `fx-sound-wave` |
| `sp-pounce` | F | a leap forward, paws first | K1 crouch, K2 flying forward, K3 land | |
| `sp-mane-spin` | F | spinning attack, the mane a whirl: a real spin with stepping feet, not a doll | K1 step out, K2–K4 quarter turns with the feet stepping, K5 stance | |
| `sp-uppercut` | F | rising paw uppercut, jumping with it | K1 crouch, K2 rising, paw up, K3 land | |
| `sp-seed` | F P | the blowpipe fires a seed | K1 aim, K2 blow | `fx-seed` |

### Effects

Drawn on their own, on a flat background, keyed and palette-mapped like jah's frames.

| Id | Kind | What |
|---|---|---|
| `fx-roar-beam` | start, loop, end | the beam: a cone from his mouth widening across the screen; crimson `#d6313b`, yellow, white core, sparks; the loop is the beam flickering at full length |
| `fx-mane-flame` | start, loop, end | the flame column around his head and mane, from the shoulders up, a white core over his head |
| `fx-sound-wave` | loop | rings travelling along the floor |
| `fx-seed` | loop | the seed in flight, spinning |
| `fx-hit` | once | the spark where a hit lands (light, strong) |
| `fx-guard` | once | the flash on a blocked hit |
| `fx-dust` | once | dust puff for landings, falls and skids |
| `fx-stars` | loop | the stars circling his head when dizzy or out cold |

### Around the match

| Id | Use | IK | Kind | Key poses | Have |
|---|---|---|---|---|---|
| `intro` | F | 190 | once | K1 walks in, K2 bows (gi), K3 stance | |
| `taunt` | F | 195 | once | K1 flicks his mane, K2 beckons with one paw | |
| `win` | F | 181 | once | K1 two thumbs up, K2 a happy roar to the sky | `mascot-two-thumbs-up` |
| `lose` | F | 170 | once | K1 sits down, K2 sulks, arms crossed (cartoon, no injury) | |

### Idle extras (played after a few idle seconds, each back to standing)

| Id | Use | Kind | Key poses |
|---|---|---|---|
| `x-stretch` | P S | once | K1 stretch like a cat, front paws forward, back arched, K2 stand |
| `x-mane-shake` | P S | once | K1 head down, K2 shake (mane flying both ways), K3 stand, mane fluffed |
| `x-look` | P S | once | K1 looks around, head toward the camera, K2 back |
| `x-thumbs-up` | P S | once | K1 thumbs up to the camera | 
| `x-yawn` | P S | once | K1 big lion yawn, mouth wide, paw over it, K2 stand, a blink |

### Story and site

| Id | Use | Kind | Key poses |
|---|---|---|---|
| `wave` | S P | once | K1 paw up, K2 wave left, K3 wave right |
| `talk` | S | loop | K1 mouth open, a paw gesturing, K2 mouth closed |
| `happy` | S P | once | K1 little hop, paws clasped, K2 land, big smile |
| `twirl` | S P | once | outfit-change spin: a real spin with stepping feet and arms out, K1–K4 quarter turns |
| `head-scratch` | S | loop | K1 scratching his mane, puzzled, K2 head tilted |

### Platform shooter (fatigues)

| Id | Use | Kind | Key poses | Have |
|---|---|---|---|---|
| `aim` | P | hold | K1 aim the blowpipe | `fatigues-aim-blowpipe` |
| `shoot` | P | once | K1 aim, K2 blow | `fatigues-blow-blowpipe` |
| `shoot-run` | P | loop | `run` with the blowpipe held | |

## Counts

- Outfits 6 (and `suit-bun`), sheets 4 kinds, illustrations 5 new plus 4 mascots.
- Animations: 123 ids, plus 8 effects. 92 are for the fighter (every standard KFM action, jah's specials
  instead of KFM's, and IKEMEN's guard break and dizzy fall) and 41 for the platformer, the
  site and the shooter; 10 of them (run, crouch, jumps, the blowpipe, the mane blaze) are used by both.
- Distinct things to draw are far fewer than ids: the hit strengths, the guard ends and the
  recoveries reuse other frames (the "same as" column).

## How it is made (the plan, chapter by chapter)

1. **Chapter 2, the dataset.** The picks plus what is missing: side and back views, a few scenes
   (the illustrations above), the new outfits. Captions keep jah apart from outfit, pose and
   setting. Decide a drawing LoRA (Qwen-Image) or an editor LoRA (Qwen-Image-Edit 2511), or both.
2. **Chapter 3, training** on a rented GPU (ask Marco before renting).
3. **Chapter 4, does it hold?** Sheets, illustrations and key poses, against the plain editor.
4. **Sheets and illustrations** from the LoRA.
5. **Chapter 5, sprites.** Key poses from the LoRA, Wan between neighbouring keys, cut out,
   128 px, fixed palette. `jeans` platformer set first, then the `gi` fighter set.

The stand-in frames in `anim/` (the first platformer test scene) will be replaced by these.
