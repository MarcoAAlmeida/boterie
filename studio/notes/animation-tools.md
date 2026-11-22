# Animation tools (for the PixiJS goal)

Notes on tools we looked at but haven't adopted. Read 2026-11-22; prices and features change,
re-check the source pages before relying on them.

## PixelLab (https://www.pixellab.ai/)

Not tried. A paid web service for pixel-art game assets, with its own models (PixFlux, BitForge,
Pixen, Pro Flash; text-to-animation runs on MiniMax).

What it does:
- Character in 4 or 8 directions, from a prompt or a concept image.
- Animation from one reference image:
  - from text ("walk", "attack"), up to 16 frames;
  - from a skeleton: it estimates a stick figure, you pose it per frame, and every frame is
    drawn from the same reference. This is why its frames stay consistent.
- Inpainting, and one-click walk/run/idle.
- Small sizes only: mostly up to 128x128 or 256x256 px.
- Export: sprite sheets or single frames. No PixiJS animation JSON seen.
- Access: web editor, Aseprite plugin, Pixelorama, REST API with a Python SDK, and an MCP server
  that needs a subscription.
- API prices per call (provisional, from /pixellab-api): 8 directions USD 0.03-0.04, skeleton
  animation with 3-15 frames USD 0.044-0.062. Subscription tiers didn't load.
- License (FAQ): outputs may be used commercially, but not to train new models. They say they
  don't store images.

Features we could build ourselves on the pod with our own models (no copying, same ideas):
- Pose per frame: ControlNet openpose (or similar) plus a fixed seed. Needs Marco's approval:
  a new model and maybe custom nodes.
- One reference for all frames: IP-Adapter with the canon sheet, or a new LoRA.
- Directions: rpgchara already gives front/side/back rows.
- Pixel-art finish: downscale, snap to a grid and reduce to the canon palette (local script, no GPU).

## TexturePacker (https://www.codeandweb.com/texturepacker)

A desktop app that packs frames into one atlas PNG and writes the JSON. Its PixiJS export
includes an "animations" section (named lists of frames), which PixiJS v8 reads directly with
`Assets.load` and plays with `AnimatedSprite`. It has a free version that covers this.
Tutorial: https://www.codeandweb.com/texturepacker/tutorials/how-to-create-sprite-sheets-and-animations-with-pixijs

## Other packers

- Aseprite: exports sheets, but its JSON groups animations as "frameTags", which PixiJS doesn't
  read as "animations". It needs a small converter.
- FastPack has a PixiJS format: https://www.mintlify.com/Hexeption/FastPack/formats/pixijs
- Our own packer (about 50 lines of Python) is still on the list: it writes exactly what PixiJS
  wants and runs in the same pipeline as cleanup.

## PixiJS side

- Guide: https://pixijs.com/8.x/guides/components/sprite-sheets
- Method 1 (frame-by-frame) chosen by Marco on 2026-11-22:
  `new AnimatedSprite({ textures: sheet.animations.walk, autoPlay: true })`
