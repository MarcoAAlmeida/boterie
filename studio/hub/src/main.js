// jaime hub, stage 2b: walk around the neighbourhood. Keyboard (arrows / WASD) or tap/click to
// move (A* path); doors glow when you're near, the place's name shows, and Enter/Space or a tap
// on the name opens the place's scene: its host, an ink dialogue, and a choice of starters that
// opens a fresh composition room on jaime. On the first visit jah asks for your language
// (English, Português, Español) and says hello on the plaza.
import '@fontsource/press-start-2p';
import '@fontsource/pixelify-sans';
import '@fontsource/inter';
import './theme/tokens.css';
import './hub.css';
import { Application, Container, Graphics, TextureSource } from 'pixi.js';
import { loadMap } from './hub/map.js';
import { createPlayer } from './hub/player.js';
import { findPath } from './hub/path.js';
import { createScene } from './scene/scene.js';
import { t as tr, setLang, onLang, hasChosenLang } from './i18n/lang.js';

TextureSource.defaultOptions.scaleMode = 'nearest';

const app = new Application();
await app.init({ resizeTo: window, background: '#2e222f', roundPixels: true, antialias: false });
document.getElementById('game').appendChild(app.canvas);

const map = await loadMap('maps/hub.tmj');
const player = await createPlayer('sprites/player-walk.png', 'sprites/player-idle.png');
player.place(map.spawn.x, map.spawn.y);

// characters standing on the map: you talk to them like you go through a door
const npcs = await Promise.all(map.npcs.map(async (n) => {
  const c = await createPlayer(`sprites/${n.id}-walk.png`, `sprites/${n.id}-idle.png`);
  c.place(n.x, n.y);
  const T = map.tile;
  map.solid[Math.floor((n.y - 2) / T)][Math.floor(n.x / T)] = true;
  return { ...n, character: c };
}));
// everything you can walk up to and "enter": doors, and a spot in front of each character
const spots = [
  ...map.doors.map((d) => ({ ...d, kind: 'door' })),
  ...npcs.map((n) => ({ id: n.id, label: n.label, place: n.place, kind: 'npc', npc: n,
    x: n.x - 12, y: n.y, w: 24, h: 12 })),
];

const world = new Container();
const entities = new Container();
entities.sortableChildren = true;
const glow = new Graphics();
const marker = new Graphics();
world.addChild(map.ground, glow, marker, entities);
entities.addChild(...map.props, ...npcs.map((n) => n.character.view), player.view);
app.stage.addChild(world);

// zoom: whole numbers only (crisp pixels). 3 = 48 px tiles; 2 on small screens.
let zoom = 3;
const fit = () => {
  zoom = Math.min(window.innerWidth, window.innerHeight) < 560 ? 2 : 3;
  world.scale.set(zoom);
};
fit();
window.addEventListener('resize', fit);

// ---- interface text, in the chosen language
const touch = matchMedia('(pointer: coarse)').matches;
const label = (spot) => (spot.kind === 'npc' ? spot.label : tr(`place.${spot.id}`));
function translate() {
  document.getElementById('help').textContent = tr(touch ? 'help.touch' : 'help.keys');
  document.querySelector('.scene-back').textContent = tr('back');
  activeDoor = null; // the door card refreshes on the next frame
}
onLang(translate);

// ---- input
const held = new Set();
const KEYS = { ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right' };
addEventListener('keydown', (e) => {
  if (scene.isOpen) return;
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
  if (scene.isOpen) return;
  const p = world.toLocal(e.global);
  const T = map.tile;
  const door = spots.find((d) => p.x >= d.x - T && p.x <= d.x + d.w + T && p.y >= d.y - 3 * T && p.y <= d.y + d.h);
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

// ---- doors and scenes
const hud = document.getElementById('door');
let activeDoor = null;
function nearDoor() {
  const fx = player.x, fy = player.y;
  return spots.find((d) => fx >= d.x - 4 && fx <= d.x + d.w + 4 && fy >= d.y - 2 && fy <= d.y + d.h + 8) ?? null;
}

// Choosing a starter opens a fresh composition room on jaime, the same link jaime's home page
// and Pattern Library use. Off jaime.stream (local dev) it points at the live site.
const JAIME = /(^|\.)jaime\.stream$/.test(location.hostname) ? '' : 'https://jaime.stream';
const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-';
const roomId = () => Array.from(crypto.getRandomValues(new Uint8Array(10)), (b) => ALPHABET[b & 63]).join('');
const hub = { go: (url) => location.assign(url) }; // tests replace `go`
const store = (area) => ({
  get(k) { try { return area().getItem(k); } catch { return null; } },
  set(k, v) { try { area().setItem(k, v); } catch { /* private mode: nothing remembered */ } },
  del(k) { try { area().removeItem(k); } catch { /* ignore */ } },
});
const session = store(() => sessionStorage), local = store(() => localStorage);

let lastSpot = null;
let met = local.get('hub.met') === '1'; // has jah said hello already?
const scene = createScene(document.getElementById('scene'), {
  onOpenStarter(patternId) {
    if (lastSpot) session.set('hub.return', lastSpot.id); // browser Back lands at this door
    const load = patternId === 'none' ? '' : `?load=${encodeURIComponent(patternId)}`;
    hub.go(`${JAIME}/app/composition/${roomId()}${load}`);
  },
  onLang: setLang,
  getVars: (place) => (place === 'plaza' ? { met } : {}),
});

function enter(spot) {
  held.clear();
  player.path = null;
  lastSpot = spot;
  hud.hidden = true;
  if (spot.npc) { // the character turns to face you
    const n = spot.npc, dx = player.x - n.x, dy = player.y - n.y;
    n.character.face(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up'), false);
  }
  return scene.open(spot.place).then(() => {
    activeDoor = null;
    if ((spot.place === 'plaza' || spot.place === 'hello') && !met) { met = true; local.set('hub.met', '1'); }
  });
}
hud.addEventListener('click', () => activeDoor && enter(activeDoor));

// back from a composition room: stand in front of the door you used
const back = spots.find((s) => s.id === session.get('hub.return'));
session.del('hub.return');
if (back) player.place(back.x + back.w / 2, back.y + back.h - 3);
// first visit: jah asks for your language (unless it was chosen before), then says hello
const jah = spots.find((s) => s.id === 'jah');
if (jah && !back && !met) {
  setTimeout(() => enter(hasChosenLang() ? jah : { ...jah, place: 'hello' }), 500);
}
translate();
// a page restored from the back/forward cache comes back with the scene still open
addEventListener('pageshow', (e) => { if (e.persisted) { scene.close(); held.clear(); } });

// ---- loop
let t = 0;
app.ticker.add((tk) => {
  const dt = Math.min(tk.deltaMS / 1000, 0.05);
  t += dt;
  player.update(dt, scene.isOpen ? { x: 0, y: 0 } : axis(), map);

  const d = scene.isOpen ? activeDoor : nearDoor();
  if (d !== activeDoor) {
    activeDoor = d;
    hud.hidden = !d;
    if (d) {
      hud.querySelector('.label').textContent = label(d);
      hud.querySelector('.hint').textContent = tr(`hint.${d.kind === 'npc' ? 'talk' : 'enter'}.${touch ? 'touch' : 'keys'}`);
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
globalThis.__hub = { app, map, player, world, scene, spots, hub, enter };
