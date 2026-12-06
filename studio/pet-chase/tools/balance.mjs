// Balance check: a chasing bot (sees the hamster 0.25 s late, like a person) plays N games.
// Usage: node tools/balance.mjs   (N=50, TRACE=1 for one traced game)
const base = new URL('../src/', import.meta.url).href;
const { makeLevel, newGame, step } = await import(base + 'sim.js');
const { HamsterAI } = await import(base + 'ai.js');
const { STEP } = await import(base + 'config.js');
const res = {}; const times = [];
for (let g = 0; g < (process.env.N|0 || 200); g++) { let k = 0;
  const lv = makeLevel(), s = newGame(lv), ai = new HamsterAI();
  let hold = 0; const past = [];
  while (s.status === 'play') {
    const p = s.hippo; past.push(s.hamster.x); const mx = past.length > 15 ? past.shift() : past[0]; const m = s.hamster, d = mx - p.x; // a human sees him ~0.25 s late
    const inp = { left: d < -20, right: d > 20, run: true, jump: false, jumpHeld: hold > 0, net: false };
    const dir = Math.sign(d) || 1;
    const ahead = p.x + dir * (p.w / 2 + 30);
    if (p.ground && lv.solids.some((c) => ahead > c.x && ahead < c.x + c.w && p.y > c.y)) { inp.jump = true; hold = 0.4; inp.jumpHeld = true; }
    if (Math.abs(d) < 110 && Math.sign(d) === p.face) inp.net = Math.random() < 0.3;
    hold -= STEP;
    if (process.env.TRACE && k++ % 15 === 0) console.log(s.t.toFixed(1), Math.round(p.x), Math.round(p.y), Math.round(m.x), m.running, m.stamina.toFixed(1), m.tired, p.swing.toFixed(2), Math.round(m.y), Math.round(m.vx));
    step(s, { hippo: inp, hamster: ai.think(s, STEP) }, STEP);
  }
  res[s.status] = (res[s.status] || 0) + 1; times.push(s.t);
}
times.sort((a, b) => a - b);
console.log(res, 'median t', times[100].toFixed(1), 'min', times[0].toFixed(1), 'max', times[199].toFixed(1));
