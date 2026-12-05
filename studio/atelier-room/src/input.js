import { TAP } from './config.js';

// Touch and mouse: tap a spot = walk there, double tap or hold = run there, tap above her head = jump
// (hold the jump tap for a higher jump). Keyboard for desktop testing: arrows or A/D walk, with
// Shift run, Space / Up / W jump.
// The game reads it once per physics step: move (a target x, or a direction), jump, jumpHeld.
export class Input {
  constructor(canvas, view, toWorld) {
    this.canvas = canvas;
    this.view = view;
    this.toScreen = toWorld; // (clientX, clientY) -> {x, y} in screen pixels (0-960, 0-540)
    this.camX = 0; // set by main: the camera's left edge in the world
    this.tia = null; // set by main: {x, y, top} so a tap knows if it is above her
    this.target = null; // x she walks or runs to
    this.run = false;
    this.jump = false; // true for one step
    this.jumpHeld = false;
    this.any = false; // any input this step (wakes her from an idle extra)
    this.keys = new Set();
    this.press = null; // the pointer that moves her: {id, t, x, y, running}
    this.jumpId = null; // the pointer that jumped (held = higher jump)
    this.lastTap = { t: -1, x: 0 };
    this.time = 0;
    this.onFirst = null; // called by the first tap instead of moving her
    this.ignore = null; // (p) -> true for taps on HUD buttons

    canvas.addEventListener('pointerdown', (e) => this.down(e));
    addEventListener('pointermove', (e) => this.moveTo(e));
    addEventListener('pointerup', (e) => this.up(e));
    addEventListener('pointercancel', (e) => this.up(e));
    addEventListener('keydown', (e) => {
      if (!['ArrowLeft', 'ArrowRight', 'KeyA', 'KeyD', 'ShiftLeft', 'ShiftRight', 'Space', 'ArrowUp', 'KeyW'].includes(e.code)) return;
      e.preventDefault();
      if (['Space', 'ArrowUp', 'KeyW'].includes(e.code) && !e.repeat) this.jump = true;
      this.keys.add(e.code);
      this.any = true;
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => { this.keys.clear(); this.press = null; this.jumpId = null; });
  }

  down(e) {
    e.preventDefault();
    if (this.onFirst) { const f = this.onFirst; this.onFirst = null; f(); return; } // "tap to start"
    const sp = this.toScreen(e.clientX, e.clientY);
    if (this.ignore?.(sp)) return; // a HUD button
    const p = { x: sp.x + this.camX, y: sp.y }; // the spot in the room
    this.any = true;
    const t = this.tia;
    if (t && Math.abs(p.x - t.x) < TAP.aboveX && p.y < t.top - TAP.aboveY) { // above her head: jump
      this.jump = true;
      this.jumpId = e.pointerId;
      return;
    }
    const double = this.time - this.lastTap.t < TAP.double && Math.abs(p.x - this.lastTap.x) < 120;
    this.lastTap = { t: this.time, x: p.x };
    this.press = { id: e.pointerId, t: this.time, sx: sp.x }; // screen x: the target follows the finger as the camera moves
    this.target = p.x;
    this.run = double;
  }

  moveTo(e) {
    if (this.press && e.pointerId === this.press.id) this.press.sx = this.toScreen(e.clientX, e.clientY).x;
  }

  up(e) {
    if (e.pointerId === this.jumpId) this.jumpId = null;
    if (this.press && e.pointerId === this.press.id) this.press = null; // the target stays: she finishes the trip
  }

  // called once per physics step, before the game reads the input
  step(dt) {
    this.time += dt;
    if (this.press) {
      if (this.time - this.press.t > TAP.hold) this.run = true; // held: run, following the finger
      this.target = this.press.sx + this.camX;
    }
    const left = this.keys.has('ArrowLeft') || this.keys.has('KeyA');
    const right = this.keys.has('ArrowRight') || this.keys.has('KeyD');
    this.keyDir = right - left;
    if (this.keyDir) { this.target = null; this.run = this.keys.has('ShiftLeft') || this.keys.has('ShiftRight'); }
    this.jumpHeld = this.jumpId !== null || this.keys.has('Space') || this.keys.has('ArrowUp') || this.keys.has('KeyW');
  }

  // where she wants to go: -1, 0 or 1, given her x
  dir(x, arrive) {
    if (this.keyDir) return this.keyDir;
    if (this.target === null) return 0;
    const d = this.target - x;
    if (Math.abs(d) <= arrive) { if (!this.press) this.target = null; return 0; }
    return Math.sign(d);
  }

  stop() { this.target = null; this.run = false; this.press = null; } // also lets go of a held finger

  endStep() { this.jump = false; this.any = false; }
}
