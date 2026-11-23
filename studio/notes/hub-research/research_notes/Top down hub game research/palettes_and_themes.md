# Visual themes and pixel-art palettes for a top-down hub game

Research date: 2026-11-23. Method: palette hex values were downloaded directly from Lospec's machine-readable endpoints (`lospec.com/palette-list/<slug>.json`; `.hex` spot-checked identical for Sweetie 16) and pasted programmatically, not retyped. Swatch preview PNGs at `lospec.com/palette-list/<slug>-32x.png` were confirmed to return HTTP 200 image/png for sweetie-16, endesga-32, resurrect-64 and apollo (others assumed to follow the same pattern; not individually checked). WCAG contrast ratios in Q3/Q4 were computed locally with the WCAG relative-luminance formula from the downloaded hex values.

## Q1. Common visual themes / aesthetics for top-down games

### Takeaway
Six recognisable "looks" cover most top-down pixel games: hardware-limited retro (Game Boy 4-shade, NES 8-bit, SNES 16-bit), fantasy-console (PICO-8/TIC-80), cosy 16x16 farming/town (Stardew lineage, the dominant free-asset ecosystem), and modern hi-bit/HD-2D. For a chat + music hub with anthro characters and portrait scene cards, the cosy 16x16 lineage (with 64x64-ish portraits) is the best fit; hardware-strict looks are strongest as a deliberate stylistic gimmick.

### Cited Findings
Hardware specs (anchors for "authentic" retro looks)
- Game Boy: screen "160 pixels wide by 144 pixels high in a 10:9 aspect ratio"; "four shades of grey/green"; original model "2-bit, four shades of green"; Pocket/Light "four shades of grey"; prototype STN display "had a green tint and slightly lower contrast" — [Wikipedia: Game Boy](https://en.wikipedia.org/wiki/Game_Boy)
- NES: "standard display resolution is 256 × 240 pixels"; "can display up to 25 colors simultaneously out of 54 usable colors"; each sprite tile "can display up to 3 palette colors"; up to 64 sprites in OAM — [Wikipedia: NES](https://en.wikipedia.org/wiki/Nintendo_Entertainment_System)
- SNES: resolutions 256×224, 512×224, 512×448; 15-bit RGB, palette of 32,768 colours; up to 256 colours on screen at once — [Wikipedia: SNES](https://en.wikipedia.org/wiki/Super_Nintendo_Entertainment_System)
- PICO-8 (Lexaloffle fantasy console): "Display: 128x128, fixed 16 colour palette"; "Single bank of 128 8x8 sprites (+128 shared)"; "128 x 32 Tilemap (+ 128 x 32 shared)" — [PICO-8 manual](https://www.lexaloffle.com/dl/docs/pico-8_manual.html)
- TIC-80 (another fantasy console) uses Sweetie 16 as its default palette per Lospec commenters, with one noting TIC-80's version "is not an exact clone" (user comments, not official) — [Lospec: Sweetie 16](https://lospec.com/palette-list/sweetie-16)

Cosy farming / town (Stardew lineage)
- Stardew Valley sprites are "(mostly) 16x16", NPC overworld sprites 16x32, portrait frames 64x64 (modder forum answer, not official docs) — [Stardew forums](https://forums.stardewvalley.net/threads/sprite-size-first-time-modding-sv.7128/latest)
- A secondary tutorial site says Stardew uses 16×16 base tiles upscaled 4× at runtime (unverified secondary source) — [freegamesprites.com](https://freegamesprites.com/news/tile-size-2d-game-pixel-art-guide)
- Free/cheap asset packs in this look: Kenney "Tiny Town" — 16×16 tiles, licence "Creative Commons CC0", tagged rpg/roguelike/town/overworld/map, v1.0 2023 — [Kenney Tiny Town](https://kenney.nl/assets/tiny-town)
- Pixel-Boy "Ninja Adventure" — top-down, CC0 ("attribution isn't required but is appreciated"), tagged 16x16; 50+ characters with animations and portrait facesets, tilesets with interior and exterior elements, UI elements, 37 music tracks, 2 fonts, Godot example project; devlog (Mar 2021) did a "palette redesign" and added a palette sprite for matching new assets (palette not named) — [itch.io page](https://pixel-boy.itch.io/ninja-adventure-asset-pack); [devlog](https://pixel-boy.itch.io/ninja-adventure-asset-pack/devlog/226853/new-contents-and-palette-redesign)
- Cup Nooble "Sprout Lands" (cosy pastel farming pack): free tier is non-commercial only with credit requested; commercial use requires the paid premium pack; no redistribution. Licence wording on the page is ambiguous — [itch.io Sprout Lands](https://cupnooble.itch.io/sprout-lands-asset-pack); UI pack similar — [Sprout Lands UI](https://cupnooble.itch.io/sprout-lands-ui-pack)

Modern hi-bit / HD-2D
- Sea of Stars is described as "a little more hi-def than an actual 8-bit or 16-bit game" with a bigger palette and better layering, plus dynamic lighting, water reflections and day-night cycles — [megavisions.net](https://megavisions.net/the-art-of-sea-of-stars-a-sea-of-pixels)
- Octopath Traveler's HD-2D pairs 2D sprite characters with 3D backgrounds; developers aimed for high-res art that "just barely looked like it could belong in a pixel-art game" — [Unreal Engine interview](https://www.unrealengine.com/developer-interviews/octopath-traveler-ii-builds-a-bigger-bolder-world-in-its-stunning-hd-2d-style)
- Eastward (Pixpil) is singled out for its pixel art direction — [Game Developer](https://www.gamedeveloper.com/art/eastward-s-creators-share-insights-on-making-pixel-art-adventures); [Nintendo Life](https://www.nintendolife.com/guides/best-pixel-art-nintendo-switch-games)

Theme catalogue (specs cited above; mood/pros/cons are inferences, see below)

| Theme | Typical res / tile | Palette size | Example games | Example free assets |
|---|---|---|---|---|
| Game Boy / GB-style | 160×144, 8×8 tiles (16×16 metatiles common) | 4 | Pokemon Red/Blue, Link's Awakening (GB) | itch "GAMEBOY TOP DOWN TILESET 16 x 16" by Adam Biggs (licence unchecked) — [itch](https://biggsgames.itch.io/gameboy-top-down-tileset-animations) |
| NES 8-bit | 256×240, 8×8 tiles, 3 colours+transparent per sprite | 54 usable, 25 on screen | Zelda (NES), Dragon Quest | — |
| SNES 16-bit JRPG | 256×224, 16×16 typical | 32,768 total, 256 on screen | Chrono Trigger, Secret of Mana, A Link to the Past | — |
| Fantasy console (PICO-8 / TIC-80) | 128×128 / 240×136, 8×8 | 16 fixed | Celeste Classic | — |
| Cosy 16x16 town/farm | 16×16 tiles, 16×32 NPCs, 64×64 portraits | free (often 32–64 curated) | Stardew Valley | Kenney Tiny Town (CC0), Ninja Adventure (CC0), Sprout Lands (non-commercial free) |
| Hi-bit / HD-2D | 32×32+ or high-res sprites, lighting | unrestricted | Sea of Stars, Eastward, Octopath Traveler | — |
| Soft pastel | any | small (5–8) pastel palettes e.g. Oil 6, Twilight 5, Ice Cream GB (hex below) | — | — |

Illustrative image URLs (for captions)
- Kenney Tiny Town preview: https://kenney.nl/media/pages/assets/tiny-town/fc6adf02eb-1674742335/preview.png and sample https://kenney.nl/media/pages/assets/tiny-town/e241a9f6c0-1674742338/sample.png — source https://kenney.nl/assets/tiny-town, CC0 (preview.png confirmed HTTP 200) — [Kenney](https://kenney.nl/assets/tiny-town)
- Ninja Adventure village tileset: https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM3Njg0LnBuZw==/original/%2B6s396.png ; faces (portrait facesets, relevant to VN scene cards): https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MTE3LnBuZw==/original/pIId3S.png ; characters: https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MDA4LnBuZw==/original/VLynPf.png — source https://pixel-boy.itch.io/ninja-adventure-asset-pack, CC0 — [itch.io](https://pixel-boy.itch.io/ninja-adventure-asset-pack)
- Palette swatch previews (any Lospec palette): `https://lospec.com/palette-list/<slug>-32x.png`, e.g. https://lospec.com/palette-list/sweetie-16-32x.png — Lospec states no licence for palettes (see Q2)

### Inferences
- Mood/pros/cons for a music + chat social hub:
  - Game Boy 4-colour: instantly nostalgic and cheap to produce (any art, including AI art, can be quantised to 4 shades); but a crimson mane cannot read as crimson unless the whole game is tinted (e.g. Ice Cream GB is a warm pink/peach 4-colour). Weak for UI richness and for distinguishing many avatars.
  - NES 8-bit: punchy, chiptune-adjacent (fits a music site), but 3-colour sprites make anthro faces and denim/fur detail hard; portraits would have to break the rule.
  - SNES 16-bit JRPG: the "town hub with houses you enter" idiom (towns in Chrono Trigger/Secret of Mana) maps directly to the design; generous colour; most labour.
  - PICO-8/TIC-80: strong identity, tiny 128×128 canvas is too small for a chat overlay plus map; good as a stylistic "mini-game" palette (PICO-8 and Sweetie 16 are both 16 colours).
  - Cosy 16x16 town: matches "neighbourhood map, houses, interiors, portraits" one-to-one and has the deepest CC0 asset ecosystem for prototyping; risk of looking generic ("another Stardew-like").
  - Hi-bit/HD-2D: most distinctive and modern, best fit for AI-assisted high-res portraits next to pixel maps, but hardest to keep consistent and heaviest for a browser.
  - Soft pastel: calm, chat-friendly, good for long sessions; low contrast makes UI text tricky (see Q3/Q4).
- The 16×32 overworld sprite + 64×64 portrait convention fits the "walk around, then VN scene card with host portrait" structure directly.

### Gaps
- No authoritative source defining "hi-bit" as a term was found; it appears to be informal usage.
- Specific tile sizes for TIC-80 (240×136 is from memory, not verified this session), Pokemon/Zelda GB tile conventions and example game lists are from general knowledge, not fetched sources.
- OpenGameArt pages returned HTTP 403 to the fetcher, so CC0 OGA town/GB tilesets (e.g. "RPG Town Pixel Art Assets", "gameboy tileset") could not be verified or linked to images. Search snippets said "RPG Town Pixel Art Assets" is CC0, 16×16, inspired by Final Fantasy 6 — [OpenGameArt](https://opengameart.org/content/rpg-town-pixel-art-assets) (unverified).
- No freely licensed screenshots of commercial games (Stardew, Sea of Stars, etc.) were located; use fair-use screenshots only with care or prefer the CC0 asset previews above.

## Q2. Established palettes with exact hex values

### Takeaway
38 palettes below were pulled verbatim from Lospec's JSON/hex endpoints (all verified, none guessed). The most downloaded among those checked: Resurrect 64 (372,074 downloads), Apollo (213,435), Endesga 32 (208,409), Lospec500 (106,666), AAP-64 (84,730), Sweetie 16 (69,542), PICO-8 (66,837), DawnBringer 32 (22,849). Lospec pages carry no palette licences; Kerrie Lake explicitly OK'd commercial use of Resurrect 64 in a comment.

### Cited Findings
Metadata / licence per palette page
- Sweetie 16: "Palette created by GrafxKid" (links grafxkid.tumblr.com/palettes); 69,542 downloads; no licence statement; commenters say it is TIC-80's default — [Lospec](https://lospec.com/palette-list/sweetie-16)
- DawnBringer 32: "Created by DawnBringer" (PixelJoint profile); 22,849 downloads, 474 likes; no licence; commenters say it ships in Aseprite presets as "DB32" — [Lospec](https://lospec.com/palette-list/dawnbringer-32)
- Resurrect 64: "Created by Kerrie Lake"; 372,074 downloads; asked "Can I use this beautiful color palette in my commercial game?" Kerrie Lake replied "Absolutely!" — [Lospec](https://lospec.com/palette-list/resurrect-64)
- Endesga 32: by ENDESGA, "Originally created for NYKRA", hashtag #edg32; 208,409 downloads; no licence; commenters say it is in Aseprite and Sprite Pencil presets — [Lospec](https://lospec.com/palette-list/endesga-32)
- AAP-64: "Created by Adigun A. Polack"; 84,730 downloads; no licence; commenters mention its use in Castle — [Lospec](https://lospec.com/palette-list/aap-64)
- Apollo: "Created by AdamCYounis"; 46 colours; tags 16bit, linear; 213,435 downloads; no author licence statement (a non-author commenter said "Of course" to game use) — [Lospec](https://lospec.com/palette-list/apollo)
- PICO-8: no palette author named; credits Lexaloffle Games' console; 66,837 downloads; no licence — [Lospec](https://lospec.com/palette-list/pico-8)
- Lospec500: collaboration from the Lospec Discord for the 500th palette, 15 named contributors (Foxbutt, Rhoq, Dimi, Skeddles, MiggityMoogity, PureAsbestos, Polyducks, SybilQ, Unsettled, DaaWeed, Moertel, KingW, Glacier, WildLeoKnight, GooGroker); 42 colours; 106,666 downloads; no licence — [Lospec](https://lospec.com/palette-list/lospec500)
- Lospec's "most popular" listing could not be read reliably: the fetched page did not appear sorted by downloads — [Lospec palette list](https://lospec.com/palette-list?sortingType=downloads&page=0)

Full palettes (exact hex, copied programmatically from Lospec)
- **PICO-8** (16 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/pico-8.json, same data as https://lospec.com/palette-list/pico-8.hex; swatch PNG: https://lospec.com/palette-list/pico-8-32x.png — [Lospec](https://lospec.com/palette-list/pico-8)
  `#000000 #1D2B53 #7E2553 #008751 #AB5236 #5F574F #C2C3C7 #FFF1E8 #FF004D #FFA300 #FFEC27 #00E436 #29ADFF #83769C #FF77A8 #FFCCAA`
- **Sweetie 16** (16 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/sweetie-16.json, same data as https://lospec.com/palette-list/sweetie-16.hex; swatch PNG: https://lospec.com/palette-list/sweetie-16-32x.png — [Lospec](https://lospec.com/palette-list/sweetie-16)
  `#1A1C2C #5D275D #B13E53 #EF7D57 #FFCD75 #A7F070 #38B764 #257179 #29366F #3B5DC9 #41A6F6 #73EFF7 #F4F4F4 #94B0C2 #566C86 #333C57`
- **DawnBringer 16** (16 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/dawnbringer-16.json, same data as https://lospec.com/palette-list/dawnbringer-16.hex; swatch PNG: https://lospec.com/palette-list/dawnbringer-16-32x.png — [Lospec](https://lospec.com/palette-list/dawnbringer-16)
  `#140C1C #442434 #30346D #4E4A4E #854C30 #346524 #D04648 #757161 #597DCE #D27D2C #8595A1 #6DAA2C #D2AA99 #6DC2CA #DAD45E #DEEED6`
- **DawnBringer 32** (32 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/dawnbringer-32.json, same data as https://lospec.com/palette-list/dawnbringer-32.hex; swatch PNG: https://lospec.com/palette-list/dawnbringer-32-32x.png — [Lospec](https://lospec.com/palette-list/dawnbringer-32)
  `#000000 #222034 #45283C #663931 #8F563B #DF7126 #D9A066 #EEC39A #FBF236 #99E550 #6ABE30 #37946E #4B692F #524B24 #323C39 #3F3F74 #306082 #5B6EE1 #639BFF #5FCDE4 #CBDBFC #FFFFFF #9BADB7 #847E87 #696A6A #595652 #76428A #AC3232 #D95763 #D77BBA #8F974A #8A6F30`
- **Endesga 16** (16 colours; author per Lospec: ENDESGA). Verified from https://lospec.com/palette-list/endesga-16.json, same data as https://lospec.com/palette-list/endesga-16.hex; swatch PNG: https://lospec.com/palette-list/endesga-16-32x.png — [Lospec](https://lospec.com/palette-list/endesga-16)
  `#E4A672 #B86F50 #743F39 #3F2832 #9E2835 #E53B44 #FB922B #FFE762 #63C64D #327345 #193D3F #4F6781 #AFBFD2 #FFFFFF #2CE8F4 #0484D1`
- **Endesga 32** (32 colours; author per Lospec: ENDESGA). Verified from https://lospec.com/palette-list/endesga-32.json, same data as https://lospec.com/palette-list/endesga-32.hex; swatch PNG: https://lospec.com/palette-list/endesga-32-32x.png — [Lospec](https://lospec.com/palette-list/endesga-32)
  `#BE4A2F #D77643 #EAD4AA #E4A672 #B86F50 #733E39 #3E2731 #A22633 #E43B44 #F77622 #FEAE34 #FEE761 #63C74D #3E8948 #265C42 #193C3E #124E89 #0099DB #2CE8F5 #FFFFFF #C0CBDC #8B9BB4 #5A6988 #3A4466 #262B44 #181425 #FF0044 #68386C #B55088 #F6757A #E8B796 #C28569`
- **Endesga 64** (64 colours; author per Lospec: ENDESGA). Verified from https://lospec.com/palette-list/endesga-64.json, same data as https://lospec.com/palette-list/endesga-64.hex; swatch PNG: https://lospec.com/palette-list/endesga-64-32x.png — [Lospec](https://lospec.com/palette-list/endesga-64)
  `#FF0040 #131313 #1B1B1B #272727 #3D3D3D #5D5D5D #858585 #B4B4B4 #FFFFFF #C7CFDD #92A1B9 #657392 #424C6E #2A2F4E #1A1932 #0E071B #1C121C #391F21 #5D2C28 #8A4836 #BF6F4A #E69C69 #F6CA9F #F9E6CF #EDAB50 #E07438 #C64524 #8E251D #FF5000 #ED7614 #FFA214 #FFC825 #FFEB57 #D3FC7E #99E65F #5AC54F #33984B #1E6F50 #134C4C #0C2E44 #00396D #0069AA #0098DC #00CDF9 #0CF1FF #94FDFF #FDD2ED #F389F5 #DB3FFD #7A09FA #3003D9 #0C0293 #03193F #3B1443 #622461 #93388F #CA52C9 #C85086 #F68187 #F5555D #EA323C #C42430 #891E2B #571C27`
- **hept32** (32 colours; author per Lospec: ENDESGA). Verified from https://lospec.com/palette-list/hept32.json, same data as https://lospec.com/palette-list/hept32.hex; swatch PNG: https://lospec.com/palette-list/hept32-32x.png — [Lospec](https://lospec.com/palette-list/hept32)
  `#000000 #180D2F #353658 #686B72 #8B97B6 #C5CDDB #FFFFFF #5EE9E9 #2890DC #1831A7 #053239 #005F41 #08B23B #47F641 #E8FF75 #FBBE82 #DE9751 #B66831 #8A4926 #461C14 #1E090D #720D0D #813704 #DA2424 #EF6E10 #ECAB11 #ECE910 #F78D8D #F94E6D #C12458 #841252 #3D083B`
- **AAP-64** (64 colours; author per Lospec: Adigun A. Polack). Verified from https://lospec.com/palette-list/aap-64.json, same data as https://lospec.com/palette-list/aap-64.hex; swatch PNG: https://lospec.com/palette-list/aap-64-32x.png — [Lospec](https://lospec.com/palette-list/aap-64)
  `#060608 #141013 #3B1725 #73172D #B4202A #DF3E23 #FA6A0A #F9A31B #FFD541 #FFFC40 #D6F264 #9CDB43 #59C135 #14A02E #1A7A3E #24523B #122020 #143464 #285CC4 #249FDE #20D6C7 #A6FCDB #FFFFFF #FEF3C0 #FAD6B8 #F5A097 #E86A73 #BC4A9B #793A80 #403353 #242234 #221C1A #322B28 #71413B #BB7547 #DBA463 #F4D29C #DAE0EA #B3B9D1 #8B93AF #6D758D #4A5462 #333941 #422433 #5B3138 #8E5252 #BA756A #E9B5A3 #E3E6FF #B9BFFB #849BE4 #588DBE #477D85 #23674E #328464 #5DAF8D #92DCBA #CDF7E2 #E4D2AA #C7B08B #A08662 #796755 #5A4E44 #423934`
- **Resurrect 32** (32 colours; author per Lospec: Kerrie Lake). Verified from https://lospec.com/palette-list/resurrect-32.json, same data as https://lospec.com/palette-list/resurrect-32.hex; swatch PNG: https://lospec.com/palette-list/resurrect-32-32x.png — [Lospec](https://lospec.com/palette-list/resurrect-32)
  `#FFFFFF #FB6B1D #E83B3B #831C5D #C32454 #F04F78 #F68181 #FCA790 #E3C896 #AB947A #966C6C #625565 #3E3546 #0B5E65 #0B8A8F #1EBC73 #91DB69 #FBFF86 #FBB954 #CD683D #9E4539 #7A3045 #6B3E75 #905EA9 #A884F3 #EAADED #8FD3FF #4D9BE6 #4D65B4 #484A77 #30E1B9 #8FF8E2`
- **Resurrect 64** (64 colours; author per Lospec: Kerrie Lake). Verified from https://lospec.com/palette-list/resurrect-64.json, same data as https://lospec.com/palette-list/resurrect-64.hex; swatch PNG: https://lospec.com/palette-list/resurrect-64-32x.png — [Lospec](https://lospec.com/palette-list/resurrect-64)
  `#2E222F #3E3546 #625565 #966C6C #AB947A #694F62 #7F708A #9BABB2 #C7DCD0 #FFFFFF #6E2727 #B33831 #EA4F36 #F57D4A #AE2334 #E83B3B #FB6B1D #F79617 #F9C22B #7A3045 #9E4539 #CD683D #E6904E #FBB954 #4C3E24 #676633 #A2A947 #D5E04B #FBFF86 #165A4C #239063 #1EBC73 #91DB69 #CDDF6C #313638 #374E4A #547E64 #92A984 #B2BA90 #0B5E65 #0B8A8F #0EAF9B #30E1B9 #8FF8E2 #323353 #484A77 #4D65B4 #4D9BE6 #8FD3FF #45293F #6B3E75 #905EA9 #A884F3 #EAADED #753C54 #A24B6F #CF657F #ED8099 #831C5D #C32454 #F04F78 #F68181 #FCA790 #FDCBB0`
- **Apollo** (46 colours; author per Lospec: AdamCYounis). Verified from https://lospec.com/palette-list/apollo.json, same data as https://lospec.com/palette-list/apollo.hex; swatch PNG: https://lospec.com/palette-list/apollo-32x.png — [Lospec](https://lospec.com/palette-list/apollo)
  `#172038 #253A5E #3C5E8B #4F8FBA #73BED3 #A4DDDB #19332D #25562E #468232 #75A743 #A8CA58 #D0DA91 #4D2B32 #7A4841 #AD7757 #C09473 #D7B594 #E7D5B3 #341C27 #602C2C #884B2B #BE772B #DE9E41 #E8C170 #241527 #411D31 #752438 #A53030 #CF573C #DA863E #1E1D39 #402751 #7A367B #A23E8C #C65197 #DF84A5 #090A14 #10141F #151D28 #202E37 #394A50 #577277 #819796 #A8B5B2 #C7CFCC #EBEDE9`
- **NA16** (16 colours; author per Lospec: Nauris). Verified from https://lospec.com/palette-list/na16.json, same data as https://lospec.com/palette-list/na16.hex; swatch PNG: https://lospec.com/palette-list/na16-32x.png — [Lospec](https://lospec.com/palette-list/na16)
  `#8C8FAE #584563 #3E2137 #9A6348 #D79B7D #F5EDBA #C0C741 #647D34 #E4943A #9D303B #D26471 #70377F #7EC4C1 #34859D #17434B #1F0E1C`
- **Pear36** (36 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Verified from https://lospec.com/palette-list/pear36.json, same data as https://lospec.com/palette-list/pear36.hex; swatch PNG: https://lospec.com/palette-list/pear36-32x.png — [Lospec](https://lospec.com/palette-list/pear36)
  `#5E315B #8C3F5D #BA6156 #F2A65E #FFE478 #CFFF70 #8FDE5D #3CA370 #3D6E70 #323E4F #322947 #473B78 #4B5BAB #4DA6FF #66FFE3 #FFFFEB #C2C2D1 #7E7E8F #606070 #43434F #272736 #3E2347 #57294B #964253 #E36956 #FFB570 #FF9166 #EB564B #B0305C #73275C #422445 #5A265E #80366B #BD4882 #FF6B97 #FFB5B5`
- **Lospec500** (42 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/lospec500.json, same data as https://lospec.com/palette-list/lospec500.hex; swatch PNG: https://lospec.com/palette-list/lospec500-32x.png — [Lospec](https://lospec.com/palette-list/lospec500)
  `#10121C #2C1E31 #6B2643 #AC2847 #EC273F #94493A #DE5D3A #E98537 #F3A833 #4D3533 #6E4C30 #A26D3F #CE9248 #DAB163 #E8D282 #F7F3B7 #1E4044 #006554 #26854C #5AB552 #9DE64E #008B8B #62A477 #A6CB96 #D3EED3 #3E3B65 #3859B3 #3388DE #36C5F4 #6DEAD6 #5E5B8C #8C78A5 #B0A7B8 #DECEED #9A4D76 #C878AF #CC99FF #FA6E79 #FFA2AC #FFD1D5 #F6E8E0 #FFFFFF`
- **Zughy 32** (32 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/zughy-32.json, same data as https://lospec.com/palette-list/zughy-32.hex; swatch PNG: https://lospec.com/palette-list/zughy-32-32x.png — [Lospec](https://lospec.com/palette-list/zughy-32)
  `#472D3C #5E3643 #7A444A #A05B53 #BF7958 #EEA160 #F4CCA1 #B6D53C #71AA34 #397B44 #3C5956 #302C2E #5A5353 #7D7071 #A0938E #CFC6B8 #DFF6F5 #8AEBF1 #28CCDF #3978A8 #394778 #39314B #564064 #8E478C #CD6093 #FFAEB6 #F4B41B #F47E1B #E6482E #A93B3B #827094 #4F546B`
- **mulfok32** (32 colours; author per Lospec: mulfok). Verified from https://lospec.com/palette-list/mulfok32.json, same data as https://lospec.com/palette-list/mulfok32.hex; swatch PNG: https://lospec.com/palette-list/mulfok32-32x.png — [Lospec](https://lospec.com/palette-list/mulfok32)
  `#5BA675 #6BC96C #ABDD64 #FCEF8D #FFB879 #EA6262 #CC425E #A32858 #751756 #390947 #611851 #873555 #A6555F #C97373 #F2AE99 #FFC3F2 #EE8FCB #D46EB3 #873E84 #1F102A #4A3052 #7B5480 #A6859F #D9BDC8 #FFFFFF #AEE2FF #8DB7FF #6D80FA #8465EC #834DC4 #7D2DA0 #4E187C`
- **Vinik24** (24 colours; author per Lospec: Vinik). Verified from https://lospec.com/palette-list/vinik24.json, same data as https://lospec.com/palette-list/vinik24.hex; swatch PNG: https://lospec.com/palette-list/vinik24-32x.png — [Lospec](https://lospec.com/palette-list/vinik24)
  `#000000 #6F6776 #9A9A97 #C5CCB8 #8B5580 #C38890 #A593A5 #666092 #9A4F50 #C28D75 #7CA1C0 #416AA3 #8D6268 #BE955C #68ACA9 #387080 #6E6962 #93A167 #6EAA78 #557064 #9D9F7F #7E9E99 #5D6872 #433455`
- **CC-29** (29 colours; author per Lospec: Alpha6). Verified from https://lospec.com/palette-list/cc-29.json, same data as https://lospec.com/palette-list/cc-29.hex; swatch PNG: https://lospec.com/palette-list/cc-29-32x.png — [Lospec](https://lospec.com/palette-list/cc-29)
  `#F2F0E5 #B8B5B9 #868188 #646365 #45444F #3A3858 #212123 #352B42 #43436A #4B80CA #68C2D3 #A2DCC7 #EDE19E #D3A068 #B45252 #6A536E #4B4158 #80493A #A77B5B #E5CEB4 #C2D368 #8AB060 #567B79 #4E584A #7B7243 #B2B47E #EDC8C4 #CF8ACB #5F556A`
- **Journey** (64 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Verified from https://lospec.com/palette-list/journey.json, same data as https://lospec.com/palette-list/journey.hex; swatch PNG: https://lospec.com/palette-list/journey-32x.png — [Lospec](https://lospec.com/palette-list/journey)
  `#050914 #110524 #3B063A #691749 #9C3247 #D46453 #F5A15D #FFCF8E #FF7A7D #FF417D #D61A88 #94007A #42004E #220029 #100726 #25082C #3D1132 #73263D #BD4035 #ED7B39 #FFB84A #FFF540 #C6D831 #77B02A #429058 #2C645E #153C4A #052137 #0E0421 #0C0B42 #032769 #144491 #488BD4 #78D7FF #B0FFF1 #FAFFFF #C7D4E1 #928FB8 #5B537D #392946 #24142C #0E0F2C #132243 #1A466B #10908E #28C074 #3DFF6E #F8FFB8 #F0C297 #CF968C #8F5765 #52294B #0F022E #35003B #64004C #9B0E3E #D41E3C #ED4C40 #FF9757 #D4662F #9C341A #691B22 #450C28 #2D002E`
- **Bubblegum 16** (16 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Verified from https://lospec.com/palette-list/bubblegum-16.json, same data as https://lospec.com/palette-list/bubblegum-16.hex; swatch PNG: https://lospec.com/palette-list/bubblegum-16-32x.png — [Lospec](https://lospec.com/palette-list/bubblegum-16)
  `#16171A #7F0622 #D62411 #FF8426 #FFD100 #FAFDFF #FF80A4 #FF2674 #94216A #430067 #234975 #68AED4 #BFFF3C #10D275 #007899 #002859`
- **Island Joy 16** (16 colours; author per Lospec: Kerrie Lake). Verified from https://lospec.com/palette-list/island-joy-16.json, same data as https://lospec.com/palette-list/island-joy-16.hex; swatch PNG: https://lospec.com/palette-list/island-joy-16-32x.png — [Lospec](https://lospec.com/palette-list/island-joy-16)
  `#FFFFFF #6DF7C1 #11ADC1 #606C81 #393457 #1E8875 #5BB361 #A1E55A #F7E476 #F99252 #CB4D68 #6A3771 #C92464 #F48CB6 #F7B69E #9B9C82`
- **Fantasy 24** (24 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/fantasy-24.json, same data as https://lospec.com/palette-list/fantasy-24.hex; swatch PNG: https://lospec.com/palette-list/fantasy-24-32x.png — [Lospec](https://lospec.com/palette-list/fantasy-24)
  `#1F240A #39571C #A58C27 #EFAC28 #EFD8A1 #AB5C1C #183F39 #EF692F #EFB775 #A56243 #773421 #724113 #2A1D0D #392A1C #684C3C #927E6A #276468 #EF3A0C #45230D #3C9F9C #9B1A0A #36170C #550F0A #300F0A`
- **Lost Century** (16 colours; author per Lospec: SurrealEmber). Verified from https://lospec.com/palette-list/lost-century.json, same data as https://lospec.com/palette-list/lost-century.hex; swatch PNG: https://lospec.com/palette-list/lost-century-32x.png — [Lospec](https://lospec.com/palette-list/lost-century)
  `#D1B187 #C77B58 #AE5D40 #79444A #4B3D44 #BA9158 #927441 #4D4539 #77743B #B3A555 #D2C9A5 #8CABA1 #4B726E #574852 #847875 #AB9B8E`
- **Steam Lords** (16 colours; author per Lospec: Slynyrd). Verified from https://lospec.com/palette-list/steam-lords.json, same data as https://lospec.com/palette-list/steam-lords.hex; swatch PNG: https://lospec.com/palette-list/steam-lords-32x.png — [Lospec](https://lospec.com/palette-list/steam-lords)
  `#213B25 #3A604A #4F7754 #A19F7C #77744F #775C4F #603B3A #3B2137 #170E19 #2F213B #433A60 #4F5277 #65738C #7C94A1 #A0B9BA #C0D1CC`
- **SLSO8** (8 colours; author per Lospec: Luis Miguel Maldonado). Verified from https://lospec.com/palette-list/slso8.json, same data as https://lospec.com/palette-list/slso8.hex; swatch PNG: https://lospec.com/palette-list/slso8-32x.png — [Lospec](https://lospec.com/palette-list/slso8)
  `#0D2B45 #203C56 #544E68 #8D697A #D08159 #FFAA5E #FFD4A3 #FFECD6`
- **Nyx8** (8 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/nyx8.json, same data as https://lospec.com/palette-list/nyx8.hex; swatch PNG: https://lospec.com/palette-list/nyx8-32x.png — [Lospec](https://lospec.com/palette-list/nyx8)
  `#08141E #0F2A3F #20394F #F6D6BD #C3A38A #997577 #816271 #4E495F`
- **Dreamscape8** (8 colours; author per Lospec: Kerrie Lake). Verified from https://lospec.com/palette-list/dreamscape8.json, same data as https://lospec.com/palette-list/dreamscape8.hex; swatch PNG: https://lospec.com/palette-list/dreamscape8-32x.png — [Lospec](https://lospec.com/palette-list/dreamscape8)
  `#C9CCA1 #CAA05A #AE6A47 #8B4049 #543344 #515262 #63787D #8EA091`
- **Rust Gold 8** (8 colours; author per Lospec: Trigo Mathmancer). Verified from https://lospec.com/palette-list/rust-gold-8.json, same data as https://lospec.com/palette-list/rust-gold-8.hex; swatch PNG: https://lospec.com/palette-list/rust-gold-8-32x.png — [Lospec](https://lospec.com/palette-list/rust-gold-8)
  `#F6CD26 #AC6B26 #563226 #331C17 #BB7F57 #725956 #393939 #202020`
- **Ammo-8** (8 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/ammo-8.json, same data as https://lospec.com/palette-list/ammo-8.hex; swatch PNG: https://lospec.com/palette-list/ammo-8-32x.png — [Lospec](https://lospec.com/palette-list/ammo-8)
  `#040C06 #112318 #1E3A29 #305D42 #4D8061 #89A257 #BEDC7F #EEFFCC`
- **Midnight ablaze** (7 colours; author per Lospec: Inkpendude). Verified from https://lospec.com/palette-list/midnight-ablaze.json, same data as https://lospec.com/palette-list/midnight-ablaze.hex; swatch PNG: https://lospec.com/palette-list/midnight-ablaze-32x.png — [Lospec](https://lospec.com/palette-list/midnight-ablaze)
  `#FF8274 #D53C6A #7C183C #460E2B #31051E #1F0510 #130208`
- **Oil 6** (6 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/oil-6.json, same data as https://lospec.com/palette-list/oil-6.hex; swatch PNG: https://lospec.com/palette-list/oil-6-32x.png — [Lospec](https://lospec.com/palette-list/oil-6)
  `#FBF5EF #F2D3AB #C69FA5 #8B6D9C #494D7E #272744`
- **Twilight 5** (5 colours; author per Lospec: Star). Verified from https://lospec.com/palette-list/twilight-5.json, same data as https://lospec.com/palette-list/twilight-5.hex; swatch PNG: https://lospec.com/palette-list/twilight-5-32x.png — [Lospec](https://lospec.com/palette-list/twilight-5)
  `#FBBBAD #EE8695 #4A7A96 #333F58 #292831`
- **Nintendo Gameboy (bgb)** (4 colours; author per Lospec: not stated in Lospec JSON). Verified from https://lospec.com/palette-list/nintendo-gameboy-bgb.json, same data as https://lospec.com/palette-list/nintendo-gameboy-bgb.hex; swatch PNG: https://lospec.com/palette-list/nintendo-gameboy-bgb-32x.png — [Lospec](https://lospec.com/palette-list/nintendo-gameboy-bgb)
  `#081820 #346856 #88C070 #E0F8D0`
- **Kirokaze Gameboy** (4 colours; author per Lospec: Kirokaze). Verified from https://lospec.com/palette-list/kirokaze-gameboy.json, same data as https://lospec.com/palette-list/kirokaze-gameboy.hex; swatch PNG: https://lospec.com/palette-list/kirokaze-gameboy-32x.png — [Lospec](https://lospec.com/palette-list/kirokaze-gameboy)
  `#332C50 #46878F #94E344 #E2F3E4`
- **Ice Cream GB** (4 colours; author per Lospec: Kerrie Lake). Verified from https://lospec.com/palette-list/ice-cream-gb.json, same data as https://lospec.com/palette-list/ice-cream-gb.hex; swatch PNG: https://lospec.com/palette-list/ice-cream-gb-32x.png — [Lospec](https://lospec.com/palette-list/ice-cream-gb)
  `#7C3F58 #EB6B6F #F9A875 #FFF6D3`
- **2bit demichrome** (4 colours; author per Lospec: Space Sandwich). Verified from https://lospec.com/palette-list/2bit-demichrome.json, same data as https://lospec.com/palette-list/2bit-demichrome.hex; swatch PNG: https://lospec.com/palette-list/2bit-demichrome-32x.png — [Lospec](https://lospec.com/palette-list/2bit-demichrome)
  `#211E20 #555568 #A0A08B #E9EFEC`
- **Hollow** (4 colours; author per Lospec: Poltergasm). Verified from https://lospec.com/palette-list/hollow.json, same data as https://lospec.com/palette-list/hollow.hex; swatch PNG: https://lospec.com/palette-list/hollow-32x.png — [Lospec](https://lospec.com/palette-list/hollow)
  `#0F0F1B #565A75 #C6B7BE #FAFBF6`

Notes on the list above
- Where the JSON author field was blank, the Lospec page credits: Sweetie 16 = GrafxKid; DawnBringer 16/32 = DawnBringer (DB32 page verified, DB16 assumed same author, not checked); Lospec500 = Lospec Discord collaboration; PICO-8 = Lexaloffle's console palette. Authors for Zughy 32, Fantasy 24, Nyx8, Oil 6, Ammo-8 and Nintendo Gameboy (bgb) were not checked on their pages.
- Game Boy 4-colour variants included: Nintendo Gameboy (bgb emulator greens), Kirokaze Gameboy, Ice Cream GB (warm pink/peach), 2bit demichrome, Hollow.
- "Lospec500" has 42 colours despite the name.
- Not found on Lospec under the slugs tried: `cozy-12`, `tropical-chilling` (returned "palette not found").

### Inferences
- In the absence of stated licences, the common working assumption among commenters is that palettes are free to use; for a public project, crediting the palette author in the site credits is low cost and courteous. Resurrect 64 is the one palette in this set with explicit author permission for commercial use.
- Popularity (download counts) suggests Resurrect 64, Apollo and Endesga 32 are the de-facto "modern standard" 32–64 colour palettes; DB16/DB32 and PICO-8/Sweetie 16 are the classic 16/32 references.

### Gaps
- Licence terms: none of the fetched Lospec pages state a palette licence; Lospec's general Terms and Conditions were not read.
- Which free asset packs use which palette: not verified for any pack. Ninja Adventure ships its own palette sprite but does not name a Lospec palette; Kenney packs do not name one.
- Download counts for Endesga 64, Pear36, NA16, DB16 and the smaller palettes were not fetched.
- The PICO-8 "secret"/extended 16-colour palette was not verified (manual excerpt did not mention it); not included.

## Q3. Palettes that suit warm characters (crimson/orange) + neighbourhood map + readable UI

### Takeaway
Best fits: Resurrect 64, Endesga 32, Apollo and AAP-64 (each has a full red→orange→peach ramp for mane/fur, several greens for lawns and trees, browns/reds for roofs, and a near-black/near-white pair at 15–20:1). Sweetie 16 is the best 16-colour option. Pear36 and NA16 are softer/cosier. SLSO8 and the GB-style palettes are too small for a full neighbourhood.

### Cited Findings
- Hue shifting and ramps: brightness should rise steadily along a ramp; "Many beginners overlook hue-shifting and end up with 'straight ramps'"; saturation should peak mid-ramp and drop as brightness rises; build big palettes from many ramps and pull smaller per-project subsets; include desaturated neutrals — [Slynyrd Pixelblog 1](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes)
- WCAG AA: normal text ≥ 4.5:1, large text (≥18 pt, or 14 pt bold) ≥ 3:1 — [W3C Understanding 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- Computed contrast (darkest vs lightest colour in palette, WCAG formula, hex from Lospec): AAP-64 #060608/#FFFFFF 20.2:1; Endesga 64 19.7:1; PICO-8 #000000/#FFF1E8 19.0:1; Lospec500 18.7:1; Endesga 32 #181425/#FFFFFF 18.0:1; mulfok32 18.0:1; Apollo #090A14/#EBEDE9 16.7:1; NA16 #1F0E1C/#F5EDBA 15.6:1; Sweetie 16 #1A1C2C/#F4F4F4 15.3:1; Resurrect 64 #2E222F/#FFFFFF 15.2:1; Pear36 #272736/#FFFFEB 14.5:1; SLSO8 #0D2B45/#FFECD6 12.6:1; Zughy 32 12.2:1; Resurrect 32 #3E3546/#FFFFFF 11.7:1; Lost Century #4B3D44/#D2C9A5 only 6.2:1 — computed from [Lospec](https://lospec.com/palette-list) data using the [W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) formula
- Warm accents against each palette's darkest colour (≥4.5:1 usable for text, ≥3:1 large text/icons):
  - Resurrect 64: #EA4F36 4.1, #F57D4A 5.7, #FB6B1D 5.2, #F79617 6.7, #E6904E 6.1, #FBB954 8.8, #FCA790 8.0; crimsons #B33831 2.5, #AE2334 2.2, #E83B3B 3.7 (decorative only)
  - Endesga 32: #E43B44 4.3, #F77622 6.5, #FEAE34 9.7, #D77643 5.6, #E4A672 8.6, #F6757A 6.6; crimson #A22633 2.5
  - Apollo: #CF573C 4.8, #DA863E 7.0, #DE9E41 8.5, #BE772B 5.5; crimson #A53030 2.9, #752438 1.9
  - AAP-64: #DF3E23 4.7, #FA6A0A 6.9, #F9A31B 9.9, #E86A73 6.5; crimson #B4202A 3.1
  - Sweetie 16: #EF7D57 6.2, #FFCD75 11.4; crimson #B13E53 3.0
  - Pear36: #E36956 4.5, #EB564B 4.2, #F2A65E 7.3, #FF9166 6.6, #FFB570 8.5
  - NA16: #E4943A 7.6, #D79B7D 7.8, #D26471 5.1; crimson #9D303B 2.6
  - DawnBringer 32: #DF7126 6.5, #D9A066 9.2, #EEC39A 12.9; crimson #AC3232 3.3, #D95763 5.5
  (all computed locally from Lospec hex; source data [Lospec](https://lospec.com/palette-list))

### Inferences
- Character fit for @jah (crimson mane, light orange fur, denim jacket):
  - Resurrect 64: mane #6E2727→#B33831→#E83B3B→#F68181 or the #AE2334 ramp; fur #CD683D/#E6904E/#FBB954/#FDCBB0; denim #323353→#484A77→#4D65B4→#4D9BE6; lawns #165A4C→#239063→#1EBC73→#91DB69; paths #966C6C/#AB947A. Widest coverage; explicit commercial OK.
  - Endesga 32: mane #3E2731/#A22633/#E43B44; fur #B86F50/#E4A672/#EAD4AA or #F77622/#FEAE34; denim #124E89/#0099DB with #262B44/#3A4466; greens #193C3E/#265C42/#3E8948/#63C74D; roof #BE4A2F/#733E39. Saturated, punchy, very common in indie games.
  - Apollo: organised in clean 6-colour hue ramps (blue, green, brown, orange, red, purple, grey); muted-natural feel, very good for a calm neighbourhood; reds #752438/#A53030/#CF573C, oranges #BE772B/#DE9E41/#E8C170, denim from the blue ramp.
  - AAP-64: richest skin/fur ramp (#71413B #BB7547 #DBA463 #F4D29C, #8E5252 #BA756A #E9B5A3) plus pure red #B4202A; good if portraits need nuance.
  - Sweetie 16: minimum viable set — #B13E53 mane, #EF7D57/#FFCD75 fur, #29366F/#3B5DC9 denim, #38B764/#A7F070/#257179 greens; very clean UI pair #1A1C2C/#F4F4F4.
  - Pear36 / NA16: softer, cosier, pastel-leaning; good "soft pastel" theme candidates with acceptable text contrast.
- True crimson tones in every palette fail 4.5:1 against the dark background; use crimson for fills, borders, big headings or on light backgrounds, and use the palette's orange (≈5–7:1) for small accent text on dark.

### Gaps
- No visual tests were made of @jah sprites quantised to each palette; the mapping above is by hex reasoning only.
- Colour-blindness behaviour of these red/green-heavy palettes was not checked (Coblis is a suggested tool — [itch.io blog](https://itch.io/blog/1039646/picking-the-perfect-color-palette-for-your-game)).

## Q4. Deriving a web/UI colour scheme from a game palette

### Takeaway
No authoritative step-by-step source was found; practice is to pick a dark and light base from the palette, verify text pairs against WCAG AA, reserve saturated colours for accents/buttons, and adjust lightness (keeping hue) where a pair fails. Retro palettes often fail contrast when used naively.

### Cited Findings
- Retro "8-bit game UI" palettes frequently fail contrast: one community palette had seven low-contrast text/background pairs down to about 1.1:1, another ten — [colorswall 569093](https://colorswall.com/palette/569093); [colorswall 560620](https://colorswall.com/palette/560620)
- Lospec has palettes tagged for UI/interface (e.g. a triadic set of sub-palettes) — [Lospec tag: interface](https://lospec.com/palette-list/tag/interface); [tag: ui](https://lospec.com/palette-list/tag/ui)
- Tip: use the darkest tone sparingly for text so the interface doesn't feel heavy (styling tip, not a standard) — [media.io](https://www.media.io/color-palette/8-bit-color-palette.html)
- Tools: Pixel Chroma advertises a WCAG 2.1 contrast matrix and palette extraction from sprite sheets — [itch.io](https://pixel-sprite-editor.itch.io/pixel-chroma); Coblis colour-blindness checker — [itch.io blog](https://itch.io/blog/1039646/picking-the-perfect-color-palette-for-your-game)
- daisyUI tracks "pixel art" as a web design trend — [daisyUI trends](https://trends.daisyui.com/trend/pixel-art/)
- Large palettes are made of ramps from which smaller subsets are pulled per project (applies equally to deriving a UI subset) — [Slynyrd](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes)
- AA thresholds 4.5:1 body, 3:1 large — [W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

### Inferences
- Suggested derivation recipe (role tokens), illustrated with Endesga 32 (all pairs computed above):
  - bg `#181425`, surface `#262B44`, surface-2 `#3A4466`, border/muted `#5A6988`, text `#FFFFFF` (18.0:1) or softer `#C0CBDC`, text-muted `#8B9BB4`, accent `#F77622` (6.5:1 on bg), accent-2 `#FEAE34`, brand/crimson `#A22633` (fills only), success `#63C74D`, link `#2CE8F5`.
  - Light theme variant: bg `#EAD4AA` or `#FFFFFF`, text `#181425`/`#3E2731`, crimson `#A22633` becomes legal as text on light backgrounds (check ratio).
- Same recipe with Resurrect 64: bg `#2E222F`, surface `#3E3546`/`#625565`, text `#FFFFFF` 15.2:1 or `#C7DCD0`, accent `#F79617` 6.7:1, crimson `#AE2334` for fills.
- With Sweetie 16: bg `#1A1C2C`, surface `#333C57`, muted `#566C86`/`#94B0C2`, text `#F4F4F4` 15.3:1, accent `#EF7D57` 6.2:1, highlight `#FFCD75`, crimson `#B13E53` fills, link `#41A6F6`.
- Keep game canvas strictly on-palette, but allow the HTML chat/UI layer to use on-palette tokens plus alpha overlays; pixel fonts at small sizes need the higher-contrast pair.

### Gaps
- No primary source (design-system article or game studio post) describing a formal palette-to-web-token workflow was found; the recipe above is inference.
- Light-theme contrast pairs were not computed.
