// All tuning numbers in one place. Units: pixels and seconds, at the game's native resolution.
export const VIEW = { width: 480, height: 270 }; // drawn at 480x270, scaled up by CSS (pixelated)
export const STEP = 1 / 60; // fixed physics step

export const PLAYER = {
  box: { w: 18, h: 44 }, // hitbox, feet at the bottom centre
  runSpeed: 130,
  accelGround: 1400,
  accelAir: 900,
  gravity: 1300,
  maxFall: 420,
  jumpSpeed: 400,
  jumpCut: 0.45, // releasing jump early keeps this share of the upward speed
  coyoteTime: 0.1, // can still jump this long after walking off a ledge
  jumpBuffer: 0.12, // jump pressed this long before landing still counts
  dashSpeed: 320,
  dashTime: 0.18,
  dashCooldown: 0.35,
  airDashes: 1, // dashes allowed before touching the ground again
};
