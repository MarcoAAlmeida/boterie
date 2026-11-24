// Grid A* (4-way + diagonals without corner cutting) for tap-to-move. The hub grid is small
// (44x32), so a plain array-based open list is fast enough.
export function findPath(solid, from, to) {
  const rows = solid.length, cols = solid[0].length;
  const ok = (x, y) => x >= 0 && y >= 0 && x < cols && y < rows && !solid[y][x];
  if (!ok(to.x, to.y)) to = nearestFree(solid, to);
  if (!to || !ok(from.x, from.y)) return null;
  const key = (x, y) => y * cols + x;
  const h = (x, y) => Math.max(Math.abs(x - to.x), Math.abs(y - to.y));
  const g = new Map([[key(from.x, from.y), 0]]);
  const came = new Map();
  const open = [{ x: from.x, y: from.y, f: h(from.x, from.y) }];
  const closed = new Set();
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
  while (open.length) {
    let bi = 0;
    for (let i = 1; i < open.length; i++) if (open[i].f < open[bi].f) bi = i;
    const cur = open.splice(bi, 1)[0];
    const ck = key(cur.x, cur.y);
    if (cur.x === to.x && cur.y === to.y) {
      const path = [{ x: cur.x, y: cur.y }];
      let k = ck;
      while (came.has(k)) { k = came.get(k); path.unshift({ x: k % cols, y: Math.floor(k / cols) }); }
      return path;
    }
    if (closed.has(ck)) continue;
    closed.add(ck);
    for (const [dx, dy] of dirs) {
      const nx = cur.x + dx, ny = cur.y + dy;
      if (!ok(nx, ny)) continue;
      if (dx && dy && (!ok(cur.x + dx, cur.y) || !ok(cur.x, cur.y + dy))) continue; // no corner cutting
      const nk = key(nx, ny);
      const ng = g.get(ck) + (dx && dy ? 1.4142 : 1);
      if (ng < (g.get(nk) ?? Infinity)) {
        g.set(nk, ng);
        came.set(nk, ck);
        open.push({ x: nx, y: ny, f: ng + h(nx, ny) });
      }
    }
  }
  return null;
}

// closest walkable tile to a blocked target (spiral search)
function nearestFree(solid, t) {
  for (let r = 1; r < 6; r++)
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) {
        const x = t.x + dx, y = t.y + dy;
        if (solid[y]?.[x] === false) return { x, y };
      }
  return null;
}
