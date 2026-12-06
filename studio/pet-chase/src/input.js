// The player's controls, turned into one input per step for the rulebook:
// { left, right, run, jump, jumpHeld, net }.
// - Touch: the band's buttons. Hold ◀ or ▶ to walk, keep holding to run (or double-tap and hold).
//   NET swings the net, JUMP jumps (hold: higher). Several fingers at once work.
// - Keyboard: arrows or A/D walk, Shift runs, Space / W / Up jump, J / K / X / Enter swing the net.
const TAP = { double: 0.3, holdRun: 0.6 };
const KEYS = {
  left: ['ArrowLeft', 'KeyA'], right: ['ArrowRight', 'KeyD'], run: ['ShiftLeft', 'ShiftRight'],
  jump: ['Space', 'ArrowUp', 'KeyW'], net: ['KeyJ', 'KeyK', 'KeyX', 'Enter'],
};
const ALL = Object.values(KEYS).flat();

export class Input {
  constructor(canvas, toScreen, band) {
    this.toScreen = toScreen; this.band = band;
    this.keys = new Set();
    this.pad = new Map(); // pointerId -> band button id
    this.since = { left: 0, right: 0 }; this.padRun = false; this.last = { id: null, t: -1 };
    this.jump = false; this.net = false; // true for one step
    this.time = 0;
    this.onTap = null; // set by main: a tap or key that isn't a control (start, play again)

    canvas.addEventListener('pointerdown', (e) => this.down(e));
    addEventListener('pointermove', (e) => this.slide(e));
    addEventListener('pointerup', (e) => this.up(e));
    addEventListener('pointercancel', (e) => this.up(e));
    addEventListener('keydown', (e) => {
      if (!ALL.includes(e.code)) return;
      e.preventDefault();
      if (!e.repeat) {
        if (this.onTap?.()) return;
        if (KEYS.jump.includes(e.code)) this.jump = true;
        if (KEYS.net.includes(e.code)) this.net = true;
      }
      this.keys.add(e.code);
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => { this.keys.clear(); for (const id of this.pad.values()) band.press(id, false); this.pad.clear(); });
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
  }

  down(e) {
    e.preventDefault();
    if (this.onTap?.()) return;
    const b = this.band.hit(this.toScreen(e.clientX, e.clientY));
    if (!b) return;
    this.pad.set(e.pointerId, b.id);
    this.band.press(b.id, true);
    if (b.id === 'jump') this.jump = true;
    else if (b.id === 'net') this.net = true;
    else {
      this.padRun = this.last.id === b.id && this.time - this.last.t < TAP.double;
      this.last = { id: b.id, t: this.time };
      this.since[b.id] = this.time;
    }
  }

  // a thumb sliding from ◀ to ▶ switches with it
  slide(e) {
    const id = this.pad.get(e.pointerId);
    if (id !== 'left' && id !== 'right') return;
    const b = this.band.hit(this.toScreen(e.clientX, e.clientY));
    const now = b && (b.id === 'left' || b.id === 'right') ? b.id : null;
    if (now === id) return;
    this.band.press(id, false);
    if (now) { this.pad.set(e.pointerId, now); this.band.press(now, true); this.since[now] = this.time; }
    else this.pad.delete(e.pointerId);
  }

  up(e) {
    const id = this.pad.get(e.pointerId);
    if (id) { this.band.press(id, false); this.pad.delete(e.pointerId); }
  }

  // one step's input for the rulebook; clears the one-step presses
  read(dt) {
    this.time += dt;
    const held = new Set(this.pad.values());
    const has = (k) => KEYS[k].some((c) => this.keys.has(c));
    const left = has('left') || held.has('left');
    const right = has('right') || held.has('right');
    const padDir = held.has('right') - held.has('left');
    const padRun = padDir !== 0 && (this.padRun || this.time - this.since[padDir > 0 ? 'right' : 'left'] > TAP.holdRun);
    const inp = { left, right, run: has('run') || padRun, jump: this.jump, jumpHeld: has('jump') || held.has('jump'), net: this.net };
    this.jump = false; this.net = false;
    return inp;
  }
}
