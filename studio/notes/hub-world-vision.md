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
