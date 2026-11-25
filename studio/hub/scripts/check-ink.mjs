// Checks that every starter named in src/ink/*.ink is a favorited pattern on the live jaime
// Pattern Library (the composition room only loads ids that exist). Usage: pnpm check:ink
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const dir = join(import.meta.dirname, '../src/ink');
const ids = new Map(); // id -> files
for (const f of readdirSync(dir).filter((f) => f.endsWith('.ink'))) {
  const src = readFileSync(join(dir, f), 'utf8');
  for (const m of src.matchAll(/confirm\("([^"]+)"\)|#\s*open:\s*([\w-]+)/g)) {
    const id = m[1] ?? m[2];
    ids.set(id, [...(ids.get(id) ?? []), f]);
  }
}
const res = await fetch('https://jaime.stream/api/patterns?favorite=true&limit=100');
const live = new Set((await res.json()).patterns.map((p) => p.id));
const missing = [...ids].filter(([id]) => !live.has(id));
console.log(`${ids.size} starters in ink, ${live.size} favorites live, ${missing.length} missing`);
for (const [id, files] of missing) console.log(`  missing: ${id} (${files.join(', ')})`);
process.exitCode = missing.length ? 1 : 0;
