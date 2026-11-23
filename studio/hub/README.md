# jaime hub (prototype)

The top-down hub world for jaime.stream (vision: studio/notes/hub-world-vision.md, research:
studio/notes/hub-research/). PixiJS v8 + Vite, pnpm.

    pnpm install
    pnpm dev --port 5174 --strictPort   # http://localhost:5174/kit.html
    pnpm build                          # dist/, relative paths (base './') for jaime.stream/hub/

Stage 0 (2026-11-23): identity kit.
- src/theme/palette.js: Resurrect 64 hex + named ramps (single source; the recolour script reads it).
- src/theme/tokens.css: colour roles, font stacks, 9-slice frame and button classes, readable toggle.
- src/assets/ui/: Kenney Pixel UI Pack frames (CC0) recoloured with studio/scripts/recolor-palette.py.
- src/assets/fonts/: monogram-extended (CC0), Departure Mono (OFL). Google fonts come from
  Fontsource packages (Press Start 2P, Jersey 10, Pixelify Sans, Inter; OFL).
- kit.html: palette, ramps, type specimens, frames, scene-card mock-up.
