# Pixel/retro fonts and game-style UI kits for jaime.stream (as of 2026-11-23)

Method note: Google Fonts data comes from each family's METADATA.pb in the google/fonts GitHub repo (raw.githubusercontent.com/google/fonts/main/ofl/<family>/METADATA.pb). Portuguese coverage (ã ç é ê á à õ ó ô ú í Ã Ç É) was checked by downloading each TTF from that repo and reading its cmap with fontTools on 2026-11-23 (own measurement, not a published claim). GitHub/npm status came from the GitHub REST API and `npm view` on the same day; the GitHub API rate limit was hit partway, so some repos were not checked.

## 1. Open-licensed pixel/retro fonts: licence, coverage, sizes, use, source

### Takeaway
Every Google Fonts pixel family checked is OFL and has all the Portuguese accents, so all are safe picks. The ones built for long reading are monospace or terminal faces (VT323, Departure Mono, monogram, Fusion/Ark Pixel); the rest are display faces. Off-Google, the strongest free options are CC0 (m5x7, monogram, Kenney Fonts) or OFL (Departure Mono, Fusion Pixel). Each one is crisp only at font sizes that are a multiple of its own native pixel size.

### Cited Findings

Google Fonts families. Licence, designer, date added and subsets come from METADATA.pb. "PT accents" is my own cmap check: all 13 TTFs downloaded had every Portuguese glyph tested.

| Font | Licence | Designer, added | Subsets | PT accents | Glyphs in cmap | Monospace flag | Category | Source |
|---|---|---|---|---|---|---|---|---|
| Press Start 2P | OFL | CodeMan38, 2012 | latin, latin-ext, cyrillic(-ext), greek | yes | 656 | no (but fixed-width design) | DISPLAY | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/METADATA.pb), [specimen](https://fonts.google.com/specimen/Press+Start+2P) |
| Pixelify Sans | OFL | Stefie Justprince, 2023 | latin, latin-ext, cyrillic | yes | 574 | no | DISPLAY (variable weight) | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/pixelifysans/METADATA.pb), [specimen](https://fonts.google.com/specimen/Pixelify+Sans) |
| Silkscreen | OFL | Jason Kottke, 2022 | latin, latin-ext | yes | 226 | no | DISPLAY, 400 and 700 | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/silkscreen/METADATA.pb), [specimen](https://fonts.google.com/specimen/Silkscreen) |
| VT323 | OFL | Peter Hull, 2011 | latin, latin-ext, vietnamese | yes | 568 | yes | MONOSPACE | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/vt323/METADATA.pb), [specimen](https://fonts.google.com/specimen/VT323) |
| Jersey 10 / 15 / 20 / 25 | OFL | Sarah Cadigan-Fried, 2024 | latin, latin-ext | yes (Jersey 10 checked) | 332 | no | DISPLAY | [Jersey 10 METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/jersey10/METADATA.pb), [specimen](https://fonts.google.com/specimen/Jersey+10) |
| Jacquard 12 (also Jacquarda Bastarda 9/12, 24) | OFL | Sarah Cadigan-Fried, 2024 | latin, latin-ext, math, symbols | yes | 331 | no | DISPLAY (blackletter pixel) | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/jacquard12/METADATA.pb) |
| Micro 5 | OFL | Sarah Cadigan-Fried, 2024 | latin, latin-ext, math, symbols | yes | 331 | no | DISPLAY | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/micro5/METADATA.pb), [specimen](https://fonts.google.com/specimen/Micro+5) |
| Tiny5 | OFL | Stefan Schmidt, 2024 | latin(-ext), cyrillic(-ext), greek(-ext), armenian, vietnamese; has italic | yes | 1940 | no | DISPLAY | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/tiny5/METADATA.pb), [specimen](https://fonts.google.com/specimen/Tiny5) |
| DotGothic16 | OFL | Fontworks Inc., 2020 | latin, latin-ext, cyrillic, japanese | yes | 8231 | no | SANS_SERIF | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/dotgothic16/METADATA.pb), [specimen](https://fonts.google.com/specimen/DotGothic16) |
| Sixtyfour | OFL | Jens Kutílek, 2023 | latin, latin-ext, math, symbols | yes | 470 | yes | MONOSPACE (variable: scanlines/bleed axes) | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/sixtyfour/METADATA.pb), [specimen](https://fonts.google.com/specimen/Sixtyfour) |
| Workbench | OFL | Jens Kutílek, 2023 | latin, math, symbols (no latin-ext) | yes | 217 | yes | MONOSPACE (variable) | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/workbench/METADATA.pb), [specimen](https://fonts.google.com/specimen/Workbench) |
| Handjet | OFL | Rosetta, David Březina, 2020 | latin(-ext), arabic, armenian, cyrillic(-ext), greek, hebrew, vietnamese | yes | 1339 | no | DISPLAY (variable, element shape axes) | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/handjet/METADATA.pb), [specimen](https://fonts.google.com/specimen/Handjet) |
| Bytesized | OFL | Baltdev, 2025 | latin, latin-ext | yes | 347 | yes | SANS_SERIF | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/bytesized/METADATA.pb), [specimen](https://fonts.google.com/specimen/Bytesized) |
| Kode Mono (non-pixel, retro-tech mono, possible code font) | OFL | Isa Ozler, 2023 | latin, latin-ext | not checked | – | mono | MONOSPACE | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/kodemono/METADATA.pb) |
| Share Tech Mono (non-pixel mono) | OFL | Carrois Apostrophe, 2012 | latin only | not checked | – | mono | MONOSPACE | [METADATA](https://raw.githubusercontent.com/google/fonts/main/ofl/sharetechmono/METADATA.pb) |

- Native pixel grid, from my own measurement: coordinates are multiples of a fixed unit, and UPM/unit gives the em size in font pixels. Press Start 2P: unit 125 on UPM 1000, so an 8 px em; crisp at 8/16/24/32 px. Micro 5: 150/1650, so an 11 px em; crisp at 11/22/33. Jacquard 12: 60/1260, so a 21 px em. Jersey 10: 75/1400, about 18.67 px per em with a 10-pixel cap height, so integer-pixel crispness needs about 56 px (3x), and 18.67-px multiples are not round numbers. The variable fonts (Pixelify Sans, Sixtyfour, Workbench, Handjet, Tiny5) and VT323, DotGothic16 and Silkscreen gave no clean unit with this method, so test their sizes visually. — own measurement of TTFs from [google/fonts](https://github.com/google/fonts)
- NES.css says Press Start 2P "supports only English" and recommends other fonts for other languages. My cmap check found ã ç é present in the current Google build, so that README claim looks outdated for Latin. — [NES.css README](https://github.com/nostalgic-css/NES.css)

Non-Google fonts:

- m5x7 (Daniel Linssen / managore): CC0 1.0 ("free to use but attribution appreciated"), name-your-own-price, one m5x7.ttf (33 kB). It has "many accented letters", but the page does not list them, so ã and ç are unverified. Use font sizes that are multiples of 16 (16, 32, 48). Sibling fonts: [m3x6](https://managore.itch.io/m3x6), [m6x11](https://managore.itch.io/m6x11). — [itch.io m5x7](https://managore.itch.io/m5x7)
- monogram (datagoblin), v1.1.0: CC0 1.0 ("free and CC0!"; the author says "The font itself is public domain"). The page lists English, español, русский, português, ελληνικά. Files: monogram.ttf (10 kB), monogram-extended.ttf (57 kB), monogram-extended-italic.ttf, monogram-bitmap.png + .json (usable as a ready-made bitmap atlas), PICO-8 .p8. Fixed 5-pixel width. No official size advice; one Godot user uses size 28. — [itch.io monogram](https://datagoblin.itch.io/monogram)
- Departure Mono (Helena Zhang): font under SIL OFL; the site and repo code are MIT. "For pixel-perfect results, set the font size to increments of 11px." Download from GitHub releases. Repo active (last push 2026-09-13, about 3.7k stars). — [GitHub rektdeckard/departure-mono](https://github.com/rektdeckard/departure-mono), [departuremono.com](https://departuremono.com/)
- Fusion Pixel Font (TakWolf): OFL-1.1 for the font, MIT for the build program. 8, 10 and 12 px sizes in monospaced and proportional widths, pan-Latin with a "latin" variant. It is "a temporary transitional project" based on Ark Pixel Font's 10/12 px glyphs and metrics, with gaps filled from other fonts. Repo pushed 2026-11-23. — [GitHub TakWolf/fusion-pixel-font](https://github.com/TakWolf/fusion-pixel-font); repo metadata via GitHub API
- Ark Pixel Font (TakWolf): repo licence reported as MIT by the GitHub API (that is probably the build program; see Gaps), about 5k stars, pushed 2026-11-23. Site: http://ark-pixel-font.takwolf.com/ — [GitHub TakWolf/ark-pixel-font](https://github.com/TakWolf/ark-pixel-font)
- Kenney Fonts: CC0, "Files: 11×". The page lists no names or formats. — [kenney.nl/assets/kenney-fonts](https://kenney.nl/assets/kenney-fonts)

### Inferences
- Titles: Press Start 2P (8 px grid, very recognisable, wide), Jersey 10/15/20/25 (sporty, condensed), Silkscreen (small caps-like labels), Pixelify Sans (friendlier, variable weight), Jacquard (medieval/blackletter flavour). Tiny5 and Micro 5 suit small HUD labels.
- Dialogue and chat (long reading): monogram, m5x7 and Departure Mono are the typical indie-game "reading" pixel fonts. VT323 is a readable terminal face. Fusion Pixel 12 px proportional is the most complete Unicode option (useful if chat users type emoji-adjacent symbols or non-Latin text).
- Code (Strudel editor): Departure Mono (OFL, 11 px multiples), VT323, Sixtyfour/Workbench (more stylised), or non-pixel Kode Mono / Share Tech Mono as a fallback for dense code.
- The easiest to procure for a Nuxt site are the Google families: one `@nuxt/fonts` or Google Fonts CSS entry, and self-hosting is allowed under OFL. The itch.io CC0 fonts need a manual download into `public/fonts/`.

### Gaps
- m6x11 and m3x6 licences and glyph coverage were not fetched; assume they match m5x7 only after checking their pages.
- m5x7 Portuguese accents not verified (page says only "many accented letters"); check the TTF cmap before committing.
- Not researched for lack of tool budget: Pixel Operator (Jayvee Enaguas) licence and URL, GNU Unifont licence (believed GPL-2+ with font-embedding exception, plus OFL for recent versions; unverified), and Ark Pixel's font licence as distinct from its build-code licence (Fusion's README says OFL-1.1 for the font, and Ark is likely the same; unverified).
- The names and formats of the 11 Kenney fonts are not shown on the page.
- No release/version numbers fetched for Departure Mono or Fusion Pixel (releases section not rendered).

## 2. Pairings: pixel display font + readable body font

### Takeaway
Pixel fonts are generally treated as display faces. The common practice is a pixel font for titles, labels and short UI strings, plus either a "reading" pixel font with generous size and contrast or a plain text font for long passages, ideally with a user option.

### Cited Findings
- A pixel font is "a very visually noisy thing that's not designed for long reads"; designers distinguish display fonts (titles) from text fonts (body), and "a pixel font is absolutely a display font". (Community opinion, not a study.) — [itch.io post](https://itch.io/post/11221387)
- Font sizes in multiples of 16 kept pixel text clean, and most pixel fonts struggle at very small sizes. — [itch.io community thread](https://itch.io/post/11220634)
- A dark semi-transparent backing rectangle or a dark outline greatly improves legibility over busy backgrounds. — [itch.io post](https://itch.io/post/10930750); outlines are "a really cheap solution" that doesn't increase glyph width — [cxong, Tips for legible pixel fonts](https://cxong.github.io/2019/09/tips-for-legible-pixel-fonts)
- Proportional spacing helps wide letters (W, M); monospace at tiny sizes makes M and N hard to tell apart. Grey intermediate pixels can hint at curves. — [cxong](https://cxong.github.io/2019/09/tips-for-legible-pixel-fonts)
- Xbox Accessibility Guideline 101: let players configure text display, and measure text size by body height from lowest descender to highest ascender. — [Xbox XAG 101](https://learn.microsoft.com/da-dk/gaming/accessibility/xbox-accessibility-guidelines/101)
- Small text is a very common complaint among players with vision impairments. — [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/?p=3285)

### Inferences
Pairings that should work (my synthesis, not tested):
- A: Press Start 2P (titles, 16/24/32 px) + monogram or m5x7 (dialogue, chat at 32 px) + Departure Mono (code, 22 px). All pixel, coherent retro look; chat readability depends on the large size.
- B: Jersey 15/20 (titles) + Pixelify Sans (dialogue) + a plain humanist sans (e.g. Nuxt UI's default Inter) for chat history and docs + Departure Mono (code). Best for long reading.
- C, all-Google option for zero manual hosting: Silkscreen or Press Start 2P (labels) + VT323 (dialogue, chat) + VT323 or Kode Mono (code).
- Offer a "readable text" toggle that swaps the body font to a non-pixel family, in line with the XAG advice above.

### Gaps
- No measured readability study of pixel fonts for long-form web reading was found; the advice is community and accessibility-guideline based.
- No named case studies of successful pixel-styled web apps and their font choices were collected.

## 3. CSS UI kits that give a web page a game look

### Takeaway
NES.css is the best-known and most "game" looking kit, but it has been dormant since 2022–2024. RPGUI fits fantasy RPGs but is old and opinionated. The Windows-era kits (98.css, XP.css, 7.css) are maintained but give an OS look, not a game look. For a Tailwind/Nuxt UI app, the lowest-friction path is the pixel-borders mixin or your own Kenney 9-slice `border-image` classes. 8bitcn/ui is React/shadcn-only, but works as a design reference.

### Cited Findings

| Kit | Licence | Latest npm version / date | Repo activity | Notes | Source |
|---|---|---|---|---|---|
| NES.css | MIT (code); docs CC | nes.css 2.3.0, npm metadata modified 2022-05-10 | last push 2024-01-17, about 21.9k stars, not archived | CSS-only, "doesn't depend on any JavaScript"; components only, no layout; default font Press Start 2P; tested on latest Chrome, Firefox, Safari | [GitHub](https://github.com/nostalgic-css/NES.css), [demo](https://nostalgic-css.github.io/NES.css/), npm view |
| RPGUI | zlib ("free for use in any purpose"); GitHub reports NOASSERTION | rpgui 1.0.3, 2022-06-26 | last push 2023-10-08, about 960 stars | fantasy RPG frames, buttons, sliders; includes JS | [GitHub RonenNess/RPGUI](https://github.com/RonenNess/RPGUI), [demo](http://ronenness.github.io/RPGUI/) |
| 98.css | MIT | 0.1.21, 2025-04-28 | last push 2025-09-07, about 11.6k stars | Windows 98 look | [GitHub jdan/98.css](https://github.com/jdan/98.css), [demo](https://jdan.github.io/98.css) |
| XP.css | MIT | 0.2.6, 2022-10-25 | last push 2025-03-08, about 3.2k stars | Windows XP look | [GitHub botoxparty/XP.css](https://github.com/botoxparty/XP.css) |
| 7.css | MIT | 0.21.1, 2025-07-27 | last push 2026-09-30, about 2.5k stars | Windows 7 look | [GitHub khang-nd/7.css](https://github.com/khang-nd/7.css) |
| PSone.css | MIT | not on npm; CDN via jsDelivr gh path (98mprice fork) | last push April 2023, about 650 stars (per directory listing) | PS1-style, "inspired by NES.css" | [GitHub micah5/psone.css](https://github.com/micah5/psone.css), [awesome.ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fmicah5%2Fpsone.css) |
| pixel-borders (Nigel O'Toole) | MIT | 2.0.0, npm metadata modified 2026-04-23 | repo not checked (API rate limit) | SCSS mixin `@include pixel-borders(...)` with corner size, border size, colour; "inspired by NES.css". A fork (@girgir/pixel-borders-modern) says the original "has not been updated for several years", which conflicts with the 2026 npm metadata | [demo](https://nigelotoole.github.io/pixel-borders), [cssscript](https://www.cssscript.com/nes-pixel-borders/), [pkgstats fork](https://www.pkgstats.com/pkg:@girgir/pixel-borders-modern) |
| BOOTSTRA.386 | Apache-2.0 | – | last push 2026-11-04, about 6.9k stars | DOS/text-mode Bootstrap theme | [GitHub kristopolous/BOOTSTRA.386](https://github.com/kristopolous/BOOTSTRA.386) |
| pixel-retroui | BSD-3-Clause | 2.1.0, 2025-04-07 | not checked | React components | npm view pixel-retroui |
| 8bitcn/ui (TheOrcDev) | open source (licence not verified) | installed via shadcn CLI registry, e.g. `npx shadcn@latest add https://8bitcn.com/r/progress.json` | not checked | retro React components on shadcn/ui, about 100+ components incl. game blocks | [8bitcn docs](https://www.8bitcn.com/docs/components), [deepwiki](https://deepwiki.com/TheOrcDev/8bitcn-ui) |
| @hackernoon/pixel-icon-library | MIT | 1.1.0, 2026-04-13 | – | pixel icon set (complement to any kit) | npm view |

Kenney assets for 9-slice:
- Pixel UI Pack: CC0, 750 files, v1.0 (2015); tags include panel and button. Preview: https://kenney.nl/media/pages/assets/pixel-ui-pack/0ac499be0d-1677661504/preview.png — [kenney.nl Pixel UI Pack](https://kenney.nl/assets/pixel-ui-pack)

### Inferences
- With Tailwind 4 and Nuxt UI 4, a global kit like NES.css or RPGUI styles bare elements and its own classes (`nes-btn`, `rpgui-container`). It won't fight Tailwind utilities, but it may clash with Nuxt UI's preflight and component styles. Safer: import only the kit's container/dialog CSS into a scoped layer (`@layer components`), or reimplement the 2–3 looks needed (pixel border, inset panel, button press) as Tailwind component classes or Nuxt UI `ui` theme overrides (`app.config.ts`).
- A Kenney 9-slice PNG used through CSS `border-image` with `image-rendering: pixelated` gives the same frame in DOM UI and in PixiJS (`NineSliceSprite`), keeping the site and the game visually identical.
- Since 8bitcn/ui is React, use it as a visual reference for porting styles into Nuxt UI themes, not as a dependency.

### Gaps
- Bundle sizes of the CSS kits were not measured.
- RPGUI's exact LICENSE file was not retrieved (README says zlib); 8bitcn/ui's licence was not verified.
- Kenney "UI Pack" and "UI Pack RPG Expansion" pages were not fetched (licences presumed CC0 like other Kenney assets, unverified).
- Pixel-UI kits named in the brief ("Pixel-UI") could not be matched to a specific maintained project.

## 4. Game dialogue box conventions and free panel assets

### Takeaway
The standard anatomy is a bottom-anchored box with four parts: name plate, portrait, body text, and an advance (click-to-continue) indicator. Text is revealed progressively, at a user-adjustable speed, and choices appear as a list of buttons.

### Cited Findings
- Four core parts: name, portrait, text body, advance indicator. Boxes usually sit at the bottom of the screen, a convention from console RPGs and visual novels. — [abratabia, dialogue UI](https://www.abratabia.com/game-ui-design/dialogue-ui.php)
- Name plates add redundancy and identify characters the player hasn't met. Portraits of about 64–128 px sit to the left of the text. Commercial VNs give a character about 8–30 expression variants. — [abratabia](https://www.abratabia.com/game-ui-design/dialogue-ui.php); [gamedesignskills, visual novel](https://gamedesignskills.com/game-design/visual-novel/)
- An ideal UI "never draws attention to itself"; leave about a third of the box as breathing room. — [Fuwanovel, UI design anatomy of VNs](https://forums.fuwanovel.moe/blogs/entry/4226-ui-design-%E2%80%93-an-anatomy-of-visual-novels)
- Ren'Py: `ctc` is the click-to-continue indicator shown after text finishes. `ctc_position` can be "nestled" (right after the last character) or "fixed" (own screen position). The name is styled through `namebox_` / `who_` styles. A Character linked to an image tag automatically shows a "side image" (portrait) when speaking. Ren'Py also notes text speed is a user setting. — [Ren'Py dialogue docs](https://www.renpy.org/doc/html/dialogue.html)
- Free panel art: Kenney Pixel UI Pack (CC0) above; Kenney Fonts (CC0) — [kenney.nl](https://kenney.nl/assets/kenney-fonts)
- NES.css offers a ready-made speech-balloon/dialog look (README screenshot): https://user-images.githubusercontent.com/5305599/49061716-da649680-f254-11e8-9a89-d95a7407ec6a.png — [NES.css](https://github.com/nostalgic-css/NES.css)

### Inferences
- For jaime.stream: bottom card with portrait left (jah's crimson-mane chibi expressions), name plate tab on the top edge, typewriter reveal with click/space to skip-then-advance, a blinking nestled indicator (▼), and choices as 2–4 stacked buttons. Mirror the DOM version in the PixiJS canvas only if dialogue must render inside the canvas; a DOM overlay is easier for accessibility and text selection.
- Respect `prefers-reduced-motion` by showing the text instantly (an accessibility inference, not sourced).

### Gaps
- No authoritative source found on typewriter timing (characters per second) or skip conventions beyond Ren'Py's user text-speed setting.
- Kenney's RPG UI expansion and other free 9-slice packs (itch.io) not catalogued.

## 5. Rendering pixel fonts crisply in the browser and in PixiJS

### Takeaway
In the browser, crispness comes from using exact multiples of the font's native pixel size and integer CSS scaling. Font-smoothing properties are non-standard and macOS-only. In PixiJS v8, use BitmapText from a pre-generated atlas (or `BitmapFont.install` with `textureStyle: { scaleMode: 'nearest' }`) and keep positions and scale integral.

### Cited Findings
- `font-smooth` is non-standard. `-webkit-font-smoothing` (`none`, `antialiased`, `subpixel-antialiased`) and `-moz-osx-font-smoothing` "only work on macOS". — [MDN font-smooth](https://developer.mozilla.org/en-US/docs/Web/CSS/font-smooth)
- Size multiples published by authors: m5x7 in multiples of 16 px ([itch.io](https://managore.itch.io/m5x7)); Departure Mono in increments of 11 px ([GitHub](https://github.com/rektdeckard/departure-mono)); Press Start 2P on an 8 px grid and Micro 5 on an 11 px em (own measurement, see section 1).
- PixiJS v8 (docs reference v8.23.0): BitmapText "draws characters from a pre-generated texture atlas", which makes updates cheap and lets many instances share one atlas. Load a `.fnt` with `await Assets.load('fonts/MyFont.fnt')`, then `new BitmapText({ text, style: { fontFamily: 'MyFont', fontSize: 32 } })`. Resolution is fixed by the BitmapFont at creation and can't be changed on the text afterwards. — [PixiJS BitmapText guide](https://pixijs.com/8.x/guides/components/scene-objects/text/bitmap)
- `BitmapFont.install({ name, style: { fontFamily, fontSize, fill, stroke }, chars: [['a','z'],['A','Z'],['0','9']], resolution: 2, padding: 4, textureStyle: { scaleMode: 'nearest' } })` generates and caches a dynamic bitmap font from a loaded web font. — [PixiJS BitmapFont API v8.23.0](https://pixijs.download/v8.23.0/docs/text.BitmapFont.html)
- monogram ships a ready bitmap atlas (monogram-bitmap.png + .json), and a commenter recommends integer scaling when importing it as an image font. — [itch.io monogram](https://datagoblin.itch.io/monogram)

### Inferences
- Browser: set `font-size` to an exact native multiple, avoid fractional `rem` sizes and transforms, set `line-height` in whole pixels, and use `image-rendering: pixelated` for any 9-slice or sprite art. Accept slight antialiasing on Windows; outline-based pixel TTFs render sharply when the size lands on the grid.
- PixiJS: for in-canvas text, install a BitmapFont from the same web font at its native size (e.g. 16 px for m5x7 or monogram; include Portuguese chars in `chars`, e.g. adding ranges for 'À'–'ÿ'), use `scaleMode: 'nearest'`, then scale the whole stage by an integer factor and enable `roundPixels`, rather than asking for large font sizes. Use plain `Text` (canvas-rendered) only for rarely changing strings.

### Gaps
- `BitmapFontInstallOptions` details (e.g. `skipKerning`) and PixiJS's own pixel-art guidance (`roundPixels`, `TextureStyle.defaultOptions.scaleMode`) were not fetched; verify in the PixiJS v8 docs before implementing.
- No source fetched on the `image-rendering: pixelated` + `border-image` combination; it is standard CSS but untested here.

## Image URLs for presentation captions

| Image | Direct URL | Source page | Licence of subject |
|---|---|---|---|
| m5x7 specimen | http://i.imgur.com/UwjSoaR.png | https://managore.itch.io/m5x7 | font CC0 (image licence not stated) |
| m5x7 cover | https://img.itch.zone/aW1hZ2UvNTcwNzgvMjU2MzI2LnBuZw==/original/Lhy9L2.png | https://managore.itch.io/m5x7 | font CC0 |
| monogram banner | https://img.itch.zone/aW1nLzYwMzc3MDMucG5n/original/snqNn2.png | https://datagoblin.itch.io/monogram | font CC0 |
| monogram "game-ready" | https://img.itch.zone/aW1nLzUzNzg4MjkucG5n/original/0KfYsr.png | same | font CC0 |
| monogram "fit for coding" | https://img.itch.zone/aW1nLzUzNzg4MzIucG5n/original/Dunt3C.png | same | font CC0 |
| Departure Mono OG image | https://github.com/rektdeckard/departure-mono/raw/main/public/assets/departure-og.png?raw=true | https://github.com/rektdeckard/departure-mono | font OFL, site MIT |
| Fusion Pixel 8/10/12 px previews | https://github.com/TakWolf/fusion-pixel-font/raw/master/docs/preview-8px.png (also -10px, -12px) | https://github.com/TakWolf/fusion-pixel-font | font OFL-1.1 |
| Kenney Fonts preview | https://kenney.nl/media/pages/assets/kenney-fonts/703183582c-1677661704/preview.png | https://kenney.nl/assets/kenney-fonts | CC0 |
| Kenney Pixel UI Pack preview | https://kenney.nl/media/pages/assets/pixel-ui-pack/0ac499be0d-1677661504/preview.png | https://kenney.nl/assets/pixel-ui-pack | CC0 |
| NES.css screenshot | https://user-images.githubusercontent.com/5305599/49061716-da649680-f254-11e8-9a89-d95a7407ec6a.png | https://github.com/nostalgic-css/NES.css | MIT (docs CC) |
| Google Fonts specimens | specimen pages (no stable direct image URL fetched), e.g. https://fonts.google.com/specimen/Press+Start+2P | fonts.google.com | fonts OFL |
| Live demos to screenshot | https://nostalgic-css.github.io/NES.css/, http://ronenness.github.io/RPGUI/, https://jdan.github.io/98.css, https://botoxparty.github.io/XP.css/, https://khang-nd.github.io/7.css/, https://micah5.github.io/PSone.css, https://nigelotoole.github.io/pixel-borders, https://www.8bitcn.com/docs/components | as listed | MIT / zlib / Apache-2.0 per section 3 |
