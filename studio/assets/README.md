# studio/assets

Third-party asset packs, downloaded 2026-11-23. The extracted folders are gitignored (Ninja
Adventure alone is ~110 MB); only the files a prototype uses get copied (and committed) into
that prototype, with their licence or credit file next to them.

| Folder | Source | Licence | Notes |
| --- | --- | --- | --- |
| ninja-adventure/ | https://pixel-boy.itch.io/ninja-adventure-asset-pack | CC0 1.0 (LICENSE.txt in the pack) | 16 px town, interiors, characters with facesets, UI, music, SFX |
| kenney-pixel-ui-pack/ | https://kenney.nl/assets/pixel-ui-pack | CC0 (License.txt) | 9-slice frames (48 px), recoloured to Resurrect 64 for the hub |
| kenney-tiny-town/ | https://kenney.nl/assets/tiny-town | CC0 | 16 px town tiles |
| kenney-roguelike-rpg-pack/ | https://kenney.nl/assets/roguelike-rpg-pack | CC0 | 16 px RPG tiles |
| kenney-roguelike-characters/ | https://kenney.nl/assets/roguelike-characters | CC0 | 16 px characters |
| kenney-animal-pack-redux/ | https://kenney.nl/assets/animal-pack-redux | CC0 | animal heads (placeholder hosts) |
| monogram/ | https://datagoblin.itch.io/monogram | CC0 (Vinícius Menézio) | use monogram-extended.ttf: the base file lacks ã, ç, é |
| departure-mono/ | https://github.com/rektdeckard/departure-mono (v1.500) | SIL OFL 1.1 | code font, crisp at 11/22/33 px |
| _downloads/ | the original zips | | |

How they were fetched: Kenney and itch.io hide the file behind a donate dialog, so a scripted
browser (playwright-cli run-code) clicks "Continue without donating" / "No thanks, just take me
to the downloads" and saves the download. Kenney's links expire; re-run from the asset page.

Palette: Resurrect 64 (Kerrie Lake, https://lospec.com/palette-list/resurrect-64), hex values in
studio/hub/src/theme/palette.js. Recolour tool: studio/scripts/recolor-palette.py.
