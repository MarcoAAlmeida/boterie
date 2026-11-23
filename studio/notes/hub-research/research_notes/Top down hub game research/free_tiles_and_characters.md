# Free tilesets and characters for a top-down town hub (checked 2026-11-23)

Scope: free or near-free asset families for a PixiJS top-down hub (town map, houses, plaza, paths, 4-direction walking player, a gang of anthro animals). Licence terms are quoted or paraphrased from the source pages fetched on 2026-11-23. OpenGameArt.org returned HTTP 403 to the fetch tool, so OGA facts below come only from search-result snippets and are marked as such.

## Kenney (kenney.nl): which packs fit, tile size, CC0, walk cycles

### Takeaway
Kenney is the safest licence in the catalogue (CC0, no credit needed) and has coherent 16x16 town tiles (Tiny Town, RPG Urban, Roguelike RPG). None of the pack pages checked mention walking animations, so Kenney covers the map but probably not 4-direction walk cycles.

### Cited Findings
- Kenney support page: "all game assets on the asset pages are public domain licensed (CC0)"; "free to use them, even in commercial projects"; "Attribution is not required." Don't use the Kenney logo separately. The page doesn't mention redistribution or AI/ML use. — [Kenney support](https://kenney.nl/support)
- Tiny Town: 16x16 tiles, CC0, 130 files, tags rpg/roguelike/town/overworld/map, v1.0 2023, v1.1 small fix. Previews: https://kenney.nl/media/pages/assets/tiny-town/fc6adf02eb-1674742335/preview.png and https://kenney.nl/media/pages/assets/tiny-town/e241a9f6c0-1674742338/sample.png — [Kenney Tiny Town](https://kenney.nl/assets/tiny-town)
- RPG Urban Pack: 16x16, CC0, 480 files, tags rpg/city/urban/character/pixel. The page does not mention walk animations. Previews: https://kenney.nl/media/pages/assets/rpg-urban-pack/2a8a959de1-1677578569/preview.png and https://kenney.nl/media/pages/assets/rpg-urban-pack/ddc38bb8e5-1677578571/sample.png — [Kenney RPG Urban Pack](https://kenney.nl/assets/rpg-urban-pack)
- Roguelike RPG Pack: 16x16, CC0, 1,700 files, tags include town and furniture. Previews: https://kenney.nl/media/pages/assets/roguelike-rpg-pack/0bbebdc877-1677697409/preview.png and https://kenney.nl/media/pages/assets/roguelike-rpg-pack/6b88b8d663-1677697411/sample1.png — [Kenney Roguelike RPG Pack](https://kenney.nl/assets/roguelike-rpg-pack)
- Roguelike Characters: CC0, 450 files, v1.0 from 2015. The page doesn't state the tile size and doesn't mention walk animations or directions. Previews: https://kenney.nl/media/pages/assets/roguelike-characters/86559e078a-1677694929/preview.png and https://kenney.nl/media/pages/assets/roguelike-characters/da661e4fb3-1677694932/sample.png — [Kenney Roguelike Characters](https://kenney.nl/assets/roguelike-characters)

### Inferences
- Tiny Town plus Roguelike RPG Pack (interiors and furniture) can build a whole 16x16 hub map with no credit obligations. The characters would have to come from elsewhere, or be edited by hand, because none of the checked pages promise walk cycles.
- RPG Urban is a modern-city look, and Tiny Town is a cute medieval village. Pick one: they are both 16x16 but differ in style.
- From memory, not verified this session: Kenney's top-down characters are mostly single-frame, front-facing sprites.

### Gaps
- Tiny Dungeon and Pixel Platformer were not fetched. Pixel Platformer is side-view, so it doesn't fit a top-down hub anyway.
- Exact tile counts and whether any Kenney top-down pack has 4-direction walk frames are not confirmed. Open the zip to check.
- Kenney's CC0 pages say nothing about AI training. CC0 itself places no restriction on it.

## LPC (Liberated Pixel Cup) and the Universal LPC Spritesheet Character Generator

### Takeaway
LPC is the only free family with a full character generator (64x64 frames; walk, run, slash, cast and more, in 4 directions) and it has some animal heads: wolf, minotaur, lizard, mouse, rabbit, rat, boar/pig, plus cat and wolf ears and tails. There is no lion head. Licences are mixed (CC0, CC-BY, OGA-BY, CC-BY-SA, GPL), so you must credit every author, and CC-BY-SA parts bring share-alike.

### Cited Findings
- Live generator: https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/ — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)
- Licences used by the art in `spritesheets`, per the README:
  - CC0: "Allowed to be used under any circumstances, attribution not required"
  - CC-BY: credit the authors, and don't encrypt or DRM-protect the art.
  - CC-BY-SA: credit the authors, no DRM, and derivatives under CC-BY-SA 4.0 or later. The README calls this the most restrictive art licence in the generator.
  - OGA-BY: "Must credit the authors, may encrypt in DRM protected games"
  - GPL: derivative artwork under GPL 3.0 or later.
  - [ULPC GitHub](https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator)
- Credit rule: "you must at least credit all the authors (except for CC0 licensed artwork)". Credits must be "accessible from within your game or app", either by shipping `CREDITS.csv` or by listing the credits for the assets you use. "The individual licenses may impose additional restrictions" and compliance is the user's responsibility. — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)
- The generator can download a CSV or plain-text credits file for the assets in your sheet. The README recommends exporting the JSON and keeping it next to the PNG. — [ULPC GitHub](https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator)
- The sample credits statement includes "Sprites contributed as part of the Liberated Pixel Cup project from OpenGameArt.org", names CC-BY-SA 3.0, and ends with a link to CREDITS.csv. — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)
- Frames: 64x64 by default, as in the original LPC. Original animations: spellcast, slash, thrust, walk, shoot, hurt. LPC Expanded adds bow, climb, run, jump. Oversize frames: 128px (slash_128, thrust_128, walk_128, tool_axe, tool_hammer, tool_rod, and others) and 192px (slash_oversize, thrust_oversize, tool_whip, whip_oversize). The README doesn't describe the row order. — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)
- Animal heads (search-result snippets of OGA pages): the Expanded ULPC head set includes minotaur, wolf, mouse, rabbit and rat heads, some CC-BY-SA 3.0 only. A lizard-derived "Alien" head and a "Boarman" head (adapted from the Pig head) exist. — [OGA: expanded ULPC heads](https://opengameart.org/content/expanded-ulpc-all-heads-body-parts-extensions)
- LPC modular bodies and heads include lizard and wolf heads and a wolfman. — [OGA: LPC modular bodies and heads](https://opengameart.org/content/lpc-modular-bodies-and-heads)
- LPC Character Bases support a headless body mixed with human, orc, wolf, boar, minotaur and skeleton heads. — [OGA: LPC character bases](https://opengameart.org/content/lpc-character-bases)
- The ULPC generator added wolf and cat tails and ears (male, female, child). A separate "[LPC] Furry Ears & Tails" pack has cat ears and an animated cat tail; its author noted LPC had a wolfman but no cat. — [OGA: Furry Ears & Tails](https://Opengameart.org/content/lpc-furry-ears-tails-for-rpg-sprites)
- No anthro lion head was found. A 2022 LPC animal set includes a lion and lioness, but as four-legged walking animals. bluecarrot16's LPC "Cats and Dogs" is licensed CC-BY 3.0 / GPL 3.0 / GPL 2.0 / OGA-BY 3.0. — search snippets of [OGA node 160902](https://opengameart.org/node/160902) and related OGA pages; not fetched directly (403)

### Inferences
- A @jah-style lion in LPC would mean a wolf or cat head plus a hand-drawn mane on every frame of every animation. That is real pixel work, and if any input layer is CC-BY-SA the result must be shared as CC-BY-SA too.
- Practical rule for a public site: in the generator, prefer layers that are CC0, CC-BY or OGA-BY, then ship the generated credits file on a /credits page.
- From memory, not re-verified this session: the classic Universal LPC sheet is 832x1344 (13 columns by 21 rows of 64px). The rows are spellcast (7 frames), thrust (8), walk (9), slash (6) and shoot (13), each in 4 directions ordered up, left, down, right, then 1 row of hurt (6 frames). Check this against the generator output before writing slicing code.
- LPC terrain tiles are 32x32, so they don't mix with 16x16 families. This is also from memory, because the LPC Tile Atlas page returned 403.

### Gaps
- The LPC Tile Atlas page (opengameart.org/content/lpc-tile-atlas) returned 403, so its licence text, authors and preview URLs were not captured. From memory it is CC-BY-SA 3.0 / GPL 3.0. Verify before use.
- The exact licence of each animal head and tail layer has to be read in the generator UI or CREDITS.csv.
- I didn't capture preview image URLs for LPC. The generator page itself can be screenshotted, or use the OGA images.

## OpenGameArt: most-used top-down town/RPG tilesets and character sets

### Takeaway
OGA couldn't be fetched (403), so popularity is evidenced only by download counts shown in search snippets. Widely used 16x16 sets are George_'s "16x16 Game Assets", hilau's "16x16 RPG Tileset" built on it, russpuppy's CC0 "RPG Tileset", and Shade's CC0 "16x16 Puny World". The specific Buch, Zabin and Hard Vacuum sets were not confirmed.

### Cited Findings
- "16x16 Game Assets" by George_ (2016) is widely reused as a base. One file shows 11,375 downloads. — [OGA: 16x16 game assets](https://opengameart.org/content/16x16-game-assets)
- hilau's "16x16 RPG Tileset" extends George Bailey's set with overworld terrain, buildings and village/town tiles. It credits George Bailey and bluecarrot16 and gives a credit template. — [OGA node 126285](https://opengameart.org/node/126285)
- "RPG Tileset" by russpuppy (2013): CC0, 16x16, 3,533 downloads. — [OGA: rpg tileset](https://opengameart.org/content/rpg-tileset)
- "16x16 Puny World Tileset" by Shade: CC0, 16x16, overworld terrain and buildings, 1,245 downloads. — search snippet; [OGA search result](https://opengameart.org/content/16x16-top-down-open-enviroment)

### Inferences
- Shade (Puny World) and russpuppy are CC0 alternatives to Kenney in the same 16x16 grid. Puny World also has matching characters on OGA, but that is from memory and unverified.

### Gaps
- Licences of George_'s and hilau's sets, Buch's and Zabin's sets, and the Hard Vacuum (Daniel Cook) set were not verified.
- OGA's licence FAQ was not readable (403). The share-alike and GPL points below rest on the ULPC README.

## itch.io free packs: exact licence terms

### Takeaway
Only Ninja Adventure (CC0) is free, complete (town and interior tiles, 50+ animated characters, UI, sound) and open for commercial use. Sprout Lands' free tier forbids commercial use. LimeZu Serene Village is CC BY 4.0. Cainos Basic is free for commercial use with no credit, but has no characters. Mana Seed's free demo can be used commercially, but its licence bans use in any project that includes AI-generated content, which directly conflicts with an AI-centred site.

### Cited Findings
- Ninja Adventure (Pixel-boy): "released under the Creative Commons Zero (CC0) license"; licence field "Creative Commons Zero v1.0 Universal". Attribution is appreciated but not required. — [itch: Ninja Adventure](https://pixel-boy.itch.io/ninja-adventure-asset-pack)
  - Contents: 50+ characters with animations and facesets, 30+ monsters, 9 bosses, 60+ items, tilesets (floor autotiling, exterior and interior elements), 100+ SFX, 37 music tracks, UI including a pause-menu example, 30+ visual effects, 2 fonts, Godot 3 and Godot 4 projects. Tagged 16x16. Four-way directions are only mentioned by a commenter, not by the listing.
  - Previews: village scene https://img.itch.zone/aW1hZ2UvOTMyNjc3LzU0NzM5MjMuZ2lm/original/YzEJnE.gif and village tiles https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM3Njg0LnBuZw==/347x500/SWrVvI.png (character sprites: https://img.itch.zone/aW1hZ2UvOTMyNjc3LzIwNDM4MDA4LnBuZw==/347x500/yDDd9O.png)
- Sprout Lands (Cup Nooble): — [itch: Sprout Lands](https://cupnooble.itch.io/sprout-lands-asset-pack)
  - Free Basic: "This asset pack can't be used in any commercial project, resold/redistributed, even if modified"; "can be used in any non-commercial project, you may modify the asset as you wish."
  - Premium (USD 3.99 or more): "can be used in any commercial or non-commercial project, you may modify the assets as you wish"; "can't be resold or redistributed even if modified".
  - Credit: "Please Credit : Cup Nooble". No AI clause; tagged "No generative AI was used".
  - Basic contains grass and water tiles and simple character animations. Premium has 6 animations (idle, walk, run, till, chop, water) in 4 directions. The page doesn't state the tile size.
  - Previews: https://img.itch.zone/aW1nLzczMTk2MTIuZ2lm/original/D6cnPB.gif and https://img.itch.zone/aW1hZ2UvMTI1NjEzOC84MTgyODc0LnBuZw==/original/OniLGN.png
- LimeZu Serene Village Revamped: "Name your own price", "Totally Free", "Asset license: Creative Commons Attribution v4.0 International". 16x16 terrain, trees and 24 houses, animated objects, Construct 3 autotiles. "Compatible with Modern Interiors"; no characters ("The characters are from Modern Interiors"). The author confirmed in a comment that editing is allowed. No AI clause. Previews: https://img.itch.zone/aW1hZ2UvODAzMTc5LzQ1NDY2OTgucG5n/347x500/3pyOCr.png and https://img.itch.zone/aW1hZ2UvODAzMTc5LzQ0OTg3NTUucG5n/347x500/wkmj18.png — [itch: Serene Village](https://limezu.itch.io/serenevillagerevamped)
- LimeZu Modern Exteriors: paid (USD 5, on sale for 2.50) with no free version described. "Edit and use the asset in any commercial or non commercial project"; prohibited: "Resell or distribute the asset to others"; "Credits required". 16/32/48 px versions; characters come from Modern Interiors. Previews: https://img.itch.zone/aW1hZ2UvMTMyOTQyNi8xMTUzNDAzNC5naWY=/original/rSRo%2Ff.gif and https://img.itch.zone/aW1hZ2UvMTMyOTQyNi84ODI2NDUxLmdpZg==/original/srsSOL.gif — [itch: Modern Exteriors](https://limezu.itch.io/modernexteriors)
- LimeZu Modern Interiors: a free download exists (Modern_Interiors_Free_v2.2.zip, 1 MB), but the page doesn't state its licence or contents. The complete-version licence (USD 1.50 or more) allows commercial use, requires credit and bans redistribution. The character generator ships only with the complete version. Preview: https://img.itch.zone/aW1nLzE0NDQ0MjQ2LnBuZw==/original/ktRuAu.png — [itch: Modern Interiors](https://limezu.itch.io/moderninteriors)
- Cainos Pixel Art Top Down - Basic: "can be used in both free and commercial projects"; "You can modify it"; "Credit is not needed but appreciated"; "You may not redistribute it or resell it." 32x32 tiles, 48 props, grass/stone/wall tilesets, a Unity character controller. No character sprites listed. Previews: https://img.itch.zone/aW1nLzU4ODcxMzUucG5n/original/A%2B%2Fbft.png and https://img.itch.zone/aW1hZ2UvMTAzMDc1Mi81ODg2OTkwLnBuZw==/original/Up89zK.png — [itch: Cainos Basic](https://cainos.itch.io/pixel-art-top-down-basic)
- Mana Seed Character Base (Seliel the Shaper): the character is about 32 px tall in 64x64 cells on 512x512 sheets, 4 directions, 10 skin tones, 6-frame walk, 6-frame run, 4-frame jump. A free "Character Base Demo 2.0" includes the first page of the base plus the Sword & Shield pack; "You can even use the free demo commercially!" Previews: https://img.itch.zone/aW1nLzY2MzY4MzEucG5n/original/MZfmHo.png and https://img.itch.zone/aW1hZ2UvNTYyNjc2LzUwOTQyNjEuZ2lm/original/jQKccq.gif — [itch: Mana Seed Character Base](https://seliel-the-shaper.itch.io/character-base)
- Mana Seed User License — [Mana Seed User License](https://selieltheshaper.weebly.com/user-license.html):
  - "The 'product' in question MAY be a commercial product you charge money for."
  - "No, you don't have to credit me ... Just don't claim you drew it yourself."
  - "You may NOT resell or redistribute (either commercially or freely) my assets"
  - "You MAY edit, recolor, or change the assets in any way you see fit."
  - "I do not consent for any of my art to be used in any machine learning datasets". It also bans use in "any sort of NFT, Web3, or GenAI project", or "in a project alongside 'AI' generated imagery, writing, code, or anything else."
  - The single-product limit "does not apply to assets listed as 'free' on itch.io".
  - The creator said in an itch comment: "You can use my art after you remove any AI-generated assets from your game." — [itch: Mana Seed Character Base](https://seliel-the-shaper.itch.io/character-base)

### Inferences
- Mana Seed is ruled out for jaime.stream: the site has an AI chat participant (@jah), and the plan is AI-generated jah art, which counts as "alongside AI generated imagery". This is my reading of the licence; take it as a strong flag, not legal advice.
- Sprout Lands free is ruled out unless the site stays strictly non-commercial. Premium at about USD 4 is cheap and permits commercial use.
- LimeZu (Serene Village under CC BY 4.0 plus a paid Modern Interiors) is a coherent family, but its characters are human. Its licence pages carry no AI clause.
- Ninja Adventure is the strongest single free family: CC0, 16x16, with town, interiors, characters, UI and audio. Its characters are small chibi humans and ninjas, so animal characters would need editing or a mix-in.

### Gaps
- Pixel Frog, ansimuz and Shade itch pages were not fetched. Pixel Frog's packs are mostly side-view platformers ("Pixel Adventure") plus "Tiny Swords" (RTS-style); unverified.
- The licence and exact contents of Modern Interiors Free were not shown on the page. Read the licence file in the zip.
- Ninja Adventure walk directions and frame counts are not confirmed by the page; inspect the sheets.

## CraftPix freebies and alternatives

### Takeaway
CraftPix freebies can be used commercially without attribution, but you can't resell the source files, and section 3.1.1 bans AI or ML training on free and premium assets alike.

### Cited Findings
- "You are permitted to use the resources in any number of personal and commercial projects for yourself or a client." — [CraftPix licence](https://craftpix.net/file-licenses/)
- "No attribution or link back to this site is required, however any credit will be highly appreciated." — [CraftPix licence](https://craftpix.net/file-licenses/)
- "You can modify the resources according to your requirements". You may sell and distribute games with the assets, but "You can NOT resell the art source files ... or slightly modified version of the art." — [CraftPix licence](https://craftpix.net/file-licenses/)
- Section 3 applies "whether provided as free or premium content": the assets "may not be used, in whole or in part, for the purposes of training, fine-tuning" AI or ML systems. — [CraftPix licence](https://craftpix.net/file-licenses/)

### Inferences
- Using CraftPix sprites in the game is fine. Using them as LoRA training data or img2img references is prohibited. That matters if we planned to train jah-v3 on mixed references.

### Gaps
- GameDev Market licence terms and its free packs were not researched, for lack of tool calls.

## Which families are coherent enough to build a hub from one family?

### Takeaway
Ranked by completeness from a single source: 1) Ninja Adventure (CC0, everything in one pack); 2) Kenney Tiny Town plus Roguelike RPG (CC0 map, weak characters); 3) LPC (characters plus 32px tiles, heavy crediting and share-alike risk); 4) LimeZu (credit required, best interiors, partly paid). None of them ships anthro animals ready to use.

### Cited Findings
- Ninja Adventure lists characters, monsters, exterior and interior tiles, UI, SFX, music and fonts in one CC0 pack. — [itch: Ninja Adventure](https://pixel-boy.itch.io/ninja-adventure-asset-pack)
- Serene Village is "Compatible with Modern Interiors", and its characters come from Modern Interiors. — [itch: Serene Village](https://limezu.itch.io/serenevillagerevamped)
- LPC gives 64x64 multi-animation characters with wolf, minotaur, rabbit, mouse and rat heads and cat/wolf ears and tails. — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md); [OGA expanded heads](https://opengameart.org/content/expanded-ulpc-all-heads-body-parts-extensions)

### Inferences
- Recommended stack: build the hub map, UI and audio from Ninja Adventure. Use its 16x16 character sheets as the template (frame grid, 4 directions) for hand-drawn or AI-assisted animal characters, including @jah in the new crimson-mane chibi canon, at the same 16x16 scale. All of it is CC0, so nothing restricts mixing with AI work.
- Fallback: Kenney Tiny Town for the map, which is also CC0, with the same approach to characters.
- Mixing LPC (32px tiles, 64px characters) with a 16px family needs scaling and looks inconsistent. Avoid that unless LPC is used throughout.

### Gaps
- No visual side-by-side was made. Confirm style fit by looking at the previews above.

## Licence implications for a public website, and AI restrictions

### Takeaway
CC0 (Kenney, Ninja Adventure, russpuppy and Shade on OGA) needs nothing. CC-BY, OGA-BY and CC BY 4.0 (LPC parts, Serene Village) need a reachable credits page. CC-BY-SA and GPL LPC art makes derivative sprites share-alike or GPL. Mana Seed (bans any project with AI content) and CraftPix (bans AI training) are the explicit AI restrictions found.

### Cited Findings
- LPC credits must be "accessible from within your game or app". CC-BY-SA derivatives go under CC-BY-SA 4.0 or later, GPL art derivatives under GPL 3.0 or later. CC-BY and CC-BY-SA forbid encryption or DRM; OGA-BY allows DRM. — [ULPC README](https://raw.githubusercontent.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator/master/README.md)
- Mana Seed bans ML datasets and use alongside AI-generated content. — [Mana Seed User License](https://selieltheshaper.weebly.com/user-license.html)
- CraftPix bans training or fine-tuning AI/ML on its assets, free ones included. — [CraftPix licence](https://craftpix.net/file-licenses/)
- Kenney: CC0, attribution not required; no AI statement. — [Kenney support](https://kenney.nl/support)
- LimeZu, Cup Nooble and Cainos pages contain no AI licence clause; LimeZu and Cup Nooble only tag their content "No generative AI was used". — [LimeZu Modern Exteriors](https://limezu.itch.io/modernexteriors); [Sprout Lands](https://cupnooble.itch.io/sprout-lands-asset-pack)
- LimeZu, Cup Nooble, Cainos and Mana Seed all forbid redistributing the assets, so a public git repo that contains their PNGs is risky. — pages cited above

### Inferences
- A sprite sheet served by a web game is technically downloadable. That is normal "use in a product" for these licences. A public GitHub repo that commits the raw pack is closer to redistribution, so keep non-CC0 packs out of public repos (gitignore them, or use a private submodule or R2 bucket).
- For the Cloudflare Worker deployment, a static /credits route listing every pack, author, licence and link covers CC-BY, OGA-BY and CC BY 4.0. CC0 sets can be credited voluntarily.
- If jah-v3 LoRA training ever uses third-party sprites as references, use only CC0 sources (Kenney, Ninja Adventure). Never use CraftPix or Mana Seed.

### Gaps
- OGA's licence FAQ (OGA-BY 3.0 vs CC-BY, whether CC-BY-SA art affects game code) could not be read (403). The common reading is that share-alike covers derivative art, not the game code; unverified here.
- No legal review; these are readings of the licence text.
