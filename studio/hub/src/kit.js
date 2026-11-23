import '@fontsource/press-start-2p';
import '@fontsource/jersey-10';
import '@fontsource/pixelify-sans';
import '@fontsource/inter';
import './theme/tokens.css';
import './kit.css';
import { RESURRECT64, RAMPS } from './theme/palette.js';

const swatch = (hex) => {
  const el = document.createElement('div');
  el.className = 'swatch';
  el.style.background = hex;
  el.title = hex;
  el.innerHTML = `<span>${hex.slice(1)}</span>`;
  return el;
};

const pal = document.getElementById('palette');
RESURRECT64.forEach((h) => pal.append(swatch(h)));

const ramps = document.getElementById('ramps');
for (const [name, hexes] of Object.entries(RAMPS)) {
  const row = document.createElement('div');
  row.className = 'ramp';
  row.innerHTML = `<span class="tag">${name}</span>`;
  hexes.forEach((h) => row.append(swatch(h)));
  ramps.append(row);
}

// readable-text toggle (per-viewer convenience)
const toggle = document.getElementById('readable');
try { toggle.checked = localStorage.getItem('readable') === '1'; } catch {}
const apply = () => document.documentElement.classList.toggle('readable', toggle.checked);
apply();
toggle.addEventListener('change', () => {
  apply();
  try { localStorage.setItem('readable', toggle.checked ? '1' : '0'); } catch {}
});

// typewriter line for the scene card
const text = 'Olá! Welcome to the Hip-Hop Stand. Three people are jamming on a boom-bap loop. Want to join them?';
const line = document.getElementById('line');
let i = 0;
const tick = () => {
  line.textContent = text.slice(0, ++i);
  if (i < text.length) setTimeout(tick, 28);
};
tick();
