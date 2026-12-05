import { Application, Assets, Container, Graphics, Text, TextureSource } from 'pixi.js';
import { STEP, VIEW } from './config.js';
import { Input } from './input.js';
import { fromTiled, PARALLAX, Room } from './room.js';
import { fit, goFullscreen, isIOS, pointerToGame, portrait, standalone } from './screen.js';
import { Tia } from './tia.js';

TextureSource.defaultOptions.scaleMode = 'nearest'; // pixel art: no smoothing

const app = new Application();
await app.init({ width: VIEW.width, height: VIEW.height, background: '#f7e3d4', antialias: false, roundPixels: true });
document.getElementById('game').appendChild(app.canvas);
globalThis.__PIXI_APP__ = app; // PixiJS DevTools extension finds the app here

// Tia's frames: packed spritesheets (studio/scripts/room_frames.py); anims.json lists the animations
const { pages, anims: list } = await fetch('tia/anims.json').then((r) => r.json());
const sheets = await Promise.all(Array.from({ length: pages }, (_, i) => Assets.load(`tia/atlas-${i}.json`)));
const textures = Object.assign({}, ...sheets.map((s) => s.textures));
const anims = {};
for (const [name, a] of Object.entries(list)) {
  anims[name] = { ...a, textures: Array.from({ length: a.frames }, (_, i) => textures[`${name}/${String(i).padStart(2, '0')}`]) };
}

// the room: a Tiled map (public/maps/room.tmj); see room.js
const room = new Room(fromTiled(await fetch('maps/room.tmj').then((r) => r.json())), VIEW);
const tia = new Tia(anims, room);
const world = new Container(); // everything in the room; the camera moves it
world.addChild(room.view, tia.view);
app.stage.addChild(room.back, world);
let camX = 0;
const camera = (snap) => {
  // keep her in the middle of the screen, clamped to the room's ends; ease toward it
  const want = Math.max(0, Math.min(room.width - VIEW.width, tia.x - VIEW.width / 2));
  camX = snap ? want : camX + (want - camX) * 0.12;
  world.x = -Math.round(camX);
  room.back.x = -Math.round(camX * PARALLAX);
  input.camX = camX;
};

// HUD: buttons found, and a toggle between the two wall-slide styles (to compare them)
const hud = new Container();
const pill = new Graphics().roundRect(52, 12, 110, 36, 12).fill({ color: 0x000000, alpha: 0.3 });
const count = new Text({ text: '', style: { fontFamily: 'system-ui', fontWeight: 'bold', fontSize: 18, fill: 0xffffff } });
count.position.set(66, 19);
const toggleBox = { x: 690, y: 12, w: 218, h: 36 }; // x follows the right edge (layout below)
const toggle = new Graphics().roundRect(0, 0, toggleBox.w, toggleBox.h, 12).fill({ color: 0x000000, alpha: 0.3 });
const toggleText = new Text({ text: '', style: { fontFamily: 'system-ui', fontWeight: 'bold', fontSize: 15, fill: 0xffffff } });
const msg = new Text({ text: '', style: { fontFamily: 'system-ui', fontWeight: 'bold', fontSize: 24, fill: 0x5a3d2b, align: 'center', lineHeight: 32 } });
msg.anchor.set(0.5);
const shade = new Graphics().rect(0, 0, VIEW.maxWidth, VIEW.height).fill({ color: 0xf7e3d4, alpha: 0.75 });
const layout = () => { // HUD positions for the current view width
  toggleBox.x = VIEW.width - toggleBox.w - 52;
  toggle.position.set(toggleBox.x, toggleBox.y);
  toggleText.position.set(toggleBox.x + 12, toggleBox.y + 9);
  msg.position.set(VIEW.width / 2, 250);
};
hud.addChild(pill, count, toggle, toggleText, shade, msg);
app.stage.addChild(hud);

const input = new Input(app.canvas, VIEW, pointerToGame(app.canvas, VIEW));
const inBox = (p, b) => p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h;
input.ignore = (p) => {
  if (!inBox(p, toggleBox)) return false;
  tia.slideStyle = tia.slideStyle === 'away' ? 'face' : 'away';
  return true;
};
let started = false;
input.onFirst = () => { started = true; };
addEventListener('pointerup', () => { if (started) goFullscreen(); }); // phones: fullscreen needs a finger lift
addEventListener('keydown', (e) => {
  if (!started) { started = true; input.onFirst = null; }
  if (e.code === 'KeyH') tia.hitbox.visible = !tia.hitbox.visible; // H: show the hitbox
});
globalThis.__game = { app, room, tia, input, world }; // for the browser console and tests
fit(app, VIEW, () => { layout(); camera(true); });

const tip = isIOS && !standalone ? '\n\niPhone: Share › Add to Home Screen plays it fullscreen' : '';
let acc = 0, t = 0;
app.ticker.add((ticker) => {
  const paused = !started || portrait();
  if (!paused) {
    acc += Math.min(ticker.deltaMS / 1000, 0.1);
    while (acc >= STEP) {
      input.tia = { x: tia.x, top: tia.top };
      input.step(STEP);
      tia.update(input);
      const b = tia.box();
      for (const btn of room.buttons) { // collect on touch
        if (!btn.got && btn.x > b.x - 14 && btn.x < b.x + b.w + 14 && btn.y > b.y - 14 && btn.y < b.y + b.h + 14) {
          btn.got = true; btn.view.visible = false;
        }
      }
      input.endStep();
      acc -= STEP; t += STEP;
    }
  }
  tia.render();
  camera(false);
  room.buttons.forEach((btn) => { if (!btn.got) btn.view.y = btn.y + Math.sin(t * 3 + btn.x) * 4; });
  const got = room.buttons.filter((x) => x.got).length;
  count.text = `🔘 ${got}/${room.buttons.length}`;
  toggleText.text = `wall slide: ${tia.slideStyle === 'away' ? 'back to wall' : 'facing wall'}`;
  shade.visible = !started;
  msg.text = !started
    ? `Tia's atelier room\n\ntap a spot: walk there · double tap or hold: run\ntap above her head: jump · jump at a wall: slide, then jump again${tip}\n\ntap to start`
    : got === room.buttons.length ? 'All buttons found!' : '';
});
