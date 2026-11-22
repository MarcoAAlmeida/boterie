import { Application, Assets, Container, Graphics, TextureSource } from 'pixi.js';
import { STEP, VIEW } from './config.js';
import { Input } from './input.js';
import { Level } from './level.js';
import { Player } from './player.js';

TextureSource.defaultOptions.scaleMode = 'nearest'; // pixel art: no smoothing

const app = new Application();
await app.init({ width: VIEW.width, height: VIEW.height, background: '#6fa8d6', antialias: false, roundPixels: true });
document.getElementById('game').appendChild(app.canvas);
globalThis.__PIXI_APP__ = app; // PixiJS DevTools extension finds the app here
globalThis.__PIXI_DEVTOOLS__ = { app };

const [sheet, levelData] = await Promise.all([
  Assets.load('atlas/jah.json'),
  fetch('levels/level1.json').then((r) => r.json()),
]);

const level = new Level(levelData);
const world = new Container(); // everything that scrolls
app.stage.addChild(world);

// a simple far background: stripes that scroll slower (parallax)
const far = new Graphics();
for (let i = 0; i < 40; i++) far.rect(i * 60, 150 + (i % 3) * 20, 40, 200).fill(0x5b8fbf);
app.stage.addChildAt(far, 0);

world.addChild(level.view);
const input = new Input();
const player = new Player(sheet, level);
world.addChild(player.view);
globalThis.__game = { app, level, player, input }; // for the browser console and tests

const stateEl = document.getElementById('state');
let acc = 0;
let debug = false;

app.ticker.add((ticker) => {
  acc += Math.min(ticker.deltaMS / 1000, 0.1);
  while (acc >= STEP) {
    if (input.pressed('debug')) player.hitbox.visible = debug = !debug;
    player.update(input);
    if (player.y > level.heightPx + 200) player.respawn(); // fell into a pit
    input.endStep();
    acc -= STEP;
  }
  player.render();
  // camera: follow the player, clamp to the level
  const cx = Math.max(0, Math.min(level.widthPx - VIEW.width, player.x - VIEW.width / 2));
  const cy = Math.max(0, Math.min(level.heightPx - VIEW.height, player.y - VIEW.height * 0.6));
  world.position.set(-Math.round(cx), -Math.round(cy));
  far.x = -Math.round(cx * 0.3);
  stateEl.textContent = player.state;
});
