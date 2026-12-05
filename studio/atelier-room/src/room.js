import { Container, Graphics } from 'pixi.js';

// The room: one screen of the sewing table, with tall side walls she can slide down and kick off.
// Written in code for now (a Tiled map can replace it later). Boxes: x, y (top), w, h.
// A "shelf" is one-way: she jumps up through it and lands on top.
export const ROOM = {
  width: 960,
  floor: 480,
  walls: { left: 40, right: 920 }, // inner faces of the side walls
  solids: [
    { kind: 'books', x: 150, y: 260, w: 60, h: 220 }, // with the left wall: a shaft for wall jumps
    { kind: 'spool', x: 330, y: 400, w: 100, h: 80, color: 0xe86a7f },
    { kind: 'thimble', x: 590, y: 420, w: 70, h: 60 },
    { kind: 'shelf', x: 480, y: 300, w: 280, h: 16 },
    { kind: 'spool', x: 790, y: 310, w: 70, h: 170, color: 0x6fa8dc }, // with the right wall: a narrow shaft
  ],
  buttons: [
    { x: 95, y: 150, color: 0xf39ab0 },
    { x: 180, y: 225, color: 0xffd23f },
    { x: 380, y: 355, color: 0x5ec8a8 },
    { x: 620, y: 255, color: 0xb18cf0 },
    { x: 890, y: 140, color: 0xf2b04a },
  ],
};

export class Room {
  constructor(data) {
    this.data = data;
    this.width = data.width;
    this.floor = data.floor;
    const { left, right } = data.walls;
    // solid boxes; walls are marked so a bump or a slide knows what it touched
    this.boxes = [
      { x: -200, y: data.floor, w: data.width + 400, h: 200 }, // table top
      { x: -200, y: -400, w: left + 200, h: data.floor + 400, wall: true },
      { x: right, y: -400, w: data.width - right + 200, h: data.floor + 400, wall: true },
      { x: -200, y: -500, w: data.width + 400, h: 400 }, // a lid, so she can't leave the room upward
      ...data.solids.map((s) => ({ x: s.x, y: s.y, w: s.w, h: s.h, oneWay: s.kind === 'shelf', wall: s.h >= 150 })),
    ];
    this.view = new Container();
    this.drawBack();
    data.solids.forEach((s) => this.view.addChild(this.drawSolid(s)));
    this.drawWalls();
    this.buttons = data.buttons.map((b) => {
      const g = new Graphics().circle(0, 0, 13).fill(b.color);
      [[-4, -4], [4, -4], [-4, 4], [4, 4]].forEach(([dx, dy]) => g.circle(dx, dy, 2.3).fill({ color: 0x000000, alpha: 0.3 }));
      g.position.set(b.x, b.y);
      this.view.addChild(g);
      return { ...b, view: g, got: false };
    });
  }

  drawBack() {
    const g = new Graphics();
    g.rect(0, 0, this.width, 540).fill(0xf7e3d4);
    for (let x = 0; x < this.width; x += 96) g.rect(x, 0, 48, 540).fill(0xf3d9c9); // striped wallpaper
    g.roundRect(380, 40, 220, 170, 8).fill(0xffffff); // a window
    g.roundRect(392, 52, 196, 146, 4).fill(0xbfe3f2);
    g.rect(488, 52, 4, 146).fill(0xffffff).rect(392, 123, 196, 4).fill(0xffffff);
    // the table
    g.rect(0, this.floor, this.width, 60).fill(0xb07a52);
    for (let x = 60; x < this.width; x += 120) g.rect(x, this.floor, 3, 60).fill(0x9a6844);
    g.rect(0, this.floor, this.width, 4).fill(0xc99068);
    this.view.addChild(g);
  }

  drawWalls() {
    // the sides of a big sewing box: wooden panels with a pin cushion trim
    const { left, right } = this.data.walls;
    const g = new Graphics();
    for (const [x, w] of [[0, left], [right, this.width - right]]) {
      g.rect(x, 0, w, this.floor).fill(0xa86f48);
      for (let y = 20; y < this.floor; y += 60) g.rect(x + 6, y, w - 12, 3).fill(0x8f5c3a);
      g.rect(x === 0 ? w - 4 : x, 0, 4, this.floor).fill(0xc99068); // the inner edge catches the light
    }
    this.view.addChild(g);
  }

  drawSolid(s) {
    const g = new Graphics();
    const { x, y, w, h } = s;
    if (s.kind === 'spool') {
      g.roundRect(x - 6, y, w + 12, 14, 4).fill(0xd9b38c);
      g.rect(x + 4, y + 14, w - 8, h - 28).fill(s.color);
      for (let k = y + 18; k < y + h - 16; k += 7) g.rect(x + 4, k, w - 8, 2).fill({ color: 0xffffff, alpha: 0.25 });
      g.roundRect(x - 6, y + h - 14, w + 12, 14, 4).fill(0xd9b38c);
    } else if (s.kind === 'thimble') {
      g.roundRect(x, y, w, h, 14).fill(0xc9ccd3);
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) g.circle(x + 16 + i * 19, y + 18 + j * 19, 3).fill(0xaeb2bb);
    } else if (s.kind === 'shelf') { // a ruler laid across, held up by two pins
      g.rect(x + 20, y + s.h, 4, this.floor - y - s.h).fill(0x8a6d1f);
      g.rect(x + w - 24, y + s.h, 4, this.floor - y - s.h).fill(0x8a6d1f);
      g.roundRect(x, y, w, s.h, 3).fill(0xf2d36b);
      for (let k = x + 4; k < x + w - 2; k += 12) g.rect(k, y, 2, (k - x) % 24 < 12 ? 8 : 5).fill(0x8a6d1f);
    } else if (s.kind === 'books') { // a stack of fabric-covered pattern books
      const cols = [0x7fb7a4, 0xe8a87c, 0x9d8ec7, 0xe86a7f, 0xf2d36b];
      let k = 0;
      for (let yy = y; yy < y + h; yy += 22, k++) {
        const inset = (k % 2) * 4;
        g.roundRect(x + inset - 2, yy, w - inset, 21, 3).fill(cols[k % cols.length]);
        g.rect(x + inset + 2, yy + 9, w - inset - 8, 2).fill({ color: 0xffffff, alpha: 0.35 });
      }
    }
    return g;
  }
}
