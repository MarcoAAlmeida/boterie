# jaime.stream as a game: the hub world (2026-11-23)

Decided with Marco on 2026-11-23. This changes the priority: the game format and pipeline come
first, character development second. jah is one example character, not the goal.

## The idea

jaime.stream opens on a game. Plain and simple: the home page is the game.

1. Hub: a top-down neighbourhood map. You walk a character around.
2. Places on the map are entrances (houses, sheds, stands): for example a gaming shed, a hip-hop
   stand, an 80s stand. Each one stands for a composition room on jaime. Walking past a place does
   not play its music; the map is not a sound map.
3. Entering a place opens a new scene: an interior scene card (option B below).
4. Inside, a host character greets you and tells you what the room is about: its style, what is
   being composed, what the chat is discussing.
5. If you like it, you choose to enter and go to that room's composition room on jaime.stream: the
   existing chat + Strudel page, working as today.
6. Everything is on jaime.stream. jaime's chat works the same; only the site's design changes to
   match the game's visual identity.
7. Some places lead to minigames (each one its own small app on Cloudflare). The platformer in
   studio/game becomes one of them, linked to a chat room.
8. A gang of characters lives in the neighbourhood (the band idea in jah-v3-plan.md): hosts of the
   places.

## Decisions

- Home page = the game. (Marco)
- Inside a place: B, the interior scene card. No walking inside: a drawn room background, the
  host's large portrait, a dialogue box, buttons (Enter / Back). Visual-novel style, to be
  discussed in more detail later. (Marco)
- First demo: navigation only. Dialogue comes later. (Marco)
- Platformer: a minigame, not the main game. (Marco)
- Order of work: write this down, then research and document the options, then re-discuss the
  prototype. (Marco)
- Reuse existing art as much as possible; generate new art only where nothing fits. (Marco)

## Identity and pipeline choices (Marco, 2026-11-23, after the research deck)

Research: studio/notes/hub-research/ (index.html deck, reports/, research_notes/).

1. Theme: hybrid. Cosy 16x16 town map + hi-bit host portraits (our own art) on the scene cards.
2. Palette: Resurrect 64 (Kerrie Lake). Crimson for fills and large type only; orange
   (#F79617 / #FBB954) for small accent text.
3. Fonts: a mix of pairings A and B: Press Start 2P or Jersey for titles, monogram (or m5x7) for
   dialogue, Pixelify Sans where a pixel body font reads well, Inter for long chat history and the
   "readable text" toggle, Departure Mono for code.
4. Sprite scale: 48 px characters (RPG Maker style, like the rpgchara sheets) over upscaled 16 px
   tiles (x3).
5. Training rule: only CC0 art or Marco's own art goes into LoRA training or img2img.
6. The deck's look (panels, type, colours) feels like jaime: use it as the starting identity.

Accepted from the research: Kenney Pixel UI 9-slice frames for site and canvas; Ninja Adventure,
then Kenney, for map art (CC0); hosts, themed rooms and music props made in-house; PixiJS v8 +
Tiled (pixi-tiledmap) + pixi-viewport + own grid A*; typed JSON dialogue (Ink later if needed) in
a Vue overlay; multiplayer later (one hibernating Durable Object per hub).

Fact checks (2026-11-23):
- LPC sheet: confirmed from the generator source (sources/state/constants.ts): 64 px frames,
  13 frames per row, rows per animation in direction order up, left, down, right; spellcast row 0,
  thrust 4, slash 12, shoot 16, hurt 20, climb 21, idle 22, jump 26, run 38, walk 8 (walk cycle
  uses frames 1-8; frame 0 is the standing pose).
- m5x7: CC0; its page says "many accented letters" but lists none. Not confirmed for ã/ç;
  monogram lists Portuguese, so monogram is the dialogue default. Check the TTF's glyphs before use.
- Ninja Adventure walk frames: not confirmed online; the pack splits animations into separate
  files (developer comment). Check inside the zip when we download it. Its characters are 16 px,
  so with 48 px sprites they are map props or scale x3.
- Lospec palettes: no official licence page; community consensus is free use, credit optional;
  Resurrect 64's author said yes to commercial use. Credit the palette anyway.
- Kenney: CC0 confirmed on kenney.nl/support; no statement on AI training (CC0 sets no
  restriction).
- WorkAdventure: AGPL v3 plus Commons Clause (not OSI open source; no selling it as a service).
  Fine as a reference to learn from; don't copy its code into jaime.

## Alternatives considered for "inside a place"

| Option | What | Cost | Status |
| --- | --- | --- | --- |
| A. Walkable interior | A small room map, walk to the host, talk | Highest: one map per place | Not now |
| B. Interior scene card | Room illustration + host portrait + dialogue + buttons | Medium: one background and one portrait per place | Chosen |
| C. Dialogue at the door | The host stands outside; the dialogue opens on the map | Lowest | Not chosen |
| D. Lobby preview | The interior shows a pattern snippet, last chat lines, who is in | Needs jaime data | Too early |

How games usually do it: overworld, door, fade, interior, NPC dialogue box (portrait, typed text,
next), a final choice ("Join the session? Yes / Not now"). Pokemon, Zelda, Stardew, shops and inns.

## Open questions

- Who is jah? The character you walk, the chat voice, or both; the chat voice may get another
  name. Parked on purpose (Marco: "too much bike shedding for now").
- Controls on mobile. Proposed: tap (or click) to move with A* pathfinding on the tile grid, plus
  keyboard on desktop. One scheme for both. A virtual joystick only for action minigames.
- Going to a composition room: in-site navigation (Nuxt route change, game state kept, Back
  returns to the door) is preferred over a full page reload. To check against jaime's code.
- Other live visitors on the map (Cloudflare Durable Objects + WebSockets): later, if ever.
- Music in the hub itself: one ambient track or silence. Not decided.
- Game music patterns: use original patterns in a game style, not covers of real game themes
  (jaime has some copyrighted covers to avoid).

## Art reuse (first inventory)

Already ours:
- jah reference sheet: studio/characters/jah/keep/reference-anthro-sheet.png and 20 crops in
  outputs/jah-crops: host portraits, expressions for the dialogue card.
- About 1800 generated images in studio/outputs (sessions 1-10), mostly older jah looks.
- RPG Maker style sprite grids (front, side, back, 3-4 walk frames), session 2026-11-22: LoRA
  rpgchara (Civitai 1579416, approved by Marco) at 0.6 on NoobAI, stacked with a character LoRA.
  This is a top-down walk format already. Recipe: studio/batches/jah-rpg-2.json; outputs in
  rpgchara-test-1, jah-rpg-1, jah-rpg-2.
- The platformer (studio/game): PixiJS setup, input, camera, atlas packer, Strudel player, panel.
- 76 Strudel patterns in jaime (content/patterns).

Free and established (to check in the research):
- LPC (Liberated Pixel Cup) characters and tiles, one standard sheet layout, per-part licenses
  (CC0, CC-BY-SA, GPL, OGA-BY), credits required. Generator:
  https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/
- Kenney (kenney.nl): CC0 packs, including top-down towns and UI.
- OpenGameArt, itch.io free assets: licenses per pack; many forbid AI training.

## Next: research (to document in studio/notes/)

- Top-down sprite conventions and formats: LPC, RPG Maker, Aseprite JSON, TexturePacker, PixiJS
  spritesheets.
- Map tools: Tiled vs LDtk, and their PixiJS loaders (pixi-tiledmap v2 targets PixiJS v8;
  @pixi/tilemap v5 matches PixiJS v8, max 16k tiles per tilemap).
- PixiJS vs Phaser for a top-down hub (tilemaps, camera, input, pathfinding).
- Tap-to-move and pathfinding libraries (EasyStar.js, pathfinding.js).
- Scene changes and dialogue systems (visual-novel cards): established libraries and formats
  (Ink, Yarn Spinner and similar).
- Free asset sources and licenses, including AI-training terms.
- How the hub links into jaime (Nuxt routes, the composition rooms).

## Rooms, dialogue and cast (Marco, 2026-11-24)

Places and rooms:
- Each place holds a selection of starters: jaime's favorited patterns (`favorite: true` in
  `content/patterns/*.md`, served by `/api/patterns?favorite=true`). Its host offers them
  through a dialogue in the scene that opens at the door.
- Choosing a starter opens a fresh composition room: `/app/composition/<nanoid(10)>?load=<patternId>`,
  the same link jaime's home page and Pattern Library use. Every pick is a new private room
  (option C; fixed per-place or per-song room ids were considered and set aside). Chat history
  stays as it is (not persisted). Browser Back returns to the hub, in front of the same door.
- Places follow the starter themes: Gaming Shed (game soundtracks), 80s Stand (dance/electro),
  Metal Garage (Radiohead, In Flames, At The Gates), Techno Cave (Strudel examples: Caverave,
  Dinofunk, boulders...), Classical Parlour, Playground (kids songs), Hip-Hop Stand (no
  starters yet: "come back soon"), jah's Studio (empty room), Arcade (the platformer later).
- Main plaza: jah greets you on the first visit. Info booth: jah explains the mechanics.

Dialogue: Ink (inkjs) from the start. One `.ink` file per place, compiled to JSON at build
time; tags such as `# portrait:` and `# open: <patternId>` drive the scene without code.

The band: four chibi characters (jah's canon proportions), reused as hosts.

| Who | Look | Role | Hosts |
| --- | --- | --- | --- |
| jah (he) | anthro lion | vocals, MC | plaza, info booth, Hip-Hop Stand, jah's Studio |
| Davvy (he) | anthro bear | bass, beats | Metal Garage, Techno Cave |
| Lira (she) | plain human | keys | Classical Parlour, 80s Stand |
| Pix (they) | anthro raccoon | synth, chiptune | Gaming Shed, Arcade, Playground |

Artwork comes later (stage 6); until then free CC0 placeholders (Ninja Adventure characters
and Facesets, interiors). Order: scaffolding first, then art.

Stage 2 splits into 2a (inkjs, scene overlay and dialogue engine, plaza greeting, info booth,
Gaming Shed end to end) and 2b (all places and their dialogue, map relaid for 9 places).
