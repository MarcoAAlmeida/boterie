# Plan: the opening of issue 2 as a film

For the next session (Marco, 2026-12-29: "leave the scene production for tomorrow, but clearly planned"). Stills: `art/opening-*.png`, all approved. Shot list: `opening-issue-2.md`.

A start and an end picture work only when both have the same camera and place. That is true for 1a-1b, 2a-2b and 4a-4b. The others are cuts between shots: each needs a picture of its own to start from or to end on.

| Clip | Starts on | Ends on | What moves | Length used | Sound |
| --- | --- | --- | --- | --- | --- |
| 1 | dock without the taxi (*to draw*) | 1a | Fade in. The taxi rolls in from the left and stops | 4 s | harbour, tyres on wet stone, engine |
| 2 | 1a | 1b | The engine stops; Dalva gets out on the far side and looks at the warehouse | 3 s | door, steps |
| 3 | 2a | 2b | She looks at the gate; stillness, then the flash in the windows and the gap | 4 s | silence, then a deep blast |
| 4 | 3a | free | Kata: slow moves, back to the stance | 4 s | breath, bare feet on wood |
| 5 | hands drawn back, camera of 3b (*to draw*) | 3b | He gathers the light and throws the Hadouken | 3 s | hum rising, shout, blast |
| 6 | 3c | free | The gate creaks; his eyes search | 2 s | creak |
| 7 | 4a | 4b | Awe turns into the smile, hands go to her waist. "Bah, que luz e essa nas tuas maos?" | 5 s | her line |
| 8 | 5a | free | He lowers his hands, annoyed | 2 s | cloth |
| 9 | 5b | free | "Nao e da sua conta." Hold, fade out | 4 s | his line |

About 31 s. Then the fight starts in the same warehouse.

## Making it
- MiniMax H3 with first and last picture (`workflows/minimax-h3-fl2v-headlights.api.json`; it was tested on the bridge scene). It makes the sound and the voices too. Its shortest clip is 124 frames (5.2 s), so each clip is cut to the length used.
- Three takes of each clip. Marco picks on the studio page, as films. Clips 7 and 9 matter most: faces and speech.
- Lines with the right accents: "Bah, que luz é essa nas tuas mãos?" and "Não é da sua conta."
- Join with `film-join.py`; match the colours at the joins (`kata-join.py`). The game needs VP9 (webm): H.264 plays as a black screen.
- The flash in clip 3 and the ball in clip 5 are the same Hadouken: same blue, same blast.
- Pod: RTX PRO 6000, Secure, USD 2.69/h on 2026-12-28 (check again). Estimate: 27 takes, 1 to 1.5 h, USD 3 to 4. Needs Marco's yes.
- Then in the game: replaces `kata-dawn.webm`, issue 2's texts are rewritten for Ryo, the fight's stage is `art/warehouse.png`.

## Made on 2026-12-29

- Two cuts, both on the studio run `ryo-film`, group `whole`: `ryo-film.py join` (52 s, the model's own sound; `opening.wav` for remixing) and `ryo-kubrick.py` (85 s, no voices, all sound made in code). Marco has yet to choose.
- 14 takes at about 4 min 6 s each on an RTX PRO 6000. Camera moves come from cropping the first and last picture of a clip differently.
- Extra clips: `c4b` links the kata to the Hadouken, `c5b` is Ryo's face just before the throw.
- "No music" in the prompt is not always obeyed. `film-dry.py` takes music out and keeps breath and steps.
- Accent: writing Ryo's line in katakana was tried in take 2; "deep voice" had made him sound like an American film star. Marco has yet to hear take 2.
- A big light brings a big bang. For a soft glow, say so and describe the sound too.
- The studio page takes films up to 40 MB.
- A third cut, `ryo-tarkovsky.py` (125 s, no voices, sound made in code): brown until the light brings colour, water and rain indoors. Marco's idea: memories of the family and of the seven during the throw, 8 s at most, black and white and fuzzy.
- `super-eyes.png` has blue irises. Use `super-eyes-brown.png` (film and super move): Ryo's eyes are dark brown.
- A fourth cut, `ryo-glauber.py` (79 s, black and white, every cut on the beat): cordel woodcuts, a fight made from Ryo's own game moves (`ryuanim.air` + `ryo-guides/ryo-all/frames.json`), the run to the sea.
- Never put a sun with rays behind Ryo: it is Japan's war flag. No strobes: at most three flashes a second.
