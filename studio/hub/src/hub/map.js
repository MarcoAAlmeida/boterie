// Minimal Tiled (TMJ) loader for the hub: embedded tilesets (one grid image, one image
// collection), a tile layer, tile objects (y-sorted with the player) and rectangle/point objects.
// Small on purpose: the research's pixi-tiledmap stays an option if maps grow.
import { Assets, Container, Rectangle, Sprite, Texture } from 'pixi.js';

const prop = (o, name, fallback) => o.properties?.find((p) => p.name === name)?.value ?? fallback;

export async function loadMap(url) {
  const base = new URL(url, location.href);
  const map = await fetch(base).then((r) => r.json());
  const T = map.tilewidth;

  // gid -> Texture
  const textures = new Map();
  for (const ts of map.tilesets) {
    if (ts.image) {
      const src = await Assets.load(new URL(ts.image, base).href);
      for (let i = 0; i < ts.tilecount; i++) {
        const frame = new Rectangle((i % ts.columns) * ts.tilewidth, Math.floor(i / ts.columns) * ts.tileheight,
          ts.tilewidth, ts.tileheight);
        textures.set(ts.firstgid + i, new Texture({ source: src.source, frame }));
      }
    } else {
      for (const t of ts.tiles) textures.set(ts.firstgid + t.id, await Assets.load(new URL(t.image, base).href));
    }
  }

  const ground = new Container();
  const props = []; // sprites to y-sort with the player
  const doors = [];
  const npcs = []; // characters standing on the map (feet position)
  let spawn = { x: 0, y: 0 };
  // walkability grid: true = blocked
  const solid = Array.from({ length: map.height }, () => new Array(map.width).fill(false));
  const block = (x, y, w, h) => {
    for (let ty = Math.floor(y / T); ty < Math.ceil((y + h) / T); ty++)
      for (let tx = Math.floor(x / T); tx < Math.ceil((x + w) / T); tx++)
        if (solid[ty]?.[tx] !== undefined) solid[ty][tx] = true;
  };

  for (const layer of map.layers) {
    if (layer.type === 'tilelayer') {
      layer.data.forEach((gid, i) => {
        if (!gid) return;
        const s = new Sprite(textures.get(gid));
        s.position.set((i % layer.width) * T, Math.floor(i / layer.width) * T);
        ground.addChild(s);
      });
    } else if (layer.type === 'objectgroup') {
      for (const o of layer.objects) {
        if (o.gid) {
          // tile objects: anchored bottom-left in Tiled
          const s = new Sprite(textures.get(o.gid));
          s.position.set(o.x, o.y - o.height);
          s.zIndex = o.y;
          props.push(s);
          if (prop(o, 'solid', false)) {
            // trees block only their trunk (bottom half), buildings their whole body
            const h = o.type === 'tree' ? o.height / 2 : o.height;
            block(o.x + (o.type === 'tree' ? 8 : 0), o.y - h, o.width - (o.type === 'tree' ? 16 : 0), h);
          }
        } else if (o.type === 'door') {
          doors.push({ id: o.name, label: prop(o, 'label', o.name), place: prop(o, 'place', o.name),
            x: o.x, y: o.y, w: o.width, h: o.height });
        } else if (o.type === 'npc') {
          npcs.push({ id: o.name, label: prop(o, 'label', o.name), place: prop(o, 'place', o.name), x: o.x, y: o.y });
        } else if (o.type === 'spawn') {
          spawn = { x: o.x, y: o.y };
        }
      }
    }
  }

  return { width: map.width * T, height: map.height * T, tile: T, cols: map.width, rows: map.height,
    ground, props, doors, npcs, spawn, solid };
}
