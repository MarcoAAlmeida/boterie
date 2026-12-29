# Songs and stage themes in Pulp Fight

Checked on 2026-12-29 in `pub/pulp-fight`.

**There is one song.** "The cheeky shuffle" (ours, made with ACE-Step, 1:35) plays on all 20 stages, in the menus, on the versus and victory screens and at "continue".
A stage gets its own with `music = "<file>"` in its `roster.toml` entry, after the file is in `game/sound/` and has a `[[song]]` entry with its author.

## Stages

"Before" is the song in the older copy in `C:/Games/Pulp-Fight`, for the mood only: the repo's rule is no recordings from other games.

| Stage | File | Whose fight | Now | Before |
| --- | --- | --- | --- | --- |
| Warehouse at dawn (ours) | pulp-dawn | Dalva (web), Ryo Nakamura, Ryu | cheeky-shuffle | Street Fighter 5 - Ryus Theme (SFV OST).mp3 |
| Newspaper roof (ours) | pulp-roof | Sakura, Ken | cheeky-shuffle | SFEX Blair Theme.mp3 |
| The newspaper roof (ours) | estela-roof | Estela Vidal, Mature | cheeky-shuffle | SFEX Blair Theme.mp3 |
| Behind the club (ours) | bootleg-alley | Bootleg Dalva, Yuri | cheeky-shuffle | none |
| Mountainside Temple | kfm | Dalva | cheeky-shuffle | kfm.mid |
| South Beach | KOFXI_South_Beach_Stage | King | cheeky-shuffle | KOF XI OST - King.mp3 |
| Chun-Li's Stage (Chinese Rumble) | chunlistage | Chun-Li | cheeky-shuffle | chunli.mp3 |
| Mikonos Island | MikonosIsland_Zoom | Cammy | cheeky-shuffle | STREET FIGHTER V - Cammy Theme.mp3 |
| Street Brawl | STREET_BRAWL | Poison | cheeky-shuffle | STREET_BRAWL.mp3 |
| Mai's Stage | FFSP_Mai_Stage_Wide | Mai | cheeky-shuffle | FFSP_Mai_Theme.mp3 |
| Happy Birthday Eliza! | birthday-wide-cps | Eliza | cheeky-shuffle | The Theme Of Eliza Masters.mp3 |
| Garnet Sky | sfex-sky | Blair | cheeky-shuffle | SFEX Blair Theme.mp3 |
| Worth of my Fists | YDA_CVS_Gouki | Akuma | cheeky-shuffle | Street Fighter Alpha 2 - Akuma Theme.mp3 |
| Training Room 720 | stage0-720 |  | cheeky-shuffle | none |
| Training Room | stage0 |  | cheeky-shuffle | none |
| Training Stage | stage1 |  | cheeky-shuffle | none |
| Training Stage Z | stageZ |  | cheeky-shuffle | none |
| Interactive Training Stage | interactivestage |  | cheeky-shuffle | none |
| Third Heights | stage3d |  | cheeky-shuffle | none |
| Third Heights (outline) | stage3d_outline |  | cheeky-shuffle | none |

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
