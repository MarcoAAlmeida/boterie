# Songs and stage themes in Pulp Fight

Checked on 2026-12-29 in `pub/pulp-fight`.

**There are three songs**, all from Pixabay (updated 2026-12-30):

- "Jazz Drums" by aktasok, 0:54, the default: all 20 stages, versus, victory and "continue". It replaced "The cheeky shuffle" (ours, made with ACE-Step), which Marco had removed.
- "The Best Jazz Club In New Orleans" by Paolo Argento: the main menu and the credits.
- "Suspenseful Jazz - Film Noir Music" by Sonican: the selection screen.

A stage gets its own with `music = "<file>"` in its `roster.toml` entry, after the file is in `game/sound/` and has a `[[song]]` entry with its author.

## Stages

"Before" is the song in the older copy in `C:/Games/Pulp-Fight`, for the mood only: the repo's rule is no recordings from other games.

| Stage | File | Whose fight | Now | Before |
| --- | --- | --- | --- | --- |
| Warehouse at dawn (ours) | pulp-dawn | Dalva (web), Ryo Nakamura, Ryu | jazz-drums | Street Fighter 5 - Ryus Theme (SFV OST).mp3 |
| Newspaper roof (ours) | pulp-roof | Sakura, Ken | jazz-drums | SFEX Blair Theme.mp3 |
| The newspaper roof (ours) | estela-roof | Estela Vidal, Mature | jazz-drums | SFEX Blair Theme.mp3 |
| Behind the club (ours) | bootleg-alley | Bootleg Dalva, Yuri | jazz-drums | none |
| Mountainside Temple | kfm | Dalva | jazz-drums | kfm.mid |
| South Beach | KOFXI_South_Beach_Stage | King | jazz-drums | KOF XI OST - King.mp3 |
| Chun-Li's Stage (Chinese Rumble) | chunlistage | Chun-Li | jazz-drums | chunli.mp3 |
| Mikonos Island | MikonosIsland_Zoom | Cammy | jazz-drums | STREET FIGHTER V - Cammy Theme.mp3 |
| Street Brawl | STREET_BRAWL | Poison | jazz-drums | STREET_BRAWL.mp3 |
| Mai's Stage | FFSP_Mai_Stage_Wide | Mai | jazz-drums | FFSP_Mai_Theme.mp3 |
| Happy Birthday Eliza! | birthday-wide-cps | Eliza | jazz-drums | The Theme Of Eliza Masters.mp3 |
| Garnet Sky | sfex-sky | Blair | jazz-drums | SFEX Blair Theme.mp3 |
| Worth of my Fists | YDA_CVS_Gouki | Akuma | jazz-drums | Street Fighter Alpha 2 - Akuma Theme.mp3 |
| Training Room 720 | stage0-720 |  | jazz-drums | none |
| Training Room | stage0 |  | jazz-drums | none |
| Training Stage | stage1 |  | jazz-drums | none |
| Training Stage Z | stageZ |  | jazz-drums | none |
| Interactive Training Stage | interactivestage |  | jazz-drums | none |
| Third Heights | stage3d |  | jazz-drums | none |
| Third Heights (outline) | stage3d_outline |  | jazz-drums | none |

## Other music

| Where | File | Whose |
| --- | --- | --- |
| Ryo wins | `chars/Ryo/ryuwin.mp3` | Came with Ryu's folder; not ours. Dalva, Bootleg, Estela and King have no win music |
| Cammy, Sakura, Yuri, Akuma, Ryu and Evil Ryu win | `*win.mp3` in their folders | Came with those fighters |
| Chun-Li's storyboard | `chars/Chun_Li/storyboard/bgm.mp3` | Came with her |
| Intros and endings of Bootleg and Estela | none | Silent now |

## Shared sounds that aren't a fighter's

| File | Sounds | What |
| --- | --- | --- |
| `data/fight.snd` | 22 | The announcer (rounds, fight, K.O., time over, winner, perfect) and the power bar filling |
| `data/system.snd` | 18 | Menus: move, choose, cancel, and the "continue" countdown |
| `data/common.snd` | 10 | IKEMEN's ordinary hits, blocks and falls: our fighters use only the falls |
