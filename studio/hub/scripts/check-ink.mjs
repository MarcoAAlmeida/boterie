// Checks the hub's Ink stories (usage: pnpm check:ink):
// 1. every starter named in src/ink/<lang>/*.ink is a favorited pattern on the live jaime
//    Pattern Library (the composition room only loads ids that exist);
// 2. every translation (pt, es) has the same knots and the same starters as the English story,
//    so the languages can't drift apart. A missing translation is reported, not an error:
//    the hub falls back to English.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(import.meta.dirname, '../src/ink');
const LANGS = ['en', 'pt', 'es'];
const starters = (src) => [...src.matchAll(/confirm\("([^"]+)"\)|#\s*open:\s*([\w-]+)/g)].map((m) => m[1] ?? m[2]).sort();
const knots = (src) => [...src.matchAll(/^===\s*(\w+)/gm)].map((m) => m[1]).sort();
const read = (lang, f) => readFileSync(join(root, lang, f), 'utf8');

let errors = 0;
const fail = (msg) => { errors += 1; console.log(`  error: ${msg}`); };

// 1. starter ids against the live library
const ids = new Map(); // id -> files
for (const lang of LANGS) {
  if (!existsSync(join(root, lang))) continue;
  for (const f of readdirSync(join(root, lang)).filter((f) => f.endsWith('.ink')))
    for (const id of starters(read(lang, f))) if (id !== 'none') ids.set(id, [...(ids.get(id) ?? []), `${lang}/${f}`]);
}
const res = await fetch('https://jaime.stream/api/patterns?favorite=true&limit=100');
const live = new Set((await res.json()).patterns.map((p) => p.id));
console.log(`starters: ${ids.size} in the stories, ${live.size} favorites live`);
for (const [id, files] of ids) if (!live.has(id)) fail(`${id} is not a live favorite (${[...new Set(files)].join(', ')})`);
const unused = [...live].filter((id) => !ids.has(id));
if (unused.length) console.log(`  not offered anywhere yet: ${unused.join(', ')}`);

// 2. translations against English
const english = readdirSync(join(root, 'en')).filter((f) => f.endsWith('.ink'));
for (const lang of LANGS.slice(1)) {
  const dir = join(root, lang);
  const have = existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith('.ink')) : [];
  console.log(`${lang}: ${have.length}/${english.length} stories translated`);
  for (const f of have) {
    if (!english.includes(f)) { fail(`${lang}/${f} has no English original`); continue; }
    const en = read('en', f), tr = read(lang, f);
    if (knots(en).join() !== knots(tr).join()) fail(`${lang}/${f}: knots differ from en/${f}`);
    if (starters(en).join() !== starters(tr).join()) fail(`${lang}/${f}: starters differ from en/${f}`);
  }
}
console.log(errors ? `${errors} error(s)` : 'ok');
process.exitCode = errors ? 1 : 0;
