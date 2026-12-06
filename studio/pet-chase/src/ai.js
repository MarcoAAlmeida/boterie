import { AI } from './config.js';

// The computer's hamster. It only produces an input, exactly like a player's keys would, so a
// second human (or the server) can take its place later without touching the rulebook.
export class HamsterAI {
  constructor(rand = Math.random) {
    this.rand = rand;
    this.pause = 0; // nibbling a seed while > 0
    this.nextPause = this.between(AI.every);
    this.seen = 0; // how long the hippo has been close
    this.hold = 0; // keep the jump key down for a higher hop
    this.lastSwing = 0; // the hippo's swing he already reacted to
    this.juke = 0; // doubling back under the hippo while > 0
  }

  between([a, b]) { return a + this.rand() * (b - a); }

  think(s, dt) {
    const m = s.hamster, p = s.hippo, L = s.level;
    const goal = Math.sign(L.exit.x - m.x) || 1;
    const d = m.x - p.x;
    const dist = Math.abs(d);
    const behind = Math.sign(d) === goal; // the hippo is chasing from behind (not in the way)
    const inp = { left: false, right: false, run: false, jump: false, jumpHeld: false, net: false };

    this.seen = dist < AI.alert ? this.seen + dt : 0;
    const alarmed = this.seen > AI.react;
    let dir = goal;
    let run = alarmed;

    // calm: amble toward the exit, stop now and then for a seed
    if (!alarmed) {
      this.nextPause -= dt;
      if (this.pause > 0) { this.pause -= dt; dir = 0; }
      else if (this.nextPause <= 0 && dist > AI.safe) { this.pause = this.between(AI.nibble); this.nextPause = this.between(AI.every); }
    } else this.pause = 0;

    // the hippo stands between him and the exit: back off while the net swings, then dash past
    if (!behind && dist < AI.block && p.swing >= 0) { dir = -goal; run = true; }

    // tired with the hippo right behind: double back under his legs (the net only catches in front)
    if (this.juke > 0) { this.juke -= dt; dir = -goal; run = true; }
    else if (behind && m.tired && dist < AI.juke.near && p.swing < 0 && m.ground && this.rand() < AI.juke.chance * dt) this.juke = AI.juke.time;

    // a new swing close behind him: sometimes he jumps over the net
    if (behind && dist < AI.dodge && p.swingId !== this.lastSwing) {
      this.lastSwing = p.swingId;
      if (m.ground && this.rand() < AI.dodgeChance) { inp.jump = true; this.hold = 0.25; }
    }

    // hop over a crate just ahead
    if (dir && m.ground) {
      const ahead = m.x + dir * (m.w / 2 + AI.look);
      for (const c of L.solids) {
        if (c.kind === 'crate' && ahead > c.x && ahead < c.x + c.w && m.y > c.y) { inp.jump = true; this.hold = 0.3; }
      }
    }

    if (this.hold > 0) { this.hold -= dt; inp.jumpHeld = true; }
    inp.left = dir < 0; inp.right = dir > 0; inp.run = run;
    return inp;
  }
}
