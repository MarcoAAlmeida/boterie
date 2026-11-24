// jaime hub, stage 1: walk around the neighbourhood. Keyboard (arrows / WASD) or tap/click to
// move (A* path); doors glow when you're near, the place's name shows, Enter/Space or a tap on
// the name "enters" (the scene card arrives in stage 2).
import '@fontsource/press-start-2p';
import '@fontsource/inter';
import './theme/tokens.css';
import './hub.css';
import { Application, Container, Graphics, TextureSource } from 'pixi.js';
import { loadMap } from './hub/map.js';
import { createPlayer } from './hub/player.js';
import { findPath } from './hub/path.js';

TextureSource.defaultOptions.scaleMode = 'nearest';

const app = new Application();
await app.init({ resizeTo: window, background: '#2e222f', roundPixels: true, antialias: false });
document.getElementById('game').appendChild(app.canvas);

const map = await loadMap('maps/hub.tmj');
const player = await createPlayer('sprites/lion-walk.png', 'sprites/lion-idle.png');
player.place(map.spawn.x, map.spawn.y);

const world = new Container();
const entities = new Container();
entities.sortableChildren = true;
const glow = new Graphics();
const marker = new Graphics();
world.addChild(map.ground, glow, marker, entities);
entities.addChild(...map.props, player.view);
app.stage.addChild(world);

// zoom: whole numbers only (crisp pixels). 3 = 48 px tiles; 2 on small screens.
let zoom = 3;
const fit = () => {
  zoom = Math.min(window.innerWidth, window.innerHeight) < 560 ? 2 : 3;
  world.scale.set(zoom);
};
fit();
window.addEventListener('resize', fit);

// ---- input
if (matchMedia('(pointer: coarse)').matches) document.getElementById('help').textContent = 'tap to walk · walk to a glowing door';
const held = new Set();
const KEYS = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right' };
addEventListener('keydown', (e) => {
  if (KEYS[e.code]) { held.add(KEYS[e.code]); e.preventDefault(); }
  if ((e.code === 'Enter' || e.code === 'Space') && activeDoor) { enter(activeDoor); e.preventDefault(); }
});
addEventListener('keyup', (e) => KEYS[e.code] && held.delete(KEYS[e.code]));
addEventListener('blur', () => held.clear());
const axis = () => ({ x: (held.has('right') ? 1 : 0) - (held.has('left') ? 1 : 0), y: (held.has('down') ? 1 : 0) - (held.has('up') ? 1 : 0) });

// tap / click to move: tapping a door's area walks to the door
app.stage.eventMode = 'static';
app.stage.hitArea = app.screen;
app.stage.on('pointertap', (e) => {
  const p = world.toLocal(e.global);
  const T = map.tile;
  const door = map.doors.find((d) => p.x >= d.x - T && p.x <= d.x + d.w + T && p.y >= d.y - 3 * T && p.y <= d.y + d.h);
  const target = door ? { x: Math.floor((door.x + door.w / 2) / T), y: Math.floor((door.y + door.h / 2) / T) }
    : { x: Math.floor(p.x / T), y: Math.floor(p.y / T) };
  const path = findPath(map.solid, player.tile(T), target);
  if (path) {
    path.shift(); // the tile we stand on
    player.path = path;
    showMarker(target);
  }
});
let markerTime = 0;
function showMarker(t) {
  const T = map.tile;
  marker.clear().rect(t.x * T + 2, t.y * T + 2, T - 4, T - 4).stroke({ width: 1, color: 0xfbb954 });
  markerTime = 0.8;
}

// ---- doors
const hud = document.getElementById('door');
let activeDoor = null;
function nearDoor() {
  const fx = player.x, fy = player.y;
  return map.doors.find((d) => fx >= d.x - 4 && fx <= d.x + d.w + 4 && fy >= d.y - 2 && fy <= d.y + d.h + 8) ?? null;
}
function enter(door) {
  hud.querySelector('.hint').textContent = `${door.label}: the scene card comes in stage 2.`;
}
hud.addEventListener('click', () => activeDoor && enter(activeDoor));

// ---- loop
let t = 0;
app.ticker.add((tk) => {
  const dt = Math.min(tk.deltaMS / 1000, 0.05);
  t += dt;
  player.update(dt, axis(), map);

  const d = nearDoor();
  if (d !== activeDoor) {
    activeDoor = d;
    hud.hidden = !d;
    if (d) {
      hud.querySelector('.label').textContent = d.label;
      hud.querySelector('.hint').textContent = matchMedia('(pointer: coarse)').matches ? 'tap here to enter' : 'Enter to go in';
    }
  }
  // door glow: every door pulses softly, the near one brightly
  glow.clear();
  for (const door of map.doors) {
    const on = door === activeDoor;
    const a = on ? 0.7 + 0.3 * Math.sin(t * 6) : 0.35 + 0.2 * Math.sin(t * 2.5);
    glow.rect(door.x + 6, door.y + 1, door.w - 12, door.h - 3).fill({ color: on ? 0xfbff86 : 0xf9c22b, alpha: a * 0.5 })
      .stroke({ width: 1, color: on ? 0xfbff86 : 0xf9c22b, alpha: a });
  }
  if (markerTime > 0) { markerTime -= dt; marker.alpha = Math.max(0, markerTime / 0.8); }

  // camera: follow, clamp to the map, whole pixels
  const vw = app.screen.width, vh = app.screen.height;
  const mw = map.width * zoom, mh = map.height * zoom;
  let cx = vw / 2 - player.x * zoom, cy = vh / 2 - (player.y - 8) * zoom;
  cx = mw > vw ? Math.min(0, Math.max(vw - mw, cx)) : (vw - mw) / 2;
  cy = mh > vh ? Math.min(0, Math.max(vh - mh, cy)) : (vh - mh) / 2;
  world.position.set(Math.round(cx), Math.round(cy));
});

// for tests and the console
globalThis.__hub = { app, map, player, world };
