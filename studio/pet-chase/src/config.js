// All the numbers that tune the game. Units: pixels, seconds. Positions: x is the middle of a
// character, y is where its feet are (down is +y).

export const VIEW = { width: 960, height: 540, minWidth: 960, maxWidth: 1280 };
export const BAND = 110; // the control band along the bottom (band.js)
export const STEP = 1 / 60; // the rulebook (sim.js) always moves in steps of this size

export const GAME = {
  time: 75, // seconds until closing time: if he is still free then, the hamster wins
};

// the catcher (you, for now)
export const HIPPO = {
  w: 70, h: 112,
  walk: 150, run: 230, accel: 1100, air: 700,
  gravity: 2000, maxFall: 900, jump: 860, cut: 0.45,
  net: {
    time: 0.45, // one swing, start to finish
    hitFrom: 0.12, hitTo: 0.3, // the part of the swing that can catch
    reach: 90, // how far in front of his body the net scoops
    height: 70, // the net scoops low: up to this high above his feet
    slow: 0.35, // he moves at this share of his speed while swinging
    cool: 0.55, // wait after a swing before the next
  },
};

// the fugitive
export const HAMSTER = {
  w: 30, h: 34,
  walk: 130, run: 280, accel: 1600, air: 1000,
  gravity: 2000, maxFall: 900, jump: 650, cut: 0.5,
  stamina: { max: 2.4, drain: 1, regain: 1.0, recover: 0.35 }, // seconds of sprint; once empty, no sprint until back to `recover` of max
};

// how the computer plays the hamster (ai.js)
export const AI = {
  alert: 240, // the hippo this close: he notices...
  react: 0.18, // ...after this long, then sprints for the exit
  safe: 420, // he only stops to nibble seeds when the hippo is at least this far away
  nibble: [0.8, 2.2], // a nibble lasts this long (seconds, random between)
  every: [2.5, 6], // time between nibbles
  look: 26, // looks this far ahead for crates to hop over
  dodge: 150, // the hippo swings this close behind him...
  dodgeChance: 0.45, // ...he tries a jump this often
  juke: { near: 210, chance: 4, time: 0.8 }, // tired, hippo this close behind: doubles back under him (chance per second)
  block: 170, // the hippo is between him and the exit, this close: he waits for a swing, then dashes under
};

// the level for step 1: one long floor of the shop at night
export const LEVEL = {
  width: 4000,
  floor: 400,
  spawn: { hippo: 250, hamster: 720 },
  exit: { x: 3880, w: 90, h: 150 },
  crates: [1100, 1750, 2450, 3550], // x of each crate (both hop over them)
  crate: { w: 52, h: 42 },
  // shelves with a gap under them: the hamster runs under, the hippo has to climb over
  shelves: [1500, 2600],
  shelf: { w: 170, h: 110, gap: 46 },
};
