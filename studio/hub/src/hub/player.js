// The walking character: 4-direction walk sheet (columns = down, up, left, right; rows = frames),
// keyboard velocity or a tap path, collision against the tile grid with a small feet box.
import { AnimatedSprite, Assets, Container, Rectangle, Texture } from 'pixi.js';

const DIRS = ['down', 'up', 'left', 'right'];
const SPEED = 72; // px per second in map pixels (16 px tiles)
const FEET = { w: 10, h: 6 }; // collision box at the feet, centred

export async function createPlayer(walkUrl, idleUrl) {
  const walk = await Assets.load(walkUrl);
  const idle = await Assets.load(idleUrl);
  const cell = 16;
  const walkFrames = {}, idleFrames = {};
  DIRS.forEach((d, c) => {
    walkFrames[d] = [0, 1, 2, 3].map((r) => new Texture({ source: walk.source, frame: new Rectangle(c * cell, r * cell, cell, cell) }));
    idleFrames[d] = [new Texture({ source: idle.source, frame: new Rectangle(c * cell, 0, cell, cell) })];
  });
  const sprite = new AnimatedSprite(idleFrames.down);
  sprite.anchor.set(0.5, 1);
  sprite.animationSpeed = 0.15;
  const view = new Container();
  view.addChild(sprite);

  const p = {
    view, x: 0, y: 0, dir: 'down', moving: false, path: null,
    place(x, y) { p.x = x; p.y = y; p.sync(); },
    sync() { view.position.set(Math.round(p.x), Math.round(p.y)); view.zIndex = p.y; },
    tile(T) { return { x: Math.floor(p.x / T), y: Math.floor((p.y - 2) / T) }; },
    face(dir, moving) {
      if (dir === p.dir && moving === p.moving) return;
      p.dir = dir; p.moving = moving;
      sprite.textures = moving ? walkFrames[dir] : idleFrames[dir];
      if (moving) sprite.play(); else sprite.stop();
    },
    update(dt, input, map) {
      let vx = input.x, vy = input.y;
      if (vx || vy) p.path = null; // keys cancel a tap path
      else if (p.path?.length) {
        const T = map.tile, n = p.path[0];
        const tx = n.x * T + T / 2, ty = n.y * T + T - 3;
        const dx = tx - p.x, dy = ty - p.y, dist = Math.hypot(dx, dy);
        if (dist < 1.5) { p.path.shift(); if (!p.path.length) p.path = null; }
        else { vx = dx / dist; vy = dy / dist; }
      }
      const len = Math.hypot(vx, vy);
      if (len) { vx /= len; vy /= len; }
      p.move(vx * SPEED * dt, 0, map);
      p.move(0, vy * SPEED * dt, map);
      if (len) p.face(Math.abs(vx) > Math.abs(vy) ? (vx > 0 ? 'right' : 'left') : (vy > 0 ? 'down' : 'up'), true);
      else p.face(p.dir, false);
      p.sync();
    },
    move(dx, dy, map) {
      const nx = p.x + dx, ny = p.y + dy;
      if (!hits(nx, ny, map)) { p.x = nx; p.y = ny; }
    },
  };
  return p;
}

function hits(x, y, map) {
  const T = map.tile;
  const l = x - FEET.w / 2, r = x + FEET.w / 2 - 0.01, t = y - FEET.h, b = y - 0.01;
  if (l < 0 || t < 0 || r >= map.width || b >= map.height) return true;
  for (let ty = Math.floor(t / T); ty <= Math.floor(b / T); ty++)
    for (let tx = Math.floor(l / T); tx <= Math.floor(r / T); tx++)
      if (map.solid[ty][tx]) return true;
  return false;
}
