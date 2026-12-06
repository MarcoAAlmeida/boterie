import { GAME, HAMSTER, HIPPO, LEVEL } from './config.js';

// The rulebook. Pure: no PixiJS, no browser. step(state, inputs, dt) moves the game one tick.
// The same file can later run on a server for online play; today the browser runs it.
// An input is { left, right, run, jump, jumpHeld, net } (jump and net: true for one step).

export function makeLevel(L = LEVEL) {
  const solids = [];
  for (const x of L.crates) solids.push({ kind: 'crate', x, y: L.floor - L.crate.h, w: L.crate.w, h: L.crate.h });
  // a shelf stands on legs: the solid part starts `gap` above the floor
  for (const x of L.shelves) solids.push({ kind: 'shelf', x, y: L.floor - L.shelf.gap - L.shelf.h, w: L.shelf.w, h: L.shelf.h });
  return { width: L.width, floor: L.floor, spawn: L.spawn, exit: { ...L.exit, y: L.floor - L.exit.h }, solids };
}

const actor = (x, floor, spec) => ({
  x, y: floor, vx: 0, vy: 0, face: 1, ground: true, cut: false, w: spec.w, h: spec.h,
  swing: -1, swingId: 0, cool: 0, // the net (hippo only)
  stamina: spec.stamina?.max ?? 0, tired: false, running: false,
});

export function newGame(level) {
  return {
    t: 0, left: GAME.time, status: 'play', level,
    hippo: actor(level.spawn.hippo, level.floor, HIPPO),
    hamster: actor(level.spawn.hamster, level.floor, HAMSTER),
  };
}

const approach = (v, to, d) => (v < to ? Math.min(v + d, to) : Math.max(v - d, to));
const overlapX = (a, s) => a.x + a.w / 2 > s.x && a.x - a.w / 2 < s.x + s.w;

function move(a, inp, spec, level, dt) {
  const dir = (inp.right ? 1 : 0) - (inp.left ? 1 : 0);
  // sprinting uses stamina (if this character has any)
  let run = inp.run && dir !== 0;
  if (spec.stamina) {
    const st = spec.stamina;
    if (a.stamina <= 0) a.tired = true; // out of breath: no sprint until half recovered
    else if (a.stamina >= st.max * st.recover) a.tired = false;
    if (run && !a.tired) a.stamina = Math.max(0, a.stamina - st.drain * dt);
    else { run = false; a.stamina = Math.min(st.max, a.stamina + st.regain * dt); }
  }
  a.running = run;
  let top = dir * (run ? spec.run : spec.walk);
  if (a.swing >= 0) top *= spec.net.slow;
  a.vx = approach(a.vx, top, (a.ground ? spec.accel : spec.air) * dt);
  if (dir && a.swing < 0) a.face = dir;

  if (inp.jump && a.ground) { a.vy = -spec.jump; a.ground = false; a.cut = false; }
  if (!inp.jumpHeld && a.vy < 0 && !a.cut) { a.vy *= spec.cut; a.cut = true; } // let go early: lower jump
  a.vy = Math.min(a.vy + spec.gravity * dt, spec.maxFall);

  // sideways: the room's ends and the sides of crates and shelves
  a.x += a.vx * dt;
  for (const s of level.solids) {
    if (!overlapX(a, s) || a.y <= s.y + 0.5 || a.y - a.h >= s.y + s.h) continue;
    if (a.vx > 0 || (a.vx === 0 && a.x < s.x + s.w / 2)) a.x = s.x - a.w / 2; else a.x = s.x + s.w + a.w / 2;
    a.vx = 0;
  }
  a.x = Math.max(a.w / 2, Math.min(level.width - a.w / 2, a.x));

  // up and down: land on tops, bump heads on undersides, the floor
  const was = a.y;
  a.y += a.vy * dt;
  a.ground = false;
  for (const s of level.solids) {
    if (!overlapX(a, s)) continue;
    if (a.vy >= 0 && was <= s.y + 0.5 && a.y >= s.y) { a.y = s.y; a.vy = 0; a.ground = true; }
    else if (a.vy < 0 && was - a.h >= s.y + s.h && a.y - a.h < s.y + s.h) { a.y = s.y + s.h + a.h; a.vy = 0; }
  }
  if (a.y >= level.floor) { a.y = level.floor; a.vy = 0; a.ground = true; }
}

// the net's catching box right now, or null
export function netBox(h) {
  const n = HIPPO.net;
  if (h.swing < n.hitFrom || h.swing > n.hitTo) return null;
  const front = h.x + h.face * (h.w / 2 - 6);
  return { x: h.face > 0 ? front : front - n.reach, y: h.y - n.height, w: n.reach, h: n.height };
}

export function step(s, inputs, dt) {
  if (s.status !== 'play') return s;
  const { hippo: p, hamster: m, level } = s;
  s.t += dt;
  s.left = Math.max(0, s.left - dt);

  // the net: start a swing, run it, cool down
  if (inputs.hippo.net && p.swing < 0 && p.cool <= 0) { p.swing = 0; p.swingId++; }
  if (p.swing >= 0) {
    p.swing += dt;
    if (p.swing >= HIPPO.net.time) { p.swing = -1; p.cool = HIPPO.net.cool; }
  } else p.cool = Math.max(0, p.cool - dt);

  move(p, inputs.hippo, HIPPO, level, dt);
  move(m, inputs.hamster, HAMSTER, level, dt);

  const n = netBox(p);
  if (n && m.x + m.w / 2 > n.x && m.x - m.w / 2 < n.x + n.w && m.y > n.y && m.y - m.h < n.y + n.h) s.status = 'caught';
  else if (m.ground && Math.abs(m.x - level.exit.x) < level.exit.w / 2 - 10) s.status = 'escaped';
  else if (s.left <= 0) s.status = 'closing';
  return s;
}
