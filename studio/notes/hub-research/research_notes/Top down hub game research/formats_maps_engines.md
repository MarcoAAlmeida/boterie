# Formats, map editors, engines and tap-to-move for a top-down hub (PixiJS v8 vs Phaser), November 2026

Method note: versions and release dates come from the npm registry (`registry.npmjs.org/<pkg>`, `time` field) and the GitHub REST API (`api.github.com/repos/<repo>` and `/releases`), queried on 2026-11-23. Items marked "unverified" come from prior knowledge and were not confirmed by a source in this session. They are listed under Gaps, not presented as findings.

## 1. Sprite sheet conventions and loaders (LPC, RPG Maker MV/MZ, Aseprite, TexturePacker, PixiJS v8 JSON)

### Takeaway
PixiJS v8 and Phaser both read the TexturePacker-style "JSON hash/array" atlas, and the team's packer already writes that. LPC (64x64 frames, generator-exported) and RPG Maker (48x48, 3 frames x 4 directions) are fixed grid layouts. You can slice either with a few lines of code or convert it into the PixiJS JSON `animations` map, so no special loader is needed. Aseprite's JSON has `frameTags`. Phaser has a dedicated Aseprite loader. PixiJS v8 needs a small conversion from `frameTags` to `animations`, because the PixiJS docs page could not be fetched to confirm native support.

### Cited Findings
- LPC: the original LPC sheets covered spellcast, slash, thrust, walk, shoot and hurt for male and female adult bases, in a standard 64x64 frame format. Some weapon and tool animations use 128 px frames (slash, thrust, walk, tool) or 192 px frames (oversize slash, thrust, whip). — [Universal LPC Spritesheet Character Generator README](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)
- LPC Expanded adds run, bow, climb and jump, and many assets are not yet drawn for them. — [Universal LPC generator README](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)
- Separate OpenGameArt packs add idle, run, jump, sit and combat animations to LPC bases. — [Expanded Universal LPC Spritesheet: Idle, Run, Jump, LPC Revised Combat](https://opengameart.org/content/expanded-universal-lpc-spritesheet-idle-run-jump-lpc-revised-combat-and-assets); [LPC Expanded sit, run, jump, more](https://opengameart.org/content/lpc-expanded-sit-run-jump-more)
- In an LPC sheet the walk row has 9 frames: one standing frame, then an 8-frame walk. This comes from a forum comment, not official documentation. — [OpenGameArt comment](https://opengameart.org/comment/73874)
- LPC licences are mixed per asset (CC0, CC-BY-SA, CC-BY, OGA-BY, GPL). Credit is required for everything except CC0. The generator exports a licence sheet, and the repo ships `CREDITS.csv`. CC-BY-SA requires derivatives under CC-BY-SA 4.0 or later and forbids DRM. GPL assets require GPL 3.0 or later. The repo itself is labelled GPL-3.0 (GitHub API). Repo activity: 2,041 stars, last push 2026-11-20. — [LPC generator README](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator); GitHub API
- RPG Maker MZ (official help): a character image is normally 48x48 px, with 4 directions and 3 patterns each, so 12 patterns in a fixed order. The size can be changed. — [RPG Maker MZ Help, asset standards](https://rpgmakerofficial.com/product/MZ_help-en/01_11_01.html); MV equivalent: [RPG Maker MV Asset Standards](https://rpgmakerofficial.com/product/MV_Help/page/01_11_01.html)
- A `$` filename prefix marks a sheet holding a single character, cut into 4 rows x 3 columns. A `!` prefix removes the default vertical offset, which suits objects like doors. This comes from a community modding guide written for MV. — [OMORI modding wiki, RPG Maker sprite sheet formats](https://omori-modding.gitbook.io/wiki/rpgmaker/common-notetags-and-filename/rpg-maker-sprite-sheet-formats)
- Aseprite: File > Export Sprite Sheet can export all visible layers or one layer, and can select frames by tag. Import takes an offset, sprite size and padding. The docs page does not describe the JSON hash/array formats or `frameTags`. — [Aseprite docs, Sprite Sheet](https://www.aseprite.org/docs/sprite-sheet/)
- Aseprite is actively released: v1.3.18.6 on 2026-09-22 (GitHub API, aseprite/aseprite, 41k stars). The licence is reported as none or custom, because Aseprite is source-available but not OSI-licensed. — GitHub API `repos/aseprite/aseprite`
- Phaser's loader supports `load.atlas` (texture plus atlas JSON), `load.multiatlas`, `load.spritesheet` (`frameWidth`/`frameHeight` grid), `load.tilemapTiledJSON` and `load.tilemapCSV`. The loader concept page does not mention Aseprite or LDtk. — [Phaser docs, Loader](https://docs.phaser.io/phaser/concepts/loader)
- Phaser's `load.spritesheet` grid slicing fits LPC (64x64) and RPG Maker (48x48) sheets directly, with frame indices row by row. — [Phaser docs, Loader](https://docs.phaser.io/phaser/concepts/loader) (inference on fit; the grid API is cited)
- PixiJS: `@pixi/tilemap` examples load a spritesheet through `Assets` and use its frame names (`tilemap.tile('grass.png', 0, 0)`), which confirms the Pixi atlas JSON flow is the standard input. — [pixijs/tilemap README](https://github.com/pixijs/tilemap)
- PixiJS v8 is current: `pixi.js@8.23.0` was released 2026-11-11, and a dev build appeared 2026-11-20 (MIT). — [npm pixi.js](https://www.npmjs.com/package/pixi.js)

### Inferences
- Keep the team's packer output (PixiJS JSON with `animations`) as the single runtime format. Convert LPC or RPG Maker grids and Aseprite `frameTags` into it at build time. Phaser would also read the same JSON-hash atlas with `load.atlas`, so it does not lock the engine choice.
- For a chibi lion drawn in-house, an RPG Maker-style 3x4 layout (idle frame in the middle, down/left/right/up) is the cheapest 4-direction walk to produce. LPC's 9-frame walk looks smoother but costs about 3x more frames per direction.
- LPC art carries licence obligations: credits, and CC-BY-SA or GPL share-alike for derivatives. Use the layout convention as a template for your own art rather than mixing LPC assets into jah's identity.

### Gaps
- Exact LPC row order and sheet size were not confirmed by a source in this session. Unverified recollection: 13 columns x 21 rows of 64 px (832x1344); each 4-row block is ordered up, left, down, right; the blocks are spellcast (7 frames), thrust (8), walk (9), slash (6) and shoot (13), with hurt as one row of 6 frames facing down. Check against the generator's export or `sheet_definitions` before relying on it.
- RPG Maker row order (unverified: down, left, right, up) and the 8-characters-per-sheet layout (4x2 blocks, 576x384 px at 48 px) are standard but were not confirmed from the official page text in this session.
- Aseprite JSON details were not fetched: hash vs array (`--format json-hash`/`json-array`) and the `meta.frameTags` entries with `name`/`from`/`to`/`direction`. Unverified.
- The PixiJS v8 spritesheet guide URL returned 404 at both tried paths. Unverified recollection: `frames` (hash or array), `meta` with `image`/`scale`, an optional `animations: { name: [frameNames] }` read into `Spritesheet.animations`, and `meta.related_multi_packs`. Whether v8 reads Aseprite `frameTags` natively was not confirmed; it most likely does not.
- Phaser `load.aseprite` and `anims.createFromAseprite` exist in Phaser 3.50+ (unverified; not on the loader concept page fetched).
- TexturePacker's current version and pricing were not researched.

## 2. Map editors (Tiled vs LDtk) and loaders for PixiJS v8 and Phaser

### Takeaway
Tiled is actively released: 1.12 came out in March 2026, 1.12.2 in May 2026, and commits are daily. It has a current, full-featured PixiJS v8 runtime (`pixi-tiledmap` 2.11.1, released 2026-11-20) and built-in Phaser support. LDtk is still maintained in the repo, but its last tagged release is v1.5.3 from January 2024. It has no maintained PixiJS or Phaser loader: only a generic JS/TS parser (`ldtk-ts`) or the QuickType-generated types. Recommendation for this stack: Tiled.

### Cited Findings
- Tiled releases: 1.12 on 2026-03-13 (oblique orientation; scripting API access to custom property types), 1.12.1 on 2026-03-25 (macOS fix), 1.12.2 on 2026-05-27 (list-typed property fixes). Monthly development updates were posted for June and July 2026. — [Tiled 1.12 Released](https://www.mapeditor.org/2026/03/13/tiled-1-12-released.html); [Tiled 1.12.2 Released](https://mapeditor.org/2026/05/27/tiled-1-12-2-released.html); [Open Collective update July 2026](https://opencollective.com/tiled/updates/tiled-development-update-july-2026)
- GitHub API: mapeditor/tiled has 13.1k stars, last push 2026-11-23, latest release v1.12.2 (2026-05-27). The licence field reads NOASSERTION because the repo mixes licences. — GitHub API `repos/mapeditor/tiled`
- Tiled features: object layers, tile layers, large worlds, rule-based automapping, JavaScript extensions, project workflows. Exports to JSON, Lua, GameMaker, Defold, tBIN and more. "Free and open source." — [mapeditor.org](https://www.mapeditor.org/)
- LDtk: deepnight/ldtk is MIT (GitHub API), with 5.0k stars and a last push on 2026-11-15. The latest GitHub release is still v1.5.3 (2024-01-15). — GitHub API `repos/deepnight/ldtk`; [Releases page](https://github.com/deepnight/ldtk/releases)
- LDtk 1.5 (January 2024) added a new logo and automatic auto-layer rule sizes. No release notes were found for 2025 or 2026. — [GameFromScratch, LDtk 1.5 Released](https://gamefromscratch.com/ldtk-1-5-released/); [Softpedia changelog](https://www.softpedia.com/progChangelog/LEd-Changelog-263717.html)
- LDtk JSON: one `.ldtk` file holds a `__header`, `iid`, `jsonVersion`, `worldLayout`, `defs` (layers, entities and fields, tilesets, enums) and `levels` (layer instances and entity instances). The "Separate level files" option moves layer content out of the project file. — [LDtk docs, JSON overview](https://ldtk.io/docs/game-dev/json-overview/)
- LDtk official loader list: for JS/TS there are `ldtk-ts` (jprochazk) and a QuickType-generated `LdtkJson.js`. No Phaser, PixiJS or Excalibur loader is listed. Other entries: Haxe (official), Godot, Unity, MonoGame, Bevy, LÖVE, Go and others. LDtk can also export Tiled TMX. — [LDtk API and loaders](https://ldtk.io/api/)
- npm `ldtk` 0.8.7 was last published 2021-01-28, so it is stale. No `pixi-ldtk` or `phaser-ldtk` package exists on npm. — npm registry
- `@pixi/tilemap` v5.x targets PixiJS v8 (v4 targets v7). The latest version is 5.0.2 (2025-07-14), MIT. `CompositeTilemap` stacks `Tilemap`s to get around the per-tilemap texture limit. The README states a limit of 16k tiles per tilemap, lifted with `settings.use32bitIndex = true`. The `TEXTURES_PER_TILEMAP`/`TEXTILE_UNITS` settings are "temporarily disabled". There is no Tiled parser, and demos exist for WebGL and WebGPU. — [pixijs/tilemap README](https://github.com/pixijs/tilemap); [npm @pixi/tilemap](https://www.npmjs.com/package/@pixi/tilemap)
- `pixi-tiledmap` (riebel/pixi-tiledmap) 2.11.1 was released 2026-11-20, MIT, with peer dependency `pixi.js >=8.10.0`. Features:
  - Formats: TMJ and TMX; external TSJ/TSX tilesets and templates; gzip/zlib (not zstd); infinite chunked maps.
  - Layers and orientations: tile, image, object and group layers; orthogonal, isometric, staggered, hex and oblique.
  - Tiles: animated tiles; image-collection tilesets.
  - Rendering: its own Mesh-based batching, with no dependency on `@pixi/tilemap`; layers are render groups.
  - API: runtime `setTile`/`clearTile`; an `Assets` loader extension (`extensions.add(tiledMapLoader)`, then `Assets.load('map.tmj')`); nearest-neighbour textures by default.

  Limits: Wang sets and terrains are parsed but not rendered; each named object label creates one Text texture; a cached container is shared per URL. — [riebel/pixi-tiledmap](https://github.com/riebel/pixi-tiledmap); npm registry
- Phaser loads Tiled JSON natively (`load.tilemapTiledJSON`) and also CSV maps. — [Phaser docs, Loader](https://docs.phaser.io/phaser/concepts/loader)
- Phaser 4 adds `TilemapGPULayer`, which renders a whole layer as one quad, supports up to 4096x4096 tiles and avoids seams. Orthographic maps only, according to the RC6 notes. — [Phaser 4.2.1 README](https://unpkg.com/phaser@4.2.1/README.md); [Phaser v4 RC6 news](https://phaser.io/news/2025/12/phaser-v4-release-candidate-6-is-out)
- Excalibur shipped official `@excaliburjs/plugin-tiled` 1.0.0 and `@excaliburjs/plugin-ldtk` 1.0.0, both on 2026-11-08. — npm registry

### Inferences
- For PixiJS v8, `pixi-tiledmap` is the shortest path from Tiled to the screen, with object layers usable for doors, NPC spawns and collision rectangles. `@pixi/tilemap` is only needed if you write your own loader. A hub map (for example 64x48 tiles = 3,072 tiles per layer) is far below the 16k limit.
- LDtk's auto-layers and typed entities are nicer to edit, but its stalled release cadence (no tag since January 2024) and the absence of any Pixi or Phaser loader mean you would write and maintain the glue yourself. LDtk's built-in Tiled TMX export is a possible bridge, but it would be a second conversion step.
- Excalibur is the only engine found with official loaders for both Tiled and LDtk (both 1.0.0, November 2026).

### Gaps
- Tiled licence details (unverified: editor GPL-2.0, libtiled and tmxviewer BSD-2-Clause; exported maps belong to the user) were not confirmed from doc.mapeditor.org in this session.
- LDtk's maintenance status in 2026: commits continue (push 2026-11-15) but there has been no release. Whether a 1.6 or 2.0 is planned was not found.
- No community Phaser LDtk plugin was found in the searches done here. A dedicated search on GitHub could find small projects.
- `@pixi/tilemap` README does not state its per-tilemap texture count.

## 3. Engine choice: PixiJS v8 vs Phaser 3/4 (and others) for a top-down hub in Nuxt

### Takeaway
Phaser 4 is stable: 4.0.0 shipped 2026-04-10, and the latest is 4.2.1 (2026-07-09). It bundles what a hub needs: Tiled tilemaps, camera follow and bounds, Arcade physics, scenes and input. The cost is about 313–345 KB gzipped, plus its own scene and game structure. PixiJS v8 is a renderer, about 8.23 at the moment. The team already has a fixed-step loop, a packer and a Pixi codebase. Adding `pixi-tiledmap` + `pixi-viewport` + a small A*/collision layer covers the hub at a smaller size and with continuity. Recommendation: stay on PixiJS v8 unless physics-heavy features are planned.

### Cited Findings
- PixiJS: `pixi.js@8.23.0`, released 2026-11-11, MIT. Active dev builds (8.23.0-dev, 2026-11-20). — npm registry
- Phaser: `phaser@4.2.1` is the npm `latest` (2026-07-09). The beta tag points to 4.0.0-rc.7 (2026-03-25). 4.0.0 was released 2026-04-10 according to the v4.0.0 changelog. MIT, 40.8k stars, last push 2026-08-21, v4.2.0 on 2026-06-19. — npm registry; GitHub API; [CHANGELOG v4.0.0](https://raw.githubusercontent.com/phaserjs/phaser/HEAD/changelog/v4/4.0/CHANGELOG-v4.0.0.md)
- Phaser 4 is described as "a major release built on a brand-new WebGL renderer", with a v3-to-v4 migration guide. It has built-in Arcade and Matter.js physics. TypeScript definitions ship in `types/` and are wired in `package.json`. `create-phaser-game` offers official templates (Vite and others, JS or TS), including Vue. Build sizes:
  - `phaser.min.js`: 1.29 MB raw / 345 KB gzipped
  - `phaser-arcade.min.js`: 1.18 MB / 313 KB gzipped

  — [Phaser 4.2.1 README](https://unpkg.com/phaser@4.2.1/README.md)
- Phaser's full build can be reduced by customising the build to exclude features. — [Phaser repo](https://github.com/phaserjs/phaser)
- pixi-viewport 7.0.3 (2026-11-14) targets PixiJS v8 (tested with 8.22) and is MIT.
  - Features: drag with deceleration, pinch-zoom, wheel zoom, clamp, bounce, `follow`, snap, snap-zoom, `edgeScroll`.
  - Setup: input requires `new Viewport({ events: app.renderer.events })`.
  - v7 brought breaking changes to plugin order and `clamp()`.

  — [pixijs-userland/pixi-viewport](https://github.com/pixijs-userland/pixi-viewport); npm registry
- Excalibur 1.0.0 (2026-11-08), then 1.0.1 (2026-11-13). BSD-2-Clause, TypeScript-first, with official Tiled and LDtk plugins at 1.0.0. — npm registry; GitHub API `repos/excaliburjs/Excalibur`
- melonJS 20.17.0 (2026-11-21), MIT, 6.5k stars, very frequent releases (20.16.0 on 2026-11-17). — npm registry; GitHub API
- KAPLAY (the Kaboom successor): the stable line is `kaplay@3001.0.19` (2025-06-15). v4000 has been in alpha since at least March 2026 (alpha.27.1, 2026-05-12). The original `kaboom` package was last published 2023-11-13. — npm registry; GitHub API `repos/kaplayjs/kaplay`
- `@pixi/sound` 6.0.3 was released 2026-11-23, in case Pixi-side audio is wanted besides Strudel. — npm registry

### Inferences
- Pixi wins for this team on continuity: the existing loop, packer, Strudel integration and v8 skills carry over. It also has a smaller bundle and fits naturally into a Nuxt client-only component that mounts a canvas.
- Phaser wins for a quick feature-complete hub with no extra plumbing: Tiled loading, Arcade collision against tile layers, camera follow and deadzone, and scene transitions (hub to platformer). Phaser's game object also mounts in a Vue component, and an official Vue template exists.
- A top-down hub needs little physics: grid collision plus overlap checks for doors and NPCs. That weakens Phaser's main advantage over Pixi.
- Excalibur 1.0 is the most interesting "other": TypeScript-first, with official Tiled and LDtk loaders, but it would mean a rewrite of the Pixi prototype. melonJS is very active and has Tiled support (unverified detail). KAPLAY v4 is still alpha.
- In Nuxt 4, mount the game in a `<ClientOnly>` component, or create it in `onMounted` behind a dynamic import, so Pixi or Phaser is excluded from SSR and the Worker bundle. Destroy it in `onBeforeUnmount`. This is a standard pattern, not sourced in this session.

### Gaps
- No current measured gzipped size of a tree-shaken PixiJS v8 build was found. PixiJS uses `extensions` imports to drop features; the size is unverified.
- Phaser 3's maintenance status after the Phaser 4 release (security or bug-fix only?) was not confirmed.
- One search summary claimed "Phaser 4 is authored in TypeScript". The README only says types ship, and the evidence points to a JS codebase with definitions. Treat that claim as unconfirmed.
- Community sizes (Discord, forums) were not measured beyond GitHub stars: Phaser 40.8k, melonJS 6.5k, Excalibur 2.4k, KAPLAY 1.8k. The pixi.js star count was not fetched.

## 4. Tap/click-to-move pathfinding (A*, smoothing, keyboard mix, mobile UX)

### Takeaway
EasyStar.js is small (about 7 KB), MIT and typed, but stale: the last npm release was 0.4.4 (2020) and the last repo push January 2024. PathFinding.js is also stale: npm 0.4.18 from 2016. Both are effectively finished software, and for a small hub grid either works, or a 100-line A* written in-house does. `ngraph.path` (1.6.1, 2025-11) is the most recently published option found.

### Cited Findings
- EasyStar.js API:
  - Pathfinding: `findPath()` plus `calculate()`, called per tick, so the work is asynchronous; `setIterationsPerCalculation(n)` caps the work per call.
  - Movement options: `enableDiagonals()`, `enableCornerCutting()`, and `setDirectionalCondition` for one-way tiles.
  - Costs: `setTileCost` and `setAdditionalPointCost`; `avoidAdditionalPoint`.
  - Includes TypeScript typings, MIT, "~7kb".

  Activity: 1.9k stars, 25 open issues, 11 open PRs. — [easystarjs README](https://github.com/prettymuchbryce/easystarjs)
- easystarjs npm latest is 0.4.4 (2020-10-18). GitHub's last push was 2024-01-23, with no GitHub releases. — npm registry; GitHub API
- PathFinding.js (`pathfinding` on npm): latest 0.4.18 (2016-05-10). The repo (qiao/PathFinding.js) has 8.7k stars and a last push on 2024-06-20. The licence field is empty in the npm metadata. — npm registry; GitHub API
- ngraph.path 1.6.1 (2025-11-18), MIT: a graph-based A*/NBA* library. — npm registry
- pixi-viewport offers `follow()` for a camera that tracks the player sprite and drag/pinch for map panning. Panning would conflict with tap-to-move if both are enabled. — [pixi-viewport README](https://github.com/pixijs-userland/pixi-viewport)

### Inferences
- For a hub of a few thousand tiles, synchronous A* finishes in well under a frame. EasyStar's async mode matters little here, so pick whichever API reads best, or write an in-house A* with Manhattan or octile heuristics to avoid a stale dependency.
- Path smoothing options:
  - Line-of-sight "string pulling": drop waypoints while there is a clear line on the grid.
  - Allow diagonals without corner cutting.
  - Tween between waypoints at constant speed.

  PathFinding.js historically shipped `Util.smoothenPath` (unverified).
- Combining with the keyboard: any keyboard or joystick input cancels the active path, and a tap overrides keys. Both drive the same "desired velocity" fed into the existing fixed-step loop, with collision resolved against the same tile grid.
- Mobile UX:
  - Show a brief tap marker (ring or pulse) at the target tile.
  - Snap the target to the nearest walkable tile.
  - A tap on a door, NPC or object pathfinds to an adjacent "interaction tile", then triggers the interaction on arrival.
  - Optional floating virtual joystick as a setting.
  - Disable viewport drag so taps are unambiguous, or require two fingers to pan.

  These are design inferences and were not sourced.

### Gaps
- No 2025–2026 maintained, popular, grid-specific A* package was confirmed. Candidates not checked: `@pixi-essentials`, `pathfinding` forks, and `astar-typescript`.
- No authoritative source on mobile tap-to-move UX conventions was fetched.

## 5. Camera and scaling for pixel art; image URLs for captions

### Takeaway
Use nearest-neighbour textures (`pixi-tiledmap` defaults to this), integer zoom factors, and a camera that follows the player with clamping to map bounds. In Pixi that camera is `pixi-viewport` 7.x for v8. In Phaser it is the built-in camera with `startFollow` and `setBounds`, plus `roundPixels`/`pixelArt` config (unverified).

### Cited Findings
- `pixi-tiledmap` uses nearest-neighbour texture scaling by default, and each layer is a render group, so camera moves update one transform per layer. — [riebel/pixi-tiledmap](https://github.com/riebel/pixi-tiledmap)
- pixi-viewport 7.x supports clamp, follow, snap-zoom and pinch on PixiJS v8. — [pixi-viewport](https://github.com/pixijs-userland/pixi-viewport)
- Phaser 4's `TilemapGPULayer` avoids seams between tiles, which is a common pixel-art artefact at fractional zoom. — [Phaser 4.2.1 README](https://unpkg.com/phaser@4.2.1/README.md)

### Image URLs for presentation captions
- Tiled editor screenshot: https://www.mapeditor.org/img/screenshot-front.png. Source page: https://www.mapeditor.org/. The image licence is not stated on the page (© Thorbjørn Lindeijer and contributors). Caption as "Tiled Map Editor, mapeditor.org" and treat it as fair-use or press imagery.
- Tiled feature illustrations: https://www.mapeditor.org/img/feature-objects.png, https://www.mapeditor.org/img/feature-tiles.png and https://www.mapeditor.org/img/feature-worlds.png. Source and licence as above.
- Aseprite sprite-sheet layout diagrams: https://www.aseprite.org/docs/sprite-sheet/running-guy-matrix.png, https://www.aseprite.org/docs/sprite-sheet/running-guy-horz.png and https://www.aseprite.org/docs/sprite-sheet/running-guy-export.png. Source page: https://www.aseprite.org/docs/sprite-sheet/. The licence is not stated (Igara Studio docs). The absolute URLs were derived from the page's relative paths and were not fetched to confirm.
- LPC base sprite: the page https://opengameart.org/content/universal-lpc-sprite-male-01 hosts an LPC sheet under the LPC licences (CC-BY-SA 3.0 / GPL 3.0, credit required). The direct image URL was not retrieved; get it from the page.
- LDtk: the API page only has logos (for example https://ldtk.io/wp-content/uploads/2021/01/js-1024x1024.png), no editor screenshots. The source code is MIT, but the image licence is not stated.

### Inferences
- Pick a base game resolution: for example 320x180, or 384x216 (16:9) for 16 px tiles, scaled by the largest integer that fits the screen. Letterbox the rest, and set `devicePixelRatio`-aware canvas sizing. On a phone in portrait, a taller base (for example 180x320) or a zoom level of 2–3 with the camera following the player works better than fitting the whole hub. These are general pixel-art practice, not sourced here.
- Disable `antialias` and round sprite positions to whole pixels at the camera's scale to avoid shimmering.

### Gaps
- PixiJS v8 `TextureSource.defaultOptions.scaleMode = 'nearest'` and `roundPixels` behaviour were not confirmed from the docs fetched (both doc URLs tried returned 404).
- No LDtk editor screenshot URL with a confirmed licence was found. An LPC sheet layout diagram with a direct URL was not retrieved.
