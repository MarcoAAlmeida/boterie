// Who's who and what each place opens. Portraits and backdrops are CC0 placeholders
// (Ninja Adventure) until the band's own art arrives (stage 6).
import plaza from '../ink/plaza.ink';
import booth from '../ink/booth.ink';
import gaming from '../ink/gaming.ink';
import soon from '../ink/soon.ink';

export const CAST = {
  jah: { name: 'jah', portrait: 'cast/jah.png' },     // he: vocals, MC
  davvy: { name: 'Davvy', portrait: 'cast/davvy.png' }, // he: bass, beats
  lira: { name: 'Lira', portrait: 'cast/lira.png' },   // she: keys
  pix: { name: 'Pix', portrait: 'cast/pix.png' },      // they: synth, chiptune
};

// place id (the map's door/npc `place` property) -> story, host, backdrop (null = outdoors)
export const PLACES = {
  plaza: { story: plaza, host: 'jah', backdrop: null },
  booth: { story: booth, host: 'jah', backdrop: null },
  gaming: { story: gaming, host: 'pix', backdrop: 'scenes/gaming.png' },
  hiphop: { story: soon, host: 'jah', backdrop: 'scenes/room.png', vars: { place: 'the Hip-Hop Stand' } },
  eighties: { story: soon, host: 'lira', backdrop: 'scenes/room.png', vars: { place: 'the 80s Stand' } },
  studio: { story: soon, host: 'jah', backdrop: 'scenes/room.png', vars: { place: 'my studio' } },
  arcade: { story: soon, host: 'pix', backdrop: 'scenes/room.png', vars: { place: 'the Arcade' } },
};
