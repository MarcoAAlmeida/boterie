// Interface language: English, Brazilian Portuguese, Spanish. The first guess comes from the
// browser; jah asks on the first visit and the choice is remembered on this device.
import en from './en.json';
import pt from './pt.json';
import es from './es.json';

export const LANGS = ['en', 'pt', 'es'];
const STRINGS = { en, pt, es };
const KEY = 'hub.lang';

const stored = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
const guess = () => {
  for (const l of navigator.languages ?? [navigator.language]) {
    const base = String(l).slice(0, 2).toLowerCase();
    if (LANGS.includes(base)) return base;
  }
  return 'en';
};

let lang = LANGS.includes(stored()) ? stored() : guess();
const listeners = new Set();

export const getLang = () => lang;
export const hasChosenLang = () => LANGS.includes(stored());
export const t = (key) => STRINGS[lang][key] ?? en[key] ?? key;
export function setLang(l) {
  if (!LANGS.includes(l)) return;
  lang = l;
  try { localStorage.setItem(KEY, l); } catch { /* private mode: not remembered */ }
  document.documentElement.lang = l === 'pt' ? 'pt-BR' : l;
  for (const f of listeners) f(l);
}
export const onLang = (f) => listeners.add(f);
document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;
