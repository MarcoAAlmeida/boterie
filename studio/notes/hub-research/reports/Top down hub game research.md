# Build the hub on a cosy, warm pixel identity

The strongest path for turning jaime.stream into a walkable hub is a **cosy 16x16 town look on a 32 to 64 colour palette (Resurrect 64 first, Endesga 32 as the punchier alternative), with pixel display type for titles, a CC0 "reading" pixel font for dialogue, and a single 9-slice panel style shared by the Nuxt pages and the PixiJS canvas**. That look matches the vision one-to-one (neighbourhood map, houses, interiors, host portraits) and sits on the deepest pool of free, commercial-safe art: Pixel-boy's Ninja Adventure and Kenney's packs are both CC0, so they can be used, committed and even fed to img2img without conditions. The visual risks are specific and solvable: jah's crimson mane fails text contrast on every candidate palette (use it for fills, use orange for small text), free anthro portraits essentially do not exist (hosts must come from the in-house SDXL pipeline), and several popular itch.io packs either ban AI outright (Mana Seed, Noraneko) or forbid AI training (CraftPix). On the technical side the notes favour staying on **PixiJS v8 with Tiled maps loaded by pixi-tiledmap, pixi-viewport for the camera, a small A* for tap-to-move, a typed JSON dialogue behind a swappable runner (Ink later), the scene card as a Vue overlay, and multiplayer deferred to a single Durable Object** that would fit inside the USD 5 Workers Paid minimum. Nothing here was tested visually; every style claim below is a reading of hex values, licence text and previews, and the first prototype should confirm it.

## Six looks cover top-down games, and the cosy town lineage fits the hub best

Top-down pixel games cluster into six recognisable looks, and each one is anchored either in real hardware limits or in a modern asset ecosystem. The hardware-strict looks are the Game Boy (**160x144 pixels, four shades**), the NES (**256x240, 25 colours on screen out of 54 usable, 3 colours per sprite tile**) and the SNES (**256x224, up to 256 colours on screen from 32,768**) ([Wikipedia: Game Boy](https://en.wikipedia.org/wiki/Game_Boy); [Wikipedia: NES](https://en.wikipedia.org/wiki/Nintendo_Entertainment_System); [Wikipedia: SNES](https://en.wikipedia.org/wiki/Super_Nintendo_Entertainment_System)). Fantasy consoles add a fourth: PICO-8 fixes a **128x128 display with a 16-colour palette** ([PICO-8 manual](https://www.lexaloffle.com/dl/docs/pico-8_manual.html)), and TIC-80 is said by Lospec commenters to default to Sweetie 16 ([Lospec](https://lospec.com/palette-list/sweetie-16)). The fifth is the cosy farming-and-town lineage descended from Stardew Valley, whose sprites are mostly **16x16 tiles, 16x32 overworld NPCs and 64x64 portraits** according to a modder forum answer rather than official docs ([Stardew forums](https://forums.stardewvalley.net/threads/sprite-size-first-time-modding-sv.7128/latest)). The sixth is modern hi-bit or HD-2D: Sea of Stars is described as "a little more hi-def than an actual 8-bit or 16-bit game" with lighting and reflections ([megavisions.net](https://megavisions.net/the-art-of-sea-of-stars-a-sea-of-pixels)), and Octopath Traveler's team aimed for art that "just barely looked like it could belong in a pixel-art game" ([Unreal Engine interview](https://www.unrealengine.com/developer-interviews/octopath-traveler-ii-builds-a-bigger-bolder-world-in-its-stunning-hd-2d-style)). Soft pastel micro-palettes (5 to 8 colours) are a seventh, palette-driven variant rather than a hardware one.

| Theme | Typical resolution and tile | Palette size | Example games | Example free assets | Fit for jaime's hub |
|---|---|---|---|---|---|
| Game Boy | 160x144, 8x8 tiles (16x16 metatiles common) | 4 | Pokemon Red/Blue, Link's Awakening | Adam Biggs GB tileset (licence unchecked) | Nostalgic and cheap, but crimson cannot read as crimson unless the whole game is tinted |
| NES 8-bit | 256x240, 8x8 | 54 usable, 25 on screen | Zelda, Dragon Quest | none verified | Chiptune-adjacent, but 3-colour sprites cannot carry anthro faces |
| SNES 16-bit JRPG | 256x224, 16x16 | 256 on screen | Chrono Trigger, Secret of Mana | none verified | The "town with houses you enter" idiom exactly, at the highest art cost |
| Fantasy console | 128x128, 8x8 | 16 fixed | Celeste Classic | none verified | Strong identity, canvas too small for a hub plus chat; good for a minigame |
| Cosy 16x16 town | 16x16 tiles, 16x32 NPCs, 64x64 portraits | usually 32 to 64 | Stardew Valley | Kenney Tiny Town (CC0), Ninja Adventure (CC0), Sprout Lands (free tier non-commercial) | One-to-one match with map, houses, interiors and portraits; deepest CC0 pool; risk of looking generic |
| Hi-bit / HD-2D | 32x32 and up, lighting | unrestricted | Sea of Stars, Eastward, Octopath Traveler | none | Most distinctive, best match for high-res AI portraits, hardest to keep consistent and heaviest in a browser |
| Soft pastel | any | 5 to 8 | none listed | none | Calm and chat-friendly; low contrast makes UI text hard |

The table's mood and fit columns are the researcher's inferences, not sourced judgements, but the structural argument is strong: the vision is literally "walk a neighbourhood, enter a house, meet a host in a portrait card", and the **16x32 sprite plus 64x64 portrait convention** of the cosy lineage is that structure. The cosy lineage also has the only complete free asset families: Kenney Tiny Town is **16x16, CC0, 130 files** ([Kenney](https://kenney.nl/assets/tiny-town)) and Ninja Adventure is a CC0 16x16 pack with **50+ animated characters with portrait facesets, interior and exterior tiles, UI, 37 music tracks and 2 fonts** ([itch.io](https://pixel-boy.itch.io/ninja-adventure-asset-pack)). The honest counter-argument is genericness: a Kenney or Ninja Adventure map reads as "another Stardew-like". The hub can escape that through palette, typography and the hosts themselves, which is why those three get the most depth below. A hybrid also deserves a slot in the presentation: cosy 16x16 map plus hi-bit, AI-generated host portraits on the scene cards. It costs nothing extra in the map and lets jah's anthro sheet carry the identity, which is exactly where HD-2D-style contrast between sprite and illustration works.

## Resurrect 64 and Endesga 32 carry a crimson lion and a green neighbourhood

Lospec is the reference library for pixel palettes, and the research pulled **38 palettes verbatim from Lospec's JSON endpoints**, so every hex below is copied data, not retyped ([Lospec](https://lospec.com/palette-list)). Popularity among those checked is concentrated: **Resurrect 64 (372,074 downloads), Apollo (213,435), Endesga 32 (208,409), Lospec500 (106,666), AAP-64 (84,730), Sweetie 16 (69,542), PICO-8 (66,837) and DawnBringer 32 (22,849)**. None of the Lospec pages states a licence; the community assumption is that palettes are free to use, and **Resurrect 64 is the only one with explicit author permission**: asked about commercial use, Kerrie Lake replied "Absolutely!" ([Lospec: Resurrect 64](https://lospec.com/palette-list/resurrect-64)). Crediting the palette author on a credits page is cheap and courteous either way.

The design problem is concrete. jah has a crimson mane, light orange fur and a denim jacket; the map needs lawns, trees, paths and roofs; and the site needs readable text. Good pixel palettes are built from hue-shifted ramps in which brightness rises steadily and saturation peaks mid-ramp, and "many beginners overlook hue-shifting and end up with straight ramps" ([Slynyrd Pixelblog 1](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes)). The palettes that carry a full red-to-orange-to-peach ramp, several greens, browns for roofs and a near-black/near-white text pair are Resurrect 64, Endesga 32, Apollo and AAP-64. Sweetie 16 is the best 16-colour option, Pear36 and NA16 are softer and cosier, and SLSO8 and the Game Boy palettes are too small for a full neighbourhood.

### The shortlist with exact hex and character mappings

**Resurrect 64** (Kerrie Lake, 64 colours, swatch https://lospec.com/palette-list/resurrect-64-32x.png) has the widest coverage and the explicit commercial OK. Mapped to jah, the mane runs #6E2727, #B33831, #E83B3B, #F68181 (or the #AE2334 ramp), fur #CD683D, #E6904E, #FBB954, #FDCBB0, denim #323353, #484A77, #4D65B4, #4D9BE6, lawns #165A4C, #239063, #1EBC73, #91DB69, and paths #966C6C and #AB947A. These mappings are hex reasoning by the researcher; no jah sprite was quantised to any palette.

`#2E222F #3E3546 #625565 #966C6C #AB947A #694F62 #7F708A #9BABB2 #C7DCD0 #FFFFFF #6E2727 #B33831 #EA4F36 #F57D4A #AE2334 #E83B3B #FB6B1D #F79617 #F9C22B #7A3045 #9E4539 #CD683D #E6904E #FBB954 #4C3E24 #676633 #A2A947 #D5E04B #FBFF86 #165A4C #239063 #1EBC73 #91DB69 #CDDF6C #313638 #374E4A #547E64 #92A984 #B2BA90 #0B5E65 #0B8A8F #0EAF9B #30E1B9 #8FF8E2 #323353 #484A77 #4D65B4 #4D9BE6 #8FD3FF #45293F #6B3E75 #905EA9 #A884F3 #EAADED #753C54 #A24B6F #CF657F #ED8099 #831C5D #C32454 #F04F78 #F68181 #FCA790 #FDCBB0`

**Endesga 32** (ENDESGA, 32 colours, swatch https://lospec.com/palette-list/endesga-32-32x.png) is more saturated and punchy and very common in indie games, and commenters say it ships as an Aseprite preset ([Lospec](https://lospec.com/palette-list/endesga-32)). Mane #3E2731, #A22633, #E43B44; fur #B86F50, #E4A672, #EAD4AA or #F77622, #FEAE34; denim #124E89, #0099DB with #262B44, #3A4466; greens #193C3E, #265C42, #3E8948, #63C74D; roofs #BE4A2F, #733E39.

`#BE4A2F #D77643 #EAD4AA #E4A672 #B86F50 #733E39 #3E2731 #A22633 #E43B44 #F77622 #FEAE34 #FEE761 #63C74D #3E8948 #265C42 #193C3E #124E89 #0099DB #2CE8F5 #FFFFFF #C0CBDC #8B9BB4 #5A6988 #3A4466 #262B44 #181425 #FF0044 #68386C #B55088 #F6757A #E8B796 #C28569`

**Apollo** (AdamCYounis, 46 colours, swatch https://lospec.com/palette-list/apollo-32x.png) is organised into clean six-colour ramps (blue, green, brown, orange, red, purple, grey) with a muted, natural feel suited to a calm neighbourhood: reds #752438, #A53030, #CF573C, oranges #BE772B, #DE9E41, #E8C170, denim from the blue ramp ([Lospec](https://lospec.com/palette-list/apollo)).

`#172038 #253A5E #3C5E8B #4F8FBA #73BED3 #A4DDDB #19332D #25562E #468232 #75A743 #A8CA58 #D0DA91 #4D2B32 #7A4841 #AD7757 #C09473 #D7B594 #E7D5B3 #341C27 #602C2C #884B2B #BE772B #DE9E41 #E8C170 #241527 #411D31 #752438 #A53030 #CF573C #DA863E #1E1D39 #402751 #7A367B #A23E8C #C65197 #DF84A5 #090A14 #10141F #151D28 #202E37 #394A50 #577277 #819796 #A8B5B2 #C7CFCC #EBEDE9`

**AAP-64** (Adigun A. Polack, 64 colours, swatch https://lospec.com/palette-list/aap-64-32x.png) has the richest skin and fur ramps (#71413B, #BB7547, #DBA463, #F4D29C and #8E5252, #BA756A, #E9B5A3) plus a pure red #B4202A, which matters if portraits need nuance ([Lospec](https://lospec.com/palette-list/aap-64)).

`#060608 #141013 #3B1725 #73172D #B4202A #DF3E23 #FA6A0A #F9A31B #FFD541 #FFFC40 #D6F264 #9CDB43 #59C135 #14A02E #1A7A3E #24523B #122020 #143464 #285CC4 #249FDE #20D6C7 #A6FCDB #FFFFFF #FEF3C0 #FAD6B8 #F5A097 #E86A73 #BC4A9B #793A80 #403353 #242234 #221C1A #322B28 #71413B #BB7547 #DBA463 #F4D29C #DAE0EA #B3B9D1 #8B93AF #6D758D #4A5462 #333941 #422433 #5B3138 #8E5252 #BA756A #E9B5A3 #E3E6FF #B9BFFB #849BE4 #588DBE #477D85 #23674E #328464 #5DAF8D #92DCBA #CDF7E2 #E4D2AA #C7B08B #A08662 #796755 #5A4E44 #423934`

**Sweetie 16** (GrafxKid, 16 colours, swatch https://lospec.com/palette-list/sweetie-16-32x.png) is the minimum viable set: mane #B13E53, fur #EF7D57 and #FFCD75, denim #29366F and #3B5DC9, greens #38B764, #A7F070, #257179, and a very clean UI pair #1A1C2C on #F4F4F4 ([Lospec](https://lospec.com/palette-list/sweetie-16)).

`#1A1C2C #5D275D #B13E53 #EF7D57 #FFCD75 #A7F070 #38B764 #257179 #29366F #3B5DC9 #41A6F6 #73EFF7 #F4F4F4 #94B0C2 #566C86 #333C57`

**Pear36** and **NA16** are the softer, pastel-leaning candidates that still keep acceptable text contrast; they suit a "soft pastel" variant of the cosy town.

`#5E315B #8C3F5D #BA6156 #F2A65E #FFE478 #CFFF70 #8FDE5D #3CA370 #3D6E70 #323E4F #322947 #473B78 #4B5BAB #4DA6FF #66FFE3 #FFFFEB #C2C2D1 #7E7E8F #606070 #43434F #272736 #3E2347 #57294B #964253 #E36956 #FFB570 #FF9166 #EB564B #B0305C #73275C #422445 #5A265E #80366B #BD4882 #FF6B97 #FFB5B5`

`#8C8FAE #584563 #3E2137 #9A6348 #D79B7D #F5EDBA #C0C741 #647D34 #E4943A #9D303B #D26471 #70377F #7EC4C1 #34859D #17434B #1F0E1C`

The remaining 30 palettes (PICO-8, DawnBringer 16 and 32, Endesga 16 and 64, hept32, Resurrect 32, Lospec500, Zughy 32, mulfok32, Vinik24, CC-29, Journey, Bubblegum 16, Island Joy 16, Fantasy 24, Lost Century, Steam Lords, the 8-colour sets, Oil 6, Twilight 5 and five Game Boy four-colour variants including the warm pink Ice Cream GB) are listed with exact hex in Appendix A, so the deck can show any of them as an alternative.

### Crimson fails text contrast everywhere, so it becomes a fill colour

The research computed WCAG contrast from the downloaded hex, against the AA thresholds of **4.5:1 for normal text and 3:1 for large text** ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)). Every shortlisted palette has a strong text pair: **AAP-64 20.2:1, Endesga 32 18.0:1 (#181425 on #FFFFFF), Apollo 16.7:1, NA16 15.6:1, Sweetie 16 15.3:1, Resurrect 64 15.2:1 (#2E222F on #FFFFFF), Pear36 14.5:1**, while Lost Century manages only 6.2:1. The decisive finding is that **true crimson fails 4.5:1 on the dark background in every palette**: Resurrect 64 #B33831 scores 2.5 and #AE2334 2.2, Endesga 32 #A22633 2.5, Apollo #A53030 2.9, AAP-64 #B4202A 3.1, Sweetie 16 #B13E53 3.0. The oranges pass comfortably: Resurrect 64 #F79617 at 6.7 and #FBB954 at 8.8, Endesga 32 #F77622 at 6.5 and #FEAE34 at 9.7, Sweetie 16 #EF7D57 at 6.2 ([Lospec](https://lospec.com/palette-list) data with the [W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) formula). So jah's crimson becomes the brand colour for fills, borders, big headings and light backgrounds, and orange carries small accent text on dark. Colour-blindness behaviour of these red-and-green-heavy palettes was not checked; Coblis is the suggested tool ([itch.io blog](https://itch.io/blog/1039646/picking-the-perfect-color-palette-for-your-game)).

### Deriving web tokens from the game palette is a craft step, not a standard

No authoritative palette-to-design-token workflow was found, and retro palettes used naively fail badly: one community "8-bit UI" palette had seven text/background pairs down to about **1.1:1** ([colorswall](https://colorswall.com/palette/569093)). The practice the researcher proposes is to pick dark and light bases from the palette, verify every text pair, reserve saturated colours for accents and buttons, and keep the game canvas strictly on-palette while the HTML layer may add alpha overlays. Applied to the three leading palettes, that yields these role tokens (an inference; light-theme pairs were not computed):

| Role | Endesga 32 | Resurrect 64 | Sweetie 16 |
|---|---|---|---|
| Background | #181425 | #2E222F | #1A1C2C |
| Surface | #262B44 | #3E3546 | #333C57 |
| Surface 2 / border | #3A4466, #5A6988 | #625565 | #566C86 |
| Text | #FFFFFF (18.0:1) or #C0CBDC | #FFFFFF (15.2:1) or #C7DCD0 | #F4F4F4 (15.3:1) |
| Muted text | #8B9BB4 | not specified | #94B0C2 |
| Accent | #F77622 (6.5:1), #FEAE34 | #F79617 (6.7:1) | #EF7D57 (6.2:1), #FFCD75 |
| Brand crimson (fills only) | #A22633 | #AE2334 | #B13E53 |
| Success | #63C74D | not specified | not specified |
| Link | #2CE8F5 | not specified | #41A6F6 |

A light Endesga 32 variant would use #EAD4AA or #FFFFFF as background with #181425 or #3E2731 text, where crimson #A22633 becomes usable as text (ratio still to check). Lospec also tags UI-oriented palettes ([tag: ui](https://lospec.com/palette-list/tag/ui)), Pixel Chroma advertises a WCAG contrast matrix for sprite palettes ([itch.io](https://pixel-sprite-editor.itch.io/pixel-chroma)), and daisyUI tracks pixel art as a web design trend ([daisyUI trends](https://trends.daisyui.com/trend/pixel-art/)).

## Pixel type works for titles and short strings; long reading needs a reading face

Every Google Fonts pixel family checked is **OFL and contains all the Portuguese accents** (ã ç é ê á à õ ó ô ú í Ã Ç É), measured by downloading each TTF from the google/fonts repo and reading its cmap ([google/fonts](https://github.com/google/fonts)). That clears an old warning: NES.css says Press Start 2P "supports only English" ([NES.css README](https://github.com/nostalgic-css/NES.css)), but the current Google build has the Latin accents. The candidates split into display faces and reading faces, and crispness depends on using font sizes that are multiples of each face's native pixel grid.

| Font | Licence | Role | Native grid / crisp sizes | Notes |
|---|---|---|---|---|
| Press Start 2P | OFL (Google) | titles | 8 px em: 8, 16, 24, 32 px | very recognisable, wide; NES.css default ([specimen](https://fonts.google.com/specimen/Press+Start+2P)) |
| Jersey 10 / 15 / 20 / 25 | OFL (Google, 2024) | titles | about 18.67 px em; integer crispness near 56 px | sporty, condensed ([specimen](https://fonts.google.com/specimen/Jersey+10)) |
| Silkscreen | OFL (Google) | small-caps labels | test visually | 226 glyphs ([specimen](https://fonts.google.com/specimen/Silkscreen)) |
| Pixelify Sans | OFL (Google, 2023) | friendly titles or dialogue | variable; test visually | ([specimen](https://fonts.google.com/specimen/Pixelify+Sans)) |
| Jacquard 12 | OFL (Google) | blackletter flavour | 21 px em | ([METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/jacquard12/METADATA.pb)) |
| Micro 5, Tiny5 | OFL (Google) | HUD labels | Micro 5: 11 px em (11, 22, 33) | Tiny5 has 1,940 glyphs and italic ([Tiny5](https://fonts.google.com/specimen/Tiny5)) |
| VT323 | OFL (Google) | terminal reading, chat | test visually | monospace ([specimen](https://fonts.google.com/specimen/VT323)) |
| Sixtyfour, Workbench | OFL (Google) | stylised code | variable (scanline axes) | ([Sixtyfour](https://fonts.google.com/specimen/Sixtyfour)) |
| m5x7 | CC0 | dialogue, chat | multiples of 16 px | Portuguese accents unverified ([itch.io](https://managore.itch.io/m5x7)) |
| monogram | CC0 | dialogue, chat, code | 5-pixel fixed width | page lists português; ships a bitmap atlas PNG + JSON ([itch.io](https://datagoblin.itch.io/monogram)) |
| Departure Mono | OFL (site MIT) | code, Strudel editor | increments of 11 px | about 3.7k stars, pushed 2026-09-13 ([GitHub](https://github.com/rektdeckard/departure-mono)) |
| Fusion Pixel | OFL-1.1 | full-Unicode chat fallback | 8, 10, 12 px | "temporary transitional project" on Ark Pixel ([GitHub](https://github.com/TakWolf/fusion-pixel-font)) |
| Kenney Fonts | CC0 | UI labels | not stated | 11 files, names not listed ([Kenney](https://kenney.nl/assets/kenney-fonts)) |

The community view is blunt: a pixel font is "a very visually noisy thing that's not designed for long reads" and "absolutely a display font" ([itch.io post](https://itch.io/post/11221387)). Accessibility guidance points the same way: Xbox guideline 101 asks games to let players configure text display ([Xbox XAG 101](https://learn.microsoft.com/da-dk/gaming/accessibility/xbox-accessibility-guidelines/101)), and small text is a very common complaint among players with vision impairments ([Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/?p=3285)). Legibility over busy art improves greatly with a dark semi-transparent backing or a one-pixel outline, which is "a really cheap solution" ([cxong](https://cxong.github.io/2019/09/tips-for-legible-pixel-fonts)). Three pairings follow from this, none tested: **A, all pixel** (Press Start 2P titles at 16/24/32 px, monogram or m5x7 dialogue and chat at 32 px, Departure Mono code at 22 px); **B, readable** (Jersey 15/20 titles, Pixelify Sans dialogue, a plain humanist sans such as Nuxt UI's default Inter for chat history, Departure Mono code); and **C, zero manual hosting** (Silkscreen or Press Start 2P labels, VT323 dialogue and chat, VT323 or Kode Mono code). Whatever the pairing, a "readable text" toggle that swaps the body to a non-pixel face follows the XAG advice.

Crisp rendering has two halves. In the browser, `font-smooth` is non-standard and the `-webkit-`/`-moz-osx-` variants "only work on macOS" ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/font-smooth)), so the lever is exact native-multiple sizes, whole-pixel line heights and `image-rendering: pixelated` for frames. In PixiJS v8, BitmapText "draws characters from a pre-generated texture atlas" and its resolution is fixed when the font is created ([PixiJS BitmapText](https://pixijs.com/8.x/guides/components/scene-objects/text/bitmap)); `BitmapFont.install` can generate one from a loaded web font with `textureStyle: { scaleMode: 'nearest' }` ([PixiJS API](https://pixijs.download/v8.23.0/docs/text.BitmapFont.html)). The practical rule is to install the font at its native size (for example 16 px for m5x7 or monogram, with the accented range in `chars`) and scale the whole stage by an integer.

## One 9-slice panel style should frame both the site and the canvas

The CSS kits that give a page a game look are either dormant or not game-like. **NES.css** is the best-known (about 21.9k stars, MIT, CSS-only), but npm 2.3.0 dates from 2022 and the last push from January 2024 ([GitHub](https://github.com/nostalgic-css/NES.css)). **RPGUI** fits fantasy RPGs but was last pushed in 2023 ([GitHub](https://github.com/RonenNess/RPGUI)). **98.css, XP.css and 7.css** are maintained and MIT but give an operating-system look ([98.css](https://github.com/jdan/98.css); [7.css](https://github.com/khang-nd/7.css)). **PSone.css** imitates the PlayStation menus and was last pushed in 2023 ([GitHub](https://github.com/micah5/psone.css)). **BOOTSTRA.386** is a DOS-style Bootstrap theme ([GitHub](https://github.com/kristopolous/BOOTSTRA.386)), **pixel-borders** is a small MIT SCSS mixin for stepped corners ([demo](https://nigelotoole.github.io/pixel-borders)), and **8bitcn/ui** offers 100+ retro shadcn components but only for React ([8bitcn](https://www.8bitcn.com/docs/components)). For Nuxt UI 4 on Tailwind 4, a global kit styling bare elements would likely clash with Nuxt UI's preflight, so the low-friction path is to reimplement the two or three needed looks (pixel border, inset panel, pressed button) as Tailwind component classes or Nuxt UI theme overrides, using the kits as visual references.

The source of the frame art should be Kenney: the **Pixel UI Pack is CC0 with 750 files** of panels and buttons ([Kenney](https://kenney.nl/assets/pixel-ui-pack)), and the **UI Pack is CC0 with 430 files** ([Kenney](https://kenney.nl/assets/ui-pack)). One PNG used through CSS `border-image` on the site and through PixiJS's nine-slice sprite in the canvas gives a visually identical frame in both layers, and it stays repo-safe. If the dialogue box needs a ready-made visual-novel look, One Level Studio's **Visual Novel Dialogue GUI** has 102 PNG and SVG pieces (dialogue box, name box, choice buttons, light and dark, seven colours), "100% free to use in any commercial or non commercial project", but forbids redistributing the pack, so its sources stay out of a public repo ([itch.io](https://onelevelstudio.itch.io/dialogue-gui)).

The scene card itself follows a stable convention. Dialogue UI has four parts, **name, portrait, text body and advance indicator**, and usually sits at the bottom of the screen ([abratabia](https://www.abratabia.com/game-ui-design/dialogue-ui.php)); portraits run about **64 to 128 px** beside the text, and commercial VNs give a character **8 to 30 expression variants** ([gamedesignskills](https://gamedesignskills.com/game-design/visual-novel/)). Ren'Py's model is a useful spec: a click-to-continue indicator either "nestled" after the last character or fixed, a styled name box, a portrait that appears automatically when its character speaks, and text speed as a user setting ([Ren'Py docs](https://www.renpy.org/doc/html/dialogue.html)). For jaime that means a drawn room background, jah's or a host's large chibi portrait on the left, a name-plate tab on the box's top edge, typewriter text that the first click completes and the second advances, a blinking ▼, and Enter/Back as two stacked buttons, with instant text under `prefers-reduced-motion`.

## CC0 families cover the map, but every host must be drawn in-house

The licence landscape sorts into tiers. **Green (CC0)** needs nothing and can be committed, remixed and fed to img2img or LoRA training: Kenney states "all game assets on the asset pages are public domain licensed (CC0)" and "Attribution is not required" ([Kenney support](https://kenney.nl/support)), Ninja Adventure is "Creative Commons Zero v1.0 Universal" ([itch.io](https://pixel-boy.itch.io/ninja-adventure-asset-pack)), and so are 42 DiceBear avatar styles ([DiceBear](https://www.dicebear.com/licenses/)) and the Mr Fuffington cat ([itch.io](https://doublefree.itch.io/mr-fuffington)). **Yellow (CC BY)** needs a reachable credits page: LimeZu's Serene Village Revamped is free under CC BY 4.0 with 16x16 terrain and 24 houses but no characters ([itch.io](https://limezu.itch.io/serenevillagerevamped)). **Yellow-orange (permissive custom)**: Uncle Mugen's illustrated VN backgrounds are "OK for both Commercial and Free projects" with modifications "highly encouraged", silent on redistribution and AI ([itch.io](https://alte.itch.io/uncle-mugens-backgrounds)); Cainos Top Down Basic (32x32, no characters) allows commercial use but forbids redistribution ([itch.io](https://cainos.itch.io/pixel-art-top-down-basic)). **Orange (paid, no redistribution)**: LimeZu Modern Interiors' complete version (store page says USD 1.50 or more) allows commercial use, requires credit and forbids distributing the asset ([itch.io](https://limezu.itch.io/moderninteriors)). **Red**: Mana Seed bans its art in "any sort of NFT, Web3, or GenAI project" or "alongside 'AI' generated imagery" ([Mana Seed licence](https://selieltheshaper.weebly.com/user-license.html)); Noraneko Games says "NONE OF MY RELEASES ARE TO BE USED WITH AI IN ANY WAY" ([itch.io](https://noranekogames.itch.io/yumebackground)); CraftPix permits commercial use without credit but bans "training, fine-tuning" AI or ML on free and premium assets alike ([CraftPix](https://craftpix.net/file-licenses/)); Sprout Lands' free tier "can't be used in any commercial project" ([itch.io](https://cupnooble.itch.io/sprout-lands-asset-pack)); LimeZu's free Modern Interiors is for private or non-commercial use only ([devlog](https://limezu.itch.io/moderninteriors/devlog/207713/free-version-overview)). Because jaime.stream has an AI chat participant and AI-generated character art, Mana Seed and Noraneko are out entirely. The "No generative AI was used" tag on many itch pages describes how the asset was made; it is not a term on buyers ([itch.io](https://limezu.itch.io/moderninteriors)). Creative Commons' own position is that its licences "apply only when copyright permission is required", BY and SA conditions trigger only on public sharing, and ND content should not be used as training data ([Creative Commons](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)).

Ranked by how much of a hub one family can build, **Ninja Adventure is first** (map, interiors, animated characters, facesets, UI, audio, fonts, all CC0, though its characters are small chibi humans and ninjas), **Kenney second** (Tiny Town, RPG Urban at 16x16 with 480 files, Roguelike RPG with 1,700 files including furniture, but no confirmed walk cycles) ([Kenney RPG Urban](https://kenney.nl/assets/rpg-urban-pack); [Kenney Roguelike RPG](https://kenney.nl/assets/roguelike-rpg-pack)), **LPC third**, and LimeZu fourth. LPC is the only free family with a character generator: **64x64 frames, walk, run, slash, cast and more in four directions**, with wolf, minotaur, mouse, rabbit, rat and boar heads plus cat and wolf ears and tails, but **no lion head**, and per-layer licences (CC0, CC-BY, OGA-BY, CC-BY-SA, GPL) that require crediting every author "accessible from within your game or app" and push share-alike onto derivatives of CC-BY-SA layers ([ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)). Its 32x32 terrain and 64x64 characters also do not mix cleanly with 16x16 families. Popular 16x16 alternatives on OpenGameArt (russpuppy's CC0 "RPG Tileset", Shade's CC0 "Puny World") could only be seen through search snippets because the site returned 403 ([OGA](https://opengameart.org/content/rpg-tileset)).

The gaps matter more than the riches. **No free, commercial-safe anthro animal portrait pack with expressions was found**; real anthro portrait sets are paid ([itch.io collection](https://itch.io/c/484684/visual-novel-assets-tutorials-and-tools?page=19)), and Kenney's CC0 Animal Pack offers only simple animal heads usable as placeholders ([Kenney](https://kenney.nl/assets/animal-pack-redux)). **No free pack offers themed rooms** (gaming shed, hip-hop stand, 80s stand, music studio); Uncle Mugen's 23 bedroom and interior scenes are generic and anime-realistic, a style that may clash with chibi hosts. **Music props** exist only as tiny scattered packs, mostly with no licence text, which means all rights reserved until the author confirms ([itch.io](https://pixel-chef.itch.io/music-room-asset-pack)). That pins the art plan: CC0 tiles for the map, in-house SDXL art (the jah-v3 pipeline plus other hosts) for portraits and room backgrounds, and a rule that **no third-party art enters a LoRA dataset or img2img unless it is CC0 or Marco's own**. Non-CC0 packs stay out of the public repo (gitignored, private submodule or R2), and a `/credits` route lists every pack, author, licence, link and change.

## PixiJS v8, Tiled and a Vue overlay reuse what already exists

**Sprites.** PixiJS v8 and Phaser both read the TexturePacker-style JSON hash atlas, which is what the platformer's packer already writes; `@pixi/tilemap` examples consume exactly that ([pixijs/tilemap](https://github.com/pixijs/tilemap)). The fixed grid conventions convert into it at build time: RPG Maker MZ characters are **48x48 with 4 directions and 3 patterns each** ([RPG Maker MZ Help](https://rpgmakerofficial.com/product/MZ_help-en/01_11_01.html)), which matches the rpgchara LoRA grids from session 2026-11-22, and LPC uses 64x64 frames ([ULPC](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)). Aseprite (v1.3.18.6, September 2026) exports sheets by tag ([Aseprite docs](https://www.aseprite.org/docs/sprite-sheet/)); converting its `frameTags` into Pixi's `animations` map is a small step. An RPG Maker-style 3x4 walk is the cheapest four-direction cycle to produce, about a third of LPC's frames. One scale tension is unresolved in the notes: those RPG Maker sprites are 48 px while the CC0 tile families are 16 px, so either the hub runs on 48 px characters over upscaled tiles or the generated sprites get downscaled and quantised to the palette; the prototype should decide by eye.

**Maps.** **Tiled** is actively released (1.12 in March 2026, 1.12.2 in May, daily commits) ([mapeditor.org](https://www.mapeditor.org/2026/03/13/tiled-1-12-released.html)) and has a current PixiJS v8 loader: **pixi-tiledmap 2.11.1 (2026-11-20, MIT)** reads TMJ/TMX with tile, object, image and group layers, animated tiles, an `Assets` loader extension and nearest-neighbour textures by default ([riebel/pixi-tiledmap](https://github.com/riebel/pixi-tiledmap)). LDtk is maintained in the repo but its last tagged release is **v1.5.3 from January 2024**, and its loader list has no Pixi or Phaser entry ([LDtk loaders](https://ldtk.io/api/)). `@pixi/tilemap` 5.x targets v8 and caps a tilemap at 16k tiles; a 64x48 hub is about 3,072 tiles per layer. Doors belong in Tiled object layers with properties such as composition id, pattern id and host id, which is the WorkAdventure pattern of map areas that trigger actions ([WorkAdventure](https://github.com/workadventure/workadventure)).

**Engine.** **Phaser 4** has been stable since April 2026 (4.2.1 in July) and bundles Tiled loading, camera follow, Arcade physics and scenes, at **313 to 345 KB gzipped** ([Phaser README](https://unpkg.com/phaser@4.2.1/README.md)). **PixiJS 8.23.0** (2026-11-11) is a renderer, but the team already has a Pixi loop, input, camera, packer and Strudel player, and a top-down hub needs little physics. **pixi-viewport 7.0.3** supplies follow, clamp and pinch-zoom on v8 ([GitHub](https://github.com/pixijs-userland/pixi-viewport)). Excalibur 1.0 (November 2026) is the one engine with official Tiled and LDtk plugins, but would mean a rewrite. The recommendation is to stay on Pixi.

**Tap-to-move.** EasyStar.js is about 7 KB, MIT and typed, but its last npm release is from 2020 ([GitHub](https://github.com/prettymuchbryce/easystarjs)); PathFinding.js last published in 2016. Both are finished software, and on a few thousand tiles a synchronous in-house A* of about 100 lines finishes well within a frame. Taps should snap to the nearest walkable tile, path to an interaction tile in front of doors and NPCs, show a brief marker, and any keyboard input should cancel the path; viewport drag must be off (or two-finger) so taps are unambiguous. These UX points are design inferences, not sourced conventions. For pixel scaling, a 16:9 base such as 320x180 or 384x216 at the largest integer zoom, with antialiasing off, is general practice rather than a cited rule.

**Dialogue.** For "host greets, Enter or Back", a typed JSON tree of about 20 lines is enough. **Ink with inkjs** (MIT, zero dependencies, `Continue()` and `currentChoices`) is the mature upgrade path, with the Inky editor for writers ([inkjs](https://github.com/y-lohse/inkjs); [Inky](https://github.com/inkle/inky)); Yarn Spinner has no official JS runtime ([Yarn Spinner](https://yarnspinner.dev/blog/yarn-spinner-in-2026/)). Full VN engines want to own the page, and the Pixi-based Pixi'VN is GPL-3.0 ([Pixi'VN](https://github.com/DRincs-Productions/pixi-vn/blob/main/README.md)), so the scene card should be a Vue component behind a small `DialogueRunner` interface, with an optional "talk" choice handing off to the AI host while navigation choices stay authored.

**Nuxt embedding.** PixiJS v8 initialises asynchronously with `await app.init()` ([PixiJS v8 migration](https://pixijs.com/8.x/guides/migrations/v8)), so the game lives in a client-only component that dynamically imports Pixi in `onMounted` and destroys it on unmount. A crash on navigating back to a Pixi view after 8.13 was fixed by setting both `releaseGlobalResources` and `removeView` on destroy ([pixi-react 639](https://github-users.yhajoa.workers.dev/pixijs/pixi-react/pull/639)). `<NuxtPage keepalive>` is the alternative for an instant return ([Nuxt docs](https://nuxt.com/docs/4.x/api/components/nuxt-page)). A Pinia store holds `playerPos`, `lastDoorId` and `dialogOpen`; Enter pauses the ticker and calls `navigateTo` to the composition room; return spawns one tile in front of the last door; an SSR fallback lists the rooms for crawlers and no-JS visitors.

**Multiplayer.** Live presence fits **one Durable Object per hub using the WebSocket Hibernation API** or PartyServer. Incoming messages bill **20:1**, 1M requests and 400,000 GB-s are included in the **USD 5/month** Workers Paid minimum, and Cloudflare's own hibernating chat example costs USD 20.65 a month for 100 objects with 100 sockets each ([DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)). The researcher's estimate is that 100 player-hours of movement at 10 Hz is about 180k billable requests and a DO awake 24/7 stays inside the included duration. PartyKit is now Cloudflare's `partyserver`, still marked "Work in Progress" ([cloudflare/partykit](https://github.com/cloudflare/partykit)); the Agents SDK `setState` suits low-frequency shared state, not positions ([Agents docs](https://developers.cloudflare.com/agents/api-reference/store-and-sync-state/)); boardgame.io via the 0.1.0 `bgio-partykit` fits turn-based minigames with risk ([pkgstats](https://www.pkgstats.com/pkg:bgio-partykit)); and Colyseus does not run on Workers.

## Recommended stack for the first prototype

| Layer | Recommendation | Why | Fallback |
|---|---|---|---|
| Theme | Cosy 16x16 town map + hi-bit AI host portraits on scene cards | Matches the vision structure; deepest CC0 pool; identity carried by hosts | Soft pastel variant (Pear36 / NA16) |
| Palette | Resurrect 64 | Widest ramps for crimson, fur, denim and lawns; only palette with explicit commercial OK; 15.2:1 text pair | Endesga 32 (punchier, 18.0:1) |
| Brand colour rule | Crimson for fills and large type only; orange (#F79617 or #FBB954) for small accent text on dark | Crimson fails 4.5:1 in every palette | none |
| Fonts | Press Start 2P or Jersey titles; monogram (CC0, lists Portuguese) for dialogue and chat; Departure Mono for code; readable-text toggle to Inter | Display vs reading split, accessibility | All-Google set C |
| UI frames | Kenney Pixel UI Pack 9-slice via CSS `border-image` and Pixi nine-slice; Tailwind component classes | CC0, identical in DOM and canvas, no kit clash | One Level Studio Dialogue GUI (private sources) |
| Map art | Ninja Adventure, then Kenney Tiny Town / Roguelike RPG | CC0, complete | LimeZu Serene Village (CC BY 4.0) |
| Hosts and rooms | In-house SDXL (jah-v3 + band), quantised to the palette for sprites | No free anthro portraits or themed rooms exist | Kenney animal heads as placeholders |
| Map editor | Tiled + pixi-tiledmap; doors as object-layer properties | Active, v8 loader, data in the map | LDtk via TMX export |
| Engine | PixiJS v8 + pixi-viewport | Reuses the platformer code; small | Phaser 4 |
| Movement | In-house grid A* (or EasyStar), tap and keyboard into one velocity | Tiny grid, no stale dependency | PathFinding.js |
| Dialogue | Typed JSON behind `DialogueRunner`; Vue overlay card | 20 lines for Enter/Back | Ink + inkjs |
| Embedding | `HubGame.client.vue`, Pinia, destroy on unmount | Safe SSR on the Worker | `<NuxtPage keepalive>` |
| Multiplayer | Later: one hibernating DO per hub | Fits the USD 5 minimum | PartyServer |

## Conclusion

The research shifts the identity question from "which retro era" to "which colour carries jah". Every palette can draw a crimson lion, but none can set crimson text, so the brand has to be built as crimson shapes framed by orange type and dark navy-purple surfaces, and that rule should be written into the design tokens before anyone draws a house. The second shift is that free assets solve the cheapest part of the problem (grass, paths, roofs, panels) and none of the expensive part (anthro hosts, themed rooms, music props), which means the hub's distinctiveness will come almost entirely from the in-house image pipeline. That makes the CC0-only rule for training data and the scale decision between 16 px tiles and 48 px RPG Maker sprites the two choices most worth settling in the first prototype session.

Several facts remain open and should be checked before public launch: Portuguese coverage of m5x7, Ninja Adventure's exact walk frames and palette, the LPC sheet row order, Lospec's general terms, Kenney's bundled licence text on AI, and the WorkAdventure licence. None blocks a navigation-only prototype, which can be built today from CC0 tiles, one palette, one font pair and the existing Pixi code.

## Appendix A. All 38 Lospec palettes with exact hex

Hex values were copied programmatically from `lospec.com/palette-list/<slug>.json` on 2026-11-23. Lospec pages state no palette licence; Resurrect 64's author gave explicit commercial permission in a comment. Swatch PNG URLs follow the pattern `https://lospec.com/palette-list/<slug>-32x.png`; HTTP 200 was confirmed only for sweetie-16, endesga-32, resurrect-64 and apollo, the others are assumed to follow the same pattern.

**PICO-8** (16 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/pico-8.json; swatch PNG https://lospec.com/palette-list/pico-8-32x.png

`#000000 #1D2B53 #7E2553 #008751 #AB5236 #5F574F #C2C3C7 #FFF1E8 #FF004D #FFA300 #FFEC27 #00E436 #29ADFF #83769C #FF77A8 #FFCCAA`

**Sweetie 16** (16 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/sweetie-16.json; swatch PNG https://lospec.com/palette-list/sweetie-16-32x.png

`#1A1C2C #5D275D #B13E53 #EF7D57 #FFCD75 #A7F070 #38B764 #257179 #29366F #3B5DC9 #41A6F6 #73EFF7 #F4F4F4 #94B0C2 #566C86 #333C57`

**DawnBringer 16** (16 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/dawnbringer-16.json; swatch PNG https://lospec.com/palette-list/dawnbringer-16-32x.png

`#140C1C #442434 #30346D #4E4A4E #854C30 #346524 #D04648 #757161 #597DCE #D27D2C #8595A1 #6DAA2C #D2AA99 #6DC2CA #DAD45E #DEEED6`

**DawnBringer 32** (32 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/dawnbringer-32.json; swatch PNG https://lospec.com/palette-list/dawnbringer-32-32x.png

`#000000 #222034 #45283C #663931 #8F563B #DF7126 #D9A066 #EEC39A #FBF236 #99E550 #6ABE30 #37946E #4B692F #524B24 #323C39 #3F3F74 #306082 #5B6EE1 #639BFF #5FCDE4 #CBDBFC #FFFFFF #9BADB7 #847E87 #696A6A #595652 #76428A #AC3232 #D95763 #D77BBA #8F974A #8A6F30`

**Endesga 16** (16 colours; author per Lospec: ENDESGA). Source data https://lospec.com/palette-list/endesga-16.json; swatch PNG https://lospec.com/palette-list/endesga-16-32x.png

`#E4A672 #B86F50 #743F39 #3F2832 #9E2835 #E53B44 #FB922B #FFE762 #63C64D #327345 #193D3F #4F6781 #AFBFD2 #FFFFFF #2CE8F4 #0484D1`

**Endesga 32** (32 colours; author per Lospec: ENDESGA). Source data https://lospec.com/palette-list/endesga-32.json; swatch PNG https://lospec.com/palette-list/endesga-32-32x.png

`#BE4A2F #D77643 #EAD4AA #E4A672 #B86F50 #733E39 #3E2731 #A22633 #E43B44 #F77622 #FEAE34 #FEE761 #63C74D #3E8948 #265C42 #193C3E #124E89 #0099DB #2CE8F5 #FFFFFF #C0CBDC #8B9BB4 #5A6988 #3A4466 #262B44 #181425 #FF0044 #68386C #B55088 #F6757A #E8B796 #C28569`

**Endesga 64** (64 colours; author per Lospec: ENDESGA). Source data https://lospec.com/palette-list/endesga-64.json; swatch PNG https://lospec.com/palette-list/endesga-64-32x.png

`#FF0040 #131313 #1B1B1B #272727 #3D3D3D #5D5D5D #858585 #B4B4B4 #FFFFFF #C7CFDD #92A1B9 #657392 #424C6E #2A2F4E #1A1932 #0E071B #1C121C #391F21 #5D2C28 #8A4836 #BF6F4A #E69C69 #F6CA9F #F9E6CF #EDAB50 #E07438 #C64524 #8E251D #FF5000 #ED7614 #FFA214 #FFC825 #FFEB57 #D3FC7E #99E65F #5AC54F #33984B #1E6F50 #134C4C #0C2E44 #00396D #0069AA #0098DC #00CDF9 #0CF1FF #94FDFF #FDD2ED #F389F5 #DB3FFD #7A09FA #3003D9 #0C0293 #03193F #3B1443 #622461 #93388F #CA52C9 #C85086 #F68187 #F5555D #EA323C #C42430 #891E2B #571C27`

**hept32** (32 colours; author per Lospec: ENDESGA). Source data https://lospec.com/palette-list/hept32.json; swatch PNG https://lospec.com/palette-list/hept32-32x.png

`#000000 #180D2F #353658 #686B72 #8B97B6 #C5CDDB #FFFFFF #5EE9E9 #2890DC #1831A7 #053239 #005F41 #08B23B #47F641 #E8FF75 #FBBE82 #DE9751 #B66831 #8A4926 #461C14 #1E090D #720D0D #813704 #DA2424 #EF6E10 #ECAB11 #ECE910 #F78D8D #F94E6D #C12458 #841252 #3D083B`

**AAP-64** (64 colours; author per Lospec: Adigun A. Polack). Source data https://lospec.com/palette-list/aap-64.json; swatch PNG https://lospec.com/palette-list/aap-64-32x.png

`#060608 #141013 #3B1725 #73172D #B4202A #DF3E23 #FA6A0A #F9A31B #FFD541 #FFFC40 #D6F264 #9CDB43 #59C135 #14A02E #1A7A3E #24523B #122020 #143464 #285CC4 #249FDE #20D6C7 #A6FCDB #FFFFFF #FEF3C0 #FAD6B8 #F5A097 #E86A73 #BC4A9B #793A80 #403353 #242234 #221C1A #322B28 #71413B #BB7547 #DBA463 #F4D29C #DAE0EA #B3B9D1 #8B93AF #6D758D #4A5462 #333941 #422433 #5B3138 #8E5252 #BA756A #E9B5A3 #E3E6FF #B9BFFB #849BE4 #588DBE #477D85 #23674E #328464 #5DAF8D #92DCBA #CDF7E2 #E4D2AA #C7B08B #A08662 #796755 #5A4E44 #423934`

**Resurrect 32** (32 colours; author per Lospec: Kerrie Lake). Source data https://lospec.com/palette-list/resurrect-32.json; swatch PNG https://lospec.com/palette-list/resurrect-32-32x.png

`#FFFFFF #FB6B1D #E83B3B #831C5D #C32454 #F04F78 #F68181 #FCA790 #E3C896 #AB947A #966C6C #625565 #3E3546 #0B5E65 #0B8A8F #1EBC73 #91DB69 #FBFF86 #FBB954 #CD683D #9E4539 #7A3045 #6B3E75 #905EA9 #A884F3 #EAADED #8FD3FF #4D9BE6 #4D65B4 #484A77 #30E1B9 #8FF8E2`

**Resurrect 64** (64 colours; author per Lospec: Kerrie Lake). Source data https://lospec.com/palette-list/resurrect-64.json; swatch PNG https://lospec.com/palette-list/resurrect-64-32x.png

`#2E222F #3E3546 #625565 #966C6C #AB947A #694F62 #7F708A #9BABB2 #C7DCD0 #FFFFFF #6E2727 #B33831 #EA4F36 #F57D4A #AE2334 #E83B3B #FB6B1D #F79617 #F9C22B #7A3045 #9E4539 #CD683D #E6904E #FBB954 #4C3E24 #676633 #A2A947 #D5E04B #FBFF86 #165A4C #239063 #1EBC73 #91DB69 #CDDF6C #313638 #374E4A #547E64 #92A984 #B2BA90 #0B5E65 #0B8A8F #0EAF9B #30E1B9 #8FF8E2 #323353 #484A77 #4D65B4 #4D9BE6 #8FD3FF #45293F #6B3E75 #905EA9 #A884F3 #EAADED #753C54 #A24B6F #CF657F #ED8099 #831C5D #C32454 #F04F78 #F68181 #FCA790 #FDCBB0`

**Apollo** (46 colours; author per Lospec: AdamCYounis). Source data https://lospec.com/palette-list/apollo.json; swatch PNG https://lospec.com/palette-list/apollo-32x.png

`#172038 #253A5E #3C5E8B #4F8FBA #73BED3 #A4DDDB #19332D #25562E #468232 #75A743 #A8CA58 #D0DA91 #4D2B32 #7A4841 #AD7757 #C09473 #D7B594 #E7D5B3 #341C27 #602C2C #884B2B #BE772B #DE9E41 #E8C170 #241527 #411D31 #752438 #A53030 #CF573C #DA863E #1E1D39 #402751 #7A367B #A23E8C #C65197 #DF84A5 #090A14 #10141F #151D28 #202E37 #394A50 #577277 #819796 #A8B5B2 #C7CFCC #EBEDE9`

**NA16** (16 colours; author per Lospec: Nauris). Source data https://lospec.com/palette-list/na16.json; swatch PNG https://lospec.com/palette-list/na16-32x.png

`#8C8FAE #584563 #3E2137 #9A6348 #D79B7D #F5EDBA #C0C741 #647D34 #E4943A #9D303B #D26471 #70377F #7EC4C1 #34859D #17434B #1F0E1C`

**Pear36** (36 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Source data https://lospec.com/palette-list/pear36.json; swatch PNG https://lospec.com/palette-list/pear36-32x.png

`#5E315B #8C3F5D #BA6156 #F2A65E #FFE478 #CFFF70 #8FDE5D #3CA370 #3D6E70 #323E4F #322947 #473B78 #4B5BAB #4DA6FF #66FFE3 #FFFFEB #C2C2D1 #7E7E8F #606070 #43434F #272736 #3E2347 #57294B #964253 #E36956 #FFB570 #FF9166 #EB564B #B0305C #73275C #422445 #5A265E #80366B #BD4882 #FF6B97 #FFB5B5`

**Lospec500** (42 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/lospec500.json; swatch PNG https://lospec.com/palette-list/lospec500-32x.png

`#10121C #2C1E31 #6B2643 #AC2847 #EC273F #94493A #DE5D3A #E98537 #F3A833 #4D3533 #6E4C30 #A26D3F #CE9248 #DAB163 #E8D282 #F7F3B7 #1E4044 #006554 #26854C #5AB552 #9DE64E #008B8B #62A477 #A6CB96 #D3EED3 #3E3B65 #3859B3 #3388DE #36C5F4 #6DEAD6 #5E5B8C #8C78A5 #B0A7B8 #DECEED #9A4D76 #C878AF #CC99FF #FA6E79 #FFA2AC #FFD1D5 #F6E8E0 #FFFFFF`

**Zughy 32** (32 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/zughy-32.json; swatch PNG https://lospec.com/palette-list/zughy-32-32x.png

`#472D3C #5E3643 #7A444A #A05B53 #BF7958 #EEA160 #F4CCA1 #B6D53C #71AA34 #397B44 #3C5956 #302C2E #5A5353 #7D7071 #A0938E #CFC6B8 #DFF6F5 #8AEBF1 #28CCDF #3978A8 #394778 #39314B #564064 #8E478C #CD6093 #FFAEB6 #F4B41B #F47E1B #E6482E #A93B3B #827094 #4F546B`

**mulfok32** (32 colours; author per Lospec: mulfok). Source data https://lospec.com/palette-list/mulfok32.json; swatch PNG https://lospec.com/palette-list/mulfok32-32x.png

`#5BA675 #6BC96C #ABDD64 #FCEF8D #FFB879 #EA6262 #CC425E #A32858 #751756 #390947 #611851 #873555 #A6555F #C97373 #F2AE99 #FFC3F2 #EE8FCB #D46EB3 #873E84 #1F102A #4A3052 #7B5480 #A6859F #D9BDC8 #FFFFFF #AEE2FF #8DB7FF #6D80FA #8465EC #834DC4 #7D2DA0 #4E187C`

**Vinik24** (24 colours; author per Lospec: Vinik). Source data https://lospec.com/palette-list/vinik24.json; swatch PNG https://lospec.com/palette-list/vinik24-32x.png

`#000000 #6F6776 #9A9A97 #C5CCB8 #8B5580 #C38890 #A593A5 #666092 #9A4F50 #C28D75 #7CA1C0 #416AA3 #8D6268 #BE955C #68ACA9 #387080 #6E6962 #93A167 #6EAA78 #557064 #9D9F7F #7E9E99 #5D6872 #433455`

**CC-29** (29 colours; author per Lospec: Alpha6). Source data https://lospec.com/palette-list/cc-29.json; swatch PNG https://lospec.com/palette-list/cc-29-32x.png

`#F2F0E5 #B8B5B9 #868188 #646365 #45444F #3A3858 #212123 #352B42 #43436A #4B80CA #68C2D3 #A2DCC7 #EDE19E #D3A068 #B45252 #6A536E #4B4158 #80493A #A77B5B #E5CEB4 #C2D368 #8AB060 #567B79 #4E584A #7B7243 #B2B47E #EDC8C4 #CF8ACB #5F556A`

**Journey** (64 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Source data https://lospec.com/palette-list/journey.json; swatch PNG https://lospec.com/palette-list/journey-32x.png

`#050914 #110524 #3B063A #691749 #9C3247 #D46453 #F5A15D #FFCF8E #FF7A7D #FF417D #D61A88 #94007A #42004E #220029 #100726 #25082C #3D1132 #73263D #BD4035 #ED7B39 #FFB84A #FFF540 #C6D831 #77B02A #429058 #2C645E #153C4A #052137 #0E0421 #0C0B42 #032769 #144491 #488BD4 #78D7FF #B0FFF1 #FAFFFF #C7D4E1 #928FB8 #5B537D #392946 #24142C #0E0F2C #132243 #1A466B #10908E #28C074 #3DFF6E #F8FFB8 #F0C297 #CF968C #8F5765 #52294B #0F022E #35003B #64004C #9B0E3E #D41E3C #ED4C40 #FF9757 #D4662F #9C341A #691B22 #450C28 #2D002E`

**Bubblegum 16** (16 colours; author per Lospec: PineappleOnPizza(Comissions Open)). Source data https://lospec.com/palette-list/bubblegum-16.json; swatch PNG https://lospec.com/palette-list/bubblegum-16-32x.png

`#16171A #7F0622 #D62411 #FF8426 #FFD100 #FAFDFF #FF80A4 #FF2674 #94216A #430067 #234975 #68AED4 #BFFF3C #10D275 #007899 #002859`

**Island Joy 16** (16 colours; author per Lospec: Kerrie Lake). Source data https://lospec.com/palette-list/island-joy-16.json; swatch PNG https://lospec.com/palette-list/island-joy-16-32x.png

`#FFFFFF #6DF7C1 #11ADC1 #606C81 #393457 #1E8875 #5BB361 #A1E55A #F7E476 #F99252 #CB4D68 #6A3771 #C92464 #F48CB6 #F7B69E #9B9C82`

**Fantasy 24** (24 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/fantasy-24.json; swatch PNG https://lospec.com/palette-list/fantasy-24-32x.png

`#1F240A #39571C #A58C27 #EFAC28 #EFD8A1 #AB5C1C #183F39 #EF692F #EFB775 #A56243 #773421 #724113 #2A1D0D #392A1C #684C3C #927E6A #276468 #EF3A0C #45230D #3C9F9C #9B1A0A #36170C #550F0A #300F0A`

**Lost Century** (16 colours; author per Lospec: SurrealEmber). Source data https://lospec.com/palette-list/lost-century.json; swatch PNG https://lospec.com/palette-list/lost-century-32x.png

`#D1B187 #C77B58 #AE5D40 #79444A #4B3D44 #BA9158 #927441 #4D4539 #77743B #B3A555 #D2C9A5 #8CABA1 #4B726E #574852 #847875 #AB9B8E`

**Steam Lords** (16 colours; author per Lospec: Slynyrd). Source data https://lospec.com/palette-list/steam-lords.json; swatch PNG https://lospec.com/palette-list/steam-lords-32x.png

`#213B25 #3A604A #4F7754 #A19F7C #77744F #775C4F #603B3A #3B2137 #170E19 #2F213B #433A60 #4F5277 #65738C #7C94A1 #A0B9BA #C0D1CC`

**SLSO8** (8 colours; author per Lospec: Luis Miguel Maldonado). Source data https://lospec.com/palette-list/slso8.json; swatch PNG https://lospec.com/palette-list/slso8-32x.png

`#0D2B45 #203C56 #544E68 #8D697A #D08159 #FFAA5E #FFD4A3 #FFECD6`

**Nyx8** (8 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/nyx8.json; swatch PNG https://lospec.com/palette-list/nyx8-32x.png

`#08141E #0F2A3F #20394F #F6D6BD #C3A38A #997577 #816271 #4E495F`

**Dreamscape8** (8 colours; author per Lospec: Kerrie Lake). Source data https://lospec.com/palette-list/dreamscape8.json; swatch PNG https://lospec.com/palette-list/dreamscape8-32x.png

`#C9CCA1 #CAA05A #AE6A47 #8B4049 #543344 #515262 #63787D #8EA091`

**Rust Gold 8** (8 colours; author per Lospec: Trigo Mathmancer). Source data https://lospec.com/palette-list/rust-gold-8.json; swatch PNG https://lospec.com/palette-list/rust-gold-8-32x.png

`#F6CD26 #AC6B26 #563226 #331C17 #BB7F57 #725956 #393939 #202020`

**Ammo-8** (8 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/ammo-8.json; swatch PNG https://lospec.com/palette-list/ammo-8-32x.png

`#040C06 #112318 #1E3A29 #305D42 #4D8061 #89A257 #BEDC7F #EEFFCC`

**Midnight ablaze** (7 colours; author per Lospec: Inkpendude). Source data https://lospec.com/palette-list/midnight-ablaze.json; swatch PNG https://lospec.com/palette-list/midnight-ablaze-32x.png

`#FF8274 #D53C6A #7C183C #460E2B #31051E #1F0510 #130208`

**Oil 6** (6 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/oil-6.json; swatch PNG https://lospec.com/palette-list/oil-6-32x.png

`#FBF5EF #F2D3AB #C69FA5 #8B6D9C #494D7E #272744`

**Twilight 5** (5 colours; author per Lospec: Star). Source data https://lospec.com/palette-list/twilight-5.json; swatch PNG https://lospec.com/palette-list/twilight-5-32x.png

`#FBBBAD #EE8695 #4A7A96 #333F58 #292831`

**Nintendo Gameboy (bgb)** (4 colours; author per Lospec: not stated in Lospec JSON). Source data https://lospec.com/palette-list/nintendo-gameboy-bgb.json; swatch PNG https://lospec.com/palette-list/nintendo-gameboy-bgb-32x.png

`#081820 #346856 #88C070 #E0F8D0`

**Kirokaze Gameboy** (4 colours; author per Lospec: Kirokaze). Source data https://lospec.com/palette-list/kirokaze-gameboy.json; swatch PNG https://lospec.com/palette-list/kirokaze-gameboy-32x.png

`#332C50 #46878F #94E344 #E2F3E4`

**Ice Cream GB** (4 colours; author per Lospec: Kerrie Lake). Source data https://lospec.com/palette-list/ice-cream-gb.json; swatch PNG https://lospec.com/palette-list/ice-cream-gb-32x.png

`#7C3F58 #EB6B6F #F9A875 #FFF6D3`

**2bit demichrome** (4 colours; author per Lospec: Space Sandwich). Source data https://lospec.com/palette-list/2bit-demichrome.json; swatch PNG https://lospec.com/palette-list/2bit-demichrome-32x.png

`#211E20 #555568 #A0A08B #E9EFEC`

**Hollow** (4 colours; author per Lospec: Poltergasm). Source data https://lospec.com/palette-list/hollow.json; swatch PNG https://lospec.com/palette-list/hollow-32x.png

`#0F0F1B #565A75 #C6B7BE #FAFBF6`

## Appendix B. Image URLs with source page and licence

Licence column gives the licence of the depicted asset where known; preview images themselves rarely carry a separate licence. Images marked "not confirmed" were derived or not fetched.

| # | Image (caption) | Direct URL | Source page | Licence |
|---|---|---|---|---|
| 1 | Kenney Tiny Town preview | https://kenney.nl/media/pages/assets/tiny-town/fc6adf02eb-1674742335/preview.png | https://kenney.nl/assets/tiny-town | CC0 (HTTP 200 confirmed) |
| 2 | Kenney Tiny Town sample | https://kenney.nl/media/pages/assets/tiny-town/e241a9f6c0-1674742338/sample.png | https://kenney.nl/assets/tiny-town | CC0 |
| 3 | Kenney RPG Urban Pack preview | https://kenney.nl/media/pages/assets/rpg-urban-pack/2a8a959de1-1677578569/preview.png | https://kenney.nl/assets/rpg-urban-pack | CC0 |
| 4 | Kenney RPG Urban Pack sample | https://kenney.nl/media/pages/assets/rpg-urban-pack/ddc38bb8e5-1677578571/sample.png | https://kenney.nl/assets/rpg-urban-pack | CC0 |
| 5 | Kenney Roguelike RPG Pack preview | https://kenney.nl/media/pages/assets/roguelike-rpg-pack/0bbebdc877-1677697409/preview.png | https://kenney.nl/assets/roguelike-rpg-pack | CC0 |
| 6 | Kenney Roguelike RPG Pack sample | https://kenney.nl/media/pages/assets/roguelike-rpg-pack/6b88b8d663-1677697411/sample1.png | https://kenney.nl/assets/roguelike-rpg-pack | CC0 |
| 7 | Kenney Roguelike Characters preview | https://kenney.nl/media/pages/assets/roguelike-characters/86559e078a-1677694929/preview.png | https://kenney.nl/assets/roguelike-characters | CC0 |
| 8 | Kenney Roguelike Characters sample | https://kenney.nl/media/pages/assets/roguelike-characters/da661e4fb3-1677694932/sample.png | https://kenney.nl/assets/roguelike-characters | CC0 |
| 9 | Kenney Animal Pack preview | https://kenney.nl/media/pages/assets/animal-pack-remastered/e08024dab7-1677666930/preview.png | https://kenney.nl/assets/animal-pack-redux | CC0 |
| 10 | Kenney UI Pack preview | https://kenney.nl/media/pages/assets/ui-pack/ab9e396e4d-1718203978/preview.png | https://kenney.nl/assets/ui-pack | CC0 |
| 11 | Kenney UI Pack sample | https://kenney.nl/media/pages/assets/ui-pack/249266460a-1718203984/sample.png | https://kenney.nl/assets/ui-pack | CC0 |
| 12 | Kenney Pixel UI Pack preview | https://kenney.nl/media/pages/assets/pixel-ui-pack/0ac499be0d-1677661504/preview.png | https://kenney.nl/assets/pixel-ui-pack | CC0 |
| 13 | Kenney Fonts preview | https://kenney.nl/media/pages/assets/kenney-fonts/703183582c-1677661704/preview.png | https://kenney.nl/assets/kenney-fonts | CC0 |
| 14 | Ninja Adventure village scene (GIF) | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzU0NzM5MjMuZ2lm/original/YzEJnE.gif | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 15 | Ninja Adventure village tileset | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM3Njg0LnBuZw==/original/%2B6s396.png | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 16 | Ninja Adventure village tiles (thumbnail) | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM3Njg0LnBuZw==/347x500/SWrVvI.png | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 17 | Ninja Adventure portrait facesets | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MTE3LnBuZw==/original/pIId3S.png | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 18 | Ninja Adventure characters | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MDA4LnBuZw==/original/VLynPf.png | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 19 | Ninja Adventure characters (thumbnail) | https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MDA4LnBuZw==/347x500/yDDd9O.png | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 |
| 20 | Sprout Lands preview (GIF) | https://img.itch.zone/aW1nLzczMTk2MTIuZ2lm/original/D6cnPB.gif | https://cupnooble.itch.io/sprout-lands-asset-pack | Free tier non-commercial only; premium commercial; credit Cup Nooble |
| 21 | Sprout Lands preview | https://img.itch.zone/aW1hZ2UvMTI1NjEzOC84MTgyODc0LnBuZw==/original/OniLGN.png | https://cupnooble.itch.io/sprout-lands-asset-pack | as above |
| 22 | LimeZu Serene Village preview 1 | https://img.itch.zone/aW1hZ2UvODAzMTc5LzQ1NDY2OTgucG5n/347x500/3pyOCr.png | https://limezu.itch.io/serenevillagerevamped | CC BY 4.0 |
| 23 | LimeZu Serene Village preview 2 | https://img.itch.zone/aW1hZ2UvODAzMTc5LzQ0OTg3NTUucG5n/347x500/wkmj18.png | https://limezu.itch.io/serenevillagerevamped | CC BY 4.0 |
| 24 | LimeZu Modern Exteriors (GIF 1) | https://img.itch.zone/aW1hZ2UvMTMyOTQyNi8xMTUzNDAzNC5naWY=/original/rSRo%2Ff.gif | https://limezu.itch.io/modernexteriors | Paid; commercial OK, credit required, no redistribution |
| 25 | LimeZu Modern Exteriors (GIF 2) | https://img.itch.zone/aW1hZ2UvMTMyOTQyNi84ODI2NDUxLmdpZg==/original/srsSOL.gif | https://limezu.itch.io/modernexteriors | as above |
| 26 | LimeZu Modern Interiors preview | https://img.itch.zone/aW1nLzE0NDQ0MjQ2LnBuZw==/original/ktRuAu.png | https://limezu.itch.io/moderninteriors | Paid complete version commercial with credit, no redistribution; free version non-commercial |
| 27 | LimeZu Modern Interiors header | https://img.itch.zone/aW1nLzQyNzI0MTEucG5n/original/wWsrJe.png | https://limezu.itch.io/moderninteriors | as above |
| 28 | LimeZu Modern Interiors room (GIF) | https://img.itch.zone/aW1nLzcwMzQyNjEuZ2lm/original/qbqaiE.gif | https://limezu.itch.io/moderninteriors | as above |
| 29 | Cainos Top Down Basic preview 1 | https://img.itch.zone/aW1nLzU4ODcxMzUucG5n/original/A%2B%2Fbft.png | https://cainos.itch.io/pixel-art-top-down-basic | Free and commercial, credit optional, no redistribution |
| 30 | Cainos Top Down Basic preview 2 | https://img.itch.zone/aW1hZ2UvMTAzMDc1Mi81ODg2OTkwLnBuZw==/original/Up89zK.png | https://cainos.itch.io/pixel-art-top-down-basic | as above |
| 31 | Mana Seed Character Base preview | https://img.itch.zone/aW1nLzY2MzY4MzEucG5n/original/MZfmHo.png | https://seliel-the-shaper.itch.io/character-base | Mana Seed licence: bans ML datasets and use alongside AI content (excluded for jaime) |
| 32 | Mana Seed Character Base (GIF) | https://img.itch.zone/aW1hZ2UvNTYyNjc2LzUwOTQyNjEuZ2lm/original/jQKccq.gif | https://seliel-the-shaper.itch.io/character-base | as above |
| 33 | Uncle Mugen backgrounds header | https://img.itch.zone/aW1nLzEzMjYxMjUucG5n/original/qi9cZj.png | https://alte.itch.io/uncle-mugens-backgrounds | Commercial and free OK, edits OK, credit optional |
| 34 | Uncle Mugen backgrounds thumbnail | https://img.itch.zone/aW1hZ2UvMjczNzg5LzEzMjY2MTYuanBn/347x500/q9lXrD.jpg | https://alte.itch.io/uncle-mugens-backgrounds | as above |
| 35 | Noraneko backgrounds Pack 1 | https://img.itch.zone/aW1hZ2UvNTQ5Mjc5LzY4Nzg0NTAucG5n/347x500/kCI4M9.png | https://noranekogames.itch.io/yumebackground | Games only, credit required, no AI use of any kind (excluded) |
| 36 | Noraneko backgrounds Pack 2 | https://img.itch.zone/aW1hZ2UvNTQ5Mjc5LzY4Nzg0NTEucG5n/347x500/bmWxbA.png | https://noranekogames.itch.io/yumebackground | as above |
| 37 | One Level Studio Dialogue GUI 1 | https://img.itch.zone/aW1nLzIxNzI4NjgyLnBuZw==/original/uCLBnb.png | https://onelevelstudio.itch.io/dialogue-gui | Free commercial and non-commercial; no redistribution |
| 38 | One Level Studio Dialogue GUI 2 | https://img.itch.zone/aW1nLzIxNzI4Njg2LnBuZw==/original/DdycEH.png | https://onelevelstudio.itch.io/dialogue-gui | as above |
| 39 | Pixel chef Music room pack (GIF) | https://img.itch.zone/aW1hZ2UvMjc5NTA0Ny8xNjY4NTc0Mi5naWY=/original/Bbh%2BJa.gif | https://pixel-chef.itch.io/music-room-asset-pack | No licence stated (treat as all rights reserved) |
| 40 | Pixel chef Music room pack | https://img.itch.zone/aW1hZ2UvMjc5NTA0Ny8xNjY4NTcwNi5wbmc=/original/O2x%2B3%2B.png | https://pixel-chef.itch.io/music-room-asset-pack | as above |
| 41 | m5x7 specimen | http://i.imgur.com/UwjSoaR.png | https://managore.itch.io/m5x7 | Font CC0 (image licence not stated) |
| 42 | m5x7 cover | https://img.itch.zone/aW1hZ2UvNTcwNzgvMjU2MzI2LnBuZw==/original/Lhy9L2.png | https://managore.itch.io/m5x7 | Font CC0 |
| 43 | monogram banner | https://img.itch.zone/aW1nLzYwMzc3MDMucG5n/original/snqNn2.png | https://datagoblin.itch.io/monogram | Font CC0 |
| 44 | monogram "game-ready" | https://img.itch.zone/aW1nLzUzNzg4MjkucG5n/original/0KfYsr.png | https://datagoblin.itch.io/monogram | Font CC0 |
| 45 | monogram "fit for coding" | https://img.itch.zone/aW1nLzUzNzg4MzIucG5n/original/Dunt3C.png | https://datagoblin.itch.io/monogram | Font CC0 |
| 46 | Departure Mono OG image | https://github.com/rektdeckard/departure-mono/raw/main/public/assets/departure-og.png?raw=true | https://github.com/rektdeckard/departure-mono | Font OFL, site MIT |
| 47 | Fusion Pixel 8 px preview | https://github.com/TakWolf/fusion-pixel-font/raw/master/docs/preview-8px.png | https://github.com/TakWolf/fusion-pixel-font | Font OFL-1.1 |
| 48 | Fusion Pixel 10 px preview | https://github.com/TakWolf/fusion-pixel-font/raw/master/docs/preview-10px.png | https://github.com/TakWolf/fusion-pixel-font | Font OFL-1.1 (URL pattern given in notes, not individually fetched) |
| 49 | Fusion Pixel 12 px preview | https://github.com/TakWolf/fusion-pixel-font/raw/master/docs/preview-12px.png | https://github.com/TakWolf/fusion-pixel-font | Font OFL-1.1 (URL pattern given in notes, not individually fetched) |
| 50 | NES.css dialog screenshot | https://user-images.githubusercontent.com/5305599/49061716-da649680-f254-11e8-9a89-d95a7407ec6a.png | https://github.com/nostalgic-css/NES.css | MIT (docs CC) |
| 51 | Tiled editor screenshot | https://www.mapeditor.org/img/screenshot-front.png | https://www.mapeditor.org/ | Not stated (© Thorbjørn Lindeijer and contributors); caption "Tiled Map Editor, mapeditor.org" |
| 52 | Tiled feature: objects | https://www.mapeditor.org/img/feature-objects.png | https://www.mapeditor.org/ | as above |
| 53 | Tiled feature: tiles | https://www.mapeditor.org/img/feature-tiles.png | https://www.mapeditor.org/ | as above |
| 54 | Tiled feature: worlds | https://www.mapeditor.org/img/feature-worlds.png | https://www.mapeditor.org/ | as above |
| 55 | Aseprite sprite-sheet matrix layout | https://www.aseprite.org/docs/sprite-sheet/running-guy-matrix.png | https://www.aseprite.org/docs/sprite-sheet/ | Not stated (Igara Studio docs); URL derived, not confirmed |
| 56 | Aseprite sprite-sheet horizontal layout | https://www.aseprite.org/docs/sprite-sheet/running-guy-horz.png | https://www.aseprite.org/docs/sprite-sheet/ | as above |
| 57 | Aseprite export dialog | https://www.aseprite.org/docs/sprite-sheet/running-guy-export.png | https://www.aseprite.org/docs/sprite-sheet/ | as above |
| 58 | LDtk JS logo | https://ldtk.io/wp-content/uploads/2021/01/js-1024x1024.png | https://ldtk.io/api/ | Not stated (LDtk code MIT) |
| 59 | Inky editor (GIF) | https://github.com/inkle/inky/raw/master/resources/screenshot.gif | https://github.com/inkle/inky | Repo MIT; screenshot assumed © inkle Ltd, credit it |
| 60 | WorkAdventure office map | https://github.com/workadventure/workadventure/raw/master/README-MAP.png | https://github.com/workadventure/workadventure | Not confirmed; credit "WorkAdventure / TheCodingMachine" |

Pages without a captured direct image URL, to screenshot for the deck: the LPC generator (https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/) and an LPC sheet page (https://opengameart.org/content/universal-lpc-sprite-male-01, CC-BY-SA 3.0 / GPL 3.0, credit required); Google Fonts specimens (for example https://fonts.google.com/specimen/Press+Start+2P, fonts OFL); UI kit demos at https://nostalgic-css.github.io/NES.css/ (MIT), http://ronenness.github.io/RPGUI/ (zlib), https://jdan.github.io/98.css (MIT), https://botoxparty.github.io/XP.css/ (MIT), https://khang-nd.github.io/7.css/ (MIT), https://micah5.github.io/PSone.css (MIT), https://nigelotoole.github.io/pixel-borders (MIT) and https://www.8bitcn.com/docs/components (licence not verified); Gather 2.0 at https://www.gather.town/whats-new-2-0 (proprietary, link rather than embed). The 38 Lospec swatch PNGs are listed in Appendix A.
