import { Application, Container, Graphics, Text } from 'pixi.js';
import { HamsterAI } from './ai.js';
import { Band } from './band.js';
import { BAND, HIPPO, STEP, VIEW } from './config.js';
import { Input } from './input.js';
import { fit, goFullscreen, pointerToGame, portrait } from './screen.js';
import { makeLevel, netBox, newGame, step } from './sim.js';

// Step 1: placeholder shapes (no sprites yet). You are the hippo; the computer plays the hamster.
// sim.js decides everything; this file only draws the state and moves the camera.

const app = new Application();
await app.init({ width: VIEW.width, height: VIEW.height, background: '#0d1530', antialias: true });
document.getElementById('game').appendChild(app.canvas);
globalThis.__PIXI_APP__ = app;

const level = makeLevel();
const PARALLAX = 0.5;

// --- the shop at night ---------------------------------------------------------------------
const back = new Graphics(); // far wall with windows, moves at half speed
for (let x = 0; x < level.width * PARALLAX + VIEW.maxWidth; x += 320) {
  back.roundRect(x + 60, 70, 180, 150, 6).fill(0x163a6b).stroke({ color: 0x5fd0ff, width: 3, alpha: 0.5 });
  back.rect(x + 148, 70, 4, 150).fill({ color: 0x5fd0ff, alpha: 0.4 });
  back.circle(x + 290, 60, 10).fill(0xffb347); // a warm lamp
  back.circle(x + 290, 60, 26).fill({ color: 0xffb347, alpha: 0.15 });
}
const shop = new Graphics();
shop.rect(0, 0, level.width, level.floor).fill({ color: 0x0f2147, alpha: 0.35 });
shop.rect(0, level.floor, level.width, 200).fill(0x1b2b55); // the floor
shop.rect(0, level.floor, level.width, 4).fill(0x5fd0ff);
for (let x = 0; x < level.width; x += 140) shop.rect(x, level.floor + 4, 2, 200).fill({ color: 0x0d1530, alpha: 0.6 });
for (const s of level.solids) {
  if (s.kind === 'crate') {
    shop.rect(s.x, s.y, s.w, s.h).fill(0x8a5a3c).stroke({ color: 0x3b2418, width: 2 });
    shop.moveTo(s.x, s.y).lineTo(s.x + s.w, s.y + s.h).stroke({ color: 0x3b2418, width: 2 });
  } else { // a shelf on legs: cages and aquariums on it
    shop.rect(s.x + 6, s.y + s.h, 8, level.floor - s.y - s.h).fill(0x3b2a52);
    shop.rect(s.x + s.w - 14, s.y + s.h, 8, level.floor - s.y - s.h).fill(0x3b2a52);
    shop.rect(s.x, s.y, s.w, s.h).fill(0x2a2350).stroke({ color: 0x8f7bd8, width: 3 });
    shop.rect(s.x + 12, s.y + 14, 64, 44).fill({ color: 0x5fd0ff, alpha: 0.35 }).stroke({ color: 0x5fd0ff, width: 2 });
    shop.roundRect(s.x + 96, s.y + 10, 60, 52, 20).stroke({ color: 0xffd27f, width: 3 });
    shop.rect(s.x, s.y + s.h - 10, s.w, 10).fill(0x8f7bd8);
  }
}
const ex = level.exit; // the shop's front door: the hamster's way out
shop.rect(ex.x - ex.w / 2, ex.y, ex.w, ex.h).fill(0x0a2f1f).stroke({ color: 0x45e08a, width: 4 });
shop.rect(ex.x - ex.w / 2 + 10, ex.y + 12, ex.w - 20, 60).fill({ color: 0x7ff0ff, alpha: 0.4 });
const sign = new Text({ text: 'EXIT', style: { fontFamily: 'system-ui', fontWeight: 'bold', fontSize: 18, fill: 0x45e08a } });
sign.anchor.set(0.5, 1); sign.position.set(ex.x, ex.y - 6);

// --- the two of them (placeholders until the sprites) --------------------------------------
const hippoG = new Graphics();
const netG = new Graphics();
const hamsterG = new Graphics();
const hitG = new Graphics(); // H: show the boxes
hitG.visible = false;

function drawHippo(p) {
  const g = hippoG.clear(), f = p.face, x = p.x, y = p.y, w = p.w, h = p.h;
  g.roundRect(x - w / 2, y - h, w, h, 26).fill(0xa98bd8); // body
  g.roundRect(x - w / 2, y - h * 0.55, w, h * 0.5, 14).fill(0x4f7fc0); // overalls
  g.rect(x - w / 2 + 4, y - h * 0.62, w - 8, 10).fill(0xd9eefc); // stripes
  g.ellipse(x + f * (w / 2 - 6), y - h + 34, 22, 17).fill(0xf6b8c4); // snout
  g.circle(x + f * 6, y - h + 18, 4).fill(0x1b1b2b); // eye
  g.circle(x - f * 10, y - h + 4, 7).fill(0xa98bd8); // ear
  g.rect(x - w / 2 + 6, y - 10, 24, 10).fill(0x2fc4a8); g.rect(x + w / 2 - 30, y - 10, 24, 10).fill(0x2fc4a8); // sneakers
  // the net: held up, swung down in front during a swing
  const n = HIPPO.net;
  const k = p.swing < 0 ? 0 : Math.min(1, p.swing / n.hitTo);
  const ang = -1.35 + k * 1.75; // radians from "forward": up at rest, down at the end of the swing
  const hx = x + f * (w / 2 - 4), hy = y - h * 0.55;
  const ex2 = hx + f * Math.cos(ang) * 95, ey = hy + Math.sin(ang) * 95;
  netG.clear().moveTo(hx, hy).lineTo(ex2, ey).stroke({ color: 0xc8a27a, width: 5 });
  netG.circle(ex2 + f * Math.cos(ang) * 20, ey + Math.sin(ang) * 20, 22).fill({ color: 0xffffff, alpha: 0.12 }).stroke({ color: 0xe8e0d0, width: 3 });
}

function drawHamster(m) {
  const g = hamsterG.clear(), f = m.face, x = m.x, y = m.y, w = m.w, h = m.h;
  g.circle(x - f * 6, y - h - 2, 6).fill(0xf2a65a); // ear
  g.roundRect(x - w / 2, y - h, w, h, 13).fill(0xf2a65a); // body
  g.roundRect(x - w / 2, y - h * 0.55, w, h * 0.45, 8).fill(0xd8312f); // red hoodie
  g.roundRect(x - f * (w / 2 + 6) - 6, y - h * 0.7, 12, 14, 4).fill(0xe0b13a); // backpack
  g.circle(x + f * 7, y - h + 10, 3).fill(0x1b1b2b); // eye
  g.circle(x + f * 4, y - h + 17, 4).fill({ color: 0xff9aa8, alpha: 0.8 }); // cheek
  if (state.status === 'play' && ai.pause > 0) g.circle(x + f * 15, y - h * 0.45, 3).fill(0xf7e07a); // a seed
}

const world = new Container();
world.addChild(shop, sign, hamsterG, hippoG, netG, hitG);
const band = new Band();
const shade = new Graphics().rect(0, 0, VIEW.maxWidth, VIEW.height).fill({ color: 0x0d1530, alpha: 0.75 });
const msg = new Text({ text: '', style: { fontFamily: 'system-ui', fontWeight: 'bold', fontSize: 22, fill: 0xbfe9ff, align: 'center', lineHeight: 30 } });
msg.anchor.set(0.5);
app.stage.addChild(back, world, band.view, shade, msg);

// --- game state ---------------------------------------------------------------------------
let state, ai, phase = 'title'; // title -> play -> over -> play ...
const restart = () => { state = newGame(level); ai = new HamsterAI(); phase = 'play'; };
restart(); phase = 'title';

const input = new Input(app.canvas, pointerToGame(app.canvas, VIEW), band);
input.onTap = () => {
  if (phase === 'play') return false;
  if (phase === 'over' && state.t > 0 && performance.now() - overAt < 800) return true; // don't skip the result by accident
  restart();
  return true;
};
let overAt = 0;
addEventListener('pointerup', () => { if (phase !== 'title') goFullscreen(); });
addEventListener('keydown', (e) => { if (e.code === 'KeyH') hitG.visible = !hitG.visible; });

let camX = 0;
const camera = (snap) => {
  const want = Math.max(0, Math.min(level.width - VIEW.width, state.hippo.x - VIEW.width * 0.4));
  camX = snap ? want : camX + (want - camX) * 0.12;
  world.x = -Math.round(camX);
  back.x = -Math.round(camX * PARALLAX);
};
const layout = () => { band.layout(VIEW); msg.position.set(VIEW.width / 2, (VIEW.height - BAND) / 2); };
fit(app, VIEW, () => { layout(); camera(true); });
globalThis.__game = { app, get state() { return state; }, get ai() { return ai; }, input, band };

const RESULT = {
  caught: 'Got him! 🎉\nThe hamster is back in the pocket.',
  escaped: 'He got away! 🐹💨\nOut the front door...',
  closing: 'Closing time!\nThe hamster hid until the lights went out.',
};

let acc = 0;
app.ticker.add((ticker) => {
  if (phase === 'play' && !portrait()) {
    acc += Math.min(ticker.deltaMS / 1000, 0.1);
    while (acc >= STEP) {
      step(state, { hippo: input.read(STEP), hamster: ai.think(state, STEP) }, STEP);
      acc -= STEP;
      if (state.status !== 'play') { phase = 'over'; overAt = performance.now(); acc = 0; break; }
    }
  }
  drawHippo(state.hippo);
  drawHamster(state.hamster);
  if (hitG.visible) {
    const b = (a) => hitG.rect(a.x - a.w / 2, a.y - a.h, a.w, a.h);
    hitG.clear(); b(state.hippo).stroke({ color: 0xff0, width: 1 }); b(state.hamster).stroke({ color: 0xff0, width: 1 });
    const n = netBox(state.hippo); if (n) hitG.rect(n.x, n.y, n.w, n.h).stroke({ color: 0xf00, width: 2 });
  }
  camera(false);

  const s = state, m = s.hamster, p = s.hippo;
  const secs = Math.ceil(s.left);
  const gap = Math.round(Math.abs(m.x - p.x) / 10);
  band.count.text = `⏰ ${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}   🐹 ${gap} m   🚪 ${Math.round(Math.abs(s.level.exit.x - m.x) / 10)} m`;
  band.say.text = phase === 'play' ? (m.running ? 'He spotted you, he is running!' : ai.pause > 0 ? 'He stopped for a seed...' : '') : '';
  shade.visible = msg.visible = phase !== 'play';
  if (phase === 'title') msg.text = 'pet-chase\n\nThe hamster slipped out of your pocket!\nCatch him with the net before he reaches the door.\n\n◀ ▶ walk (hold: run) · NET swings · JUMP jumps\nkeys: A/D or arrows, Shift run, Space jump, J net\n\ntap or press a key to start';
  if (phase === 'over') msg.text = `${RESULT[s.status]}\n\ntap or press a key to play again`;
});
