# Estela Vidal (Dalva's archnemesis)

Started 2026-12-26. No master image yet: the four picks below show slightly different women.

## Who she is (decided by Marco)
- About 45, blonde. A rival reporter, more experienced than Dalva (35) and envious of her youth.
- She framed Dalva for spreading false news. Dalva doesn't know it was her.
- She secretly writes the column "Estrela Vésper". Only the newspaper's owner (no name yet) knows.
- Classy, clever and bitter. She smokes.
- Sexy, but never overtly: cut, posture and gaze do it, not bare skin.
- Star-shaped diamond earrings with every outfit (approved 2026-12-26): the clue to the column, in plain sight. (The brooch tried in
  run 1 came out in none of the picks; the evening pick has a star earring.)
- Slim but clearly older: thin, sharp and severe. Silver temples, shorter set hair (Marco, 2026-12-26).
- Dresses by preference. Several outfits, one of them riding gear with riding boots, for fighting.

## Picks (Marco, 2026-12-26, run 1)
- `picks/portrait.png` (B1.3), `picks/day.png` (B2.2), `picks/riding.png` (B3.2), `picks/evening.png` (B4.3).
- All from Dalva's recipe: SDXL 1.0 base + Pulp Cover Art 0.8, dpmpp_2m karras, CFG 7, 30 steps, 832x1216.
- Krea 2 was rejected: too photo-realistic, and she looked too young. Keep the loose, visible brushwork.

## Picks (Marco, 2026-12-26, run 3): these replace run 1's
- `picks-3/portrait-a.png` (A1.4), `portrait-b.png` (A1.8), `day.png` (A2.8), `typewriter.png` (A3.6). Same recipe as Dalva's,
  prompts in `studio/batches/estela-3-sdxl.json`.
- The dress without the slit and the evening gown with sleeves and stole are approved (`clothes/`), but with the picked
  face, not the grey-haired one.

## Proposed (not decided)
- Two faces: the warm smile in public (A1.4, A1.8), the cold stare when she is alone (A3.6).
- Colours: petrol blue, black, cream and silver. Never yellow, which is Dalva's.
- Her everyday face is warm and sympathetic, because Dalva takes her for a friend.

## Outfits (as in the picks)
| Outfit | What she wears |
| --- | --- |
| Day (default) | fitted petrol-blue dress, high collar, three-quarter sleeves, wide black belt, mid-calf, no slit, black heels |
| Riding (main, and for fighting) | petrol-blue riding jacket, white neck scarf, cream breeches, tall black boots |
| Riding with skirt | the same jacket, scarf and boots, with a petrol-blue skirt |
| Evening | black velvet gown with long sleeves, petrol-blue satin stole |
| Coat dress | petrol-blue, wide collar, black belt, white gloves, black handbag |

## Prompt rules
- Run 2 was rejected (Marco, 2026-12-26): too young, too fit, "not exactly a lady, this is a girl", no older than 30.
- Ageing only her face, mildly, fails. The models make women young: ask for 55 to get 45, and describe the whole
  body, hair and posture, never a pin-up pose.
- Batches: `studio/batches/estela-1-krea.json`, `estela-1-sdxl.json`.
- Next: `estela-5-outfits.json`, `-faces`, `-views` and `-moves`.

## Run 5 (2026-12-26): face settled, fighter test
- One face, from `picks-3/typewriter.png`. Master for views: `master-day.png` (golden hair, silver temples, star earrings).
- The first Mature test (`estela-5-moves`) was rejected: poses differ from hers, and it looks like a cartoon, not pulp.
- Every drawing the fighter needs: `ikemen/poses.md` (382).
- Next: `estela-6-heads`, `-scenes`, `-moves`, then the LoRA (25 to 30 pictures, Dalva's recipe), then the 382 drawings.
- Marco's marks: 13 kept in `picks-5/`. Her face is the one in the D pictures (expressions, typewriter). The A outfits show other
  women: keep the clothes, replace the heads.
- She fights in the split petrol-blue dress ("the dress is great"). Hair is short; the long hair of the riding skirt is wrong.

## Run 6 (2026-12-26): picks and training set
- 15 kept in `picks-6/`. The front close-ups were all too young; the day dress and the evening gown had badly placed heads.
- Moves accepted: slash (C2.2), fall (C6.1), stance (D1.2), all four-frame sheets with recoloured guides. Rejected: every large
  single figure but the stance; the kick ("almost there, movement lacks the breadth of original": in frame 4 her leg stays up).
- LoRA v1: trigger `estelavidal`, 27 targets (`scripts/make-dataset-estela.py`, `training/estela-v1.yaml`). Then `estela-7-moves`.

## The story behind it all
- See `../story.md` (Marco, 2026-12-30): the forty men on the ship, the newspaper's owner, why Dalva was silenced.
