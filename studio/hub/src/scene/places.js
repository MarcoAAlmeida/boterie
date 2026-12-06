// Who's who and what each place opens. Portraits and backdrops are CC0 placeholders
// (Ninja Adventure) until the band's own art arrives (stage 6).
import hello from '../ink/hello.ink';
import { getLang } from '../i18n/lang.js';

// every story, per language: src/ink/<lang>/<place>.ink (English is the fallback)
const STORIES = {};
for (const [path, mod] of Object.entries(import.meta.glob('../ink/*/*.ink', { eager: true }))) {
  const [, lang, name] = /ink\/(\w+)\/([\w-]+)\.ink$/.exec(path);
  (STORIES[lang] ??= {})[name] = mod.default;
}
export const storyFor = (place) =>
  place === 'hello' ? hello : STORIES[getLang()]?.[place] ?? STORIES.en[place];

export const CAST = {
  jah: { name: 'jah', portrait: 'cast/jah.png' },     // he: vocals, MC
  davvy: { name: 'Davvy', portrait: 'cast/davvy.png' }, // he: bass, beats
  lira: { name: 'Lira', portrait: 'cast/lira.png' },   // she: keys
  pix: { name: 'Pix', portrait: 'cast/pix.png' },      // they: synth, chiptune
};

// place id (the map's door/npc `place` property) -> host and backdrop (null = outdoors)
export const PLACES = {
  hello: { host: 'jah', backdrop: null },
  plaza: { host: 'jah', backdrop: null },
  booth: { host: 'jah', backdrop: null },
  hiphop: { host: 'jah', backdrop: 'scenes/hiphop.png' },
  studio: { host: 'jah', backdrop: 'scenes/studio.png' },
  metal: { host: 'davvy', backdrop: 'scenes/metal.png' },
  techno: { host: 'davvy', backdrop: 'scenes/techno.png' },
  classical: { host: 'lira', backdrop: 'scenes/classical.png' },
  eighties: { host: 'lira', backdrop: 'scenes/eighties.png' },
  gaming: { host: 'pix', backdrop: 'scenes/gaming.png' },
  playground: { host: 'pix', backdrop: 'scenes/playground.png' },
  arcade: { host: 'pix', backdrop: 'scenes/arcade.png' },
};
