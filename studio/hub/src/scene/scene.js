// The scene overlay: an HTML layer over the map with a room backdrop, the host's portrait and
// nameplate, and an ink-driven dialogue (typewriter lines, numbered choices).
//
// Ink tags it understands:
//   # speaker: <cast id>   who talks from this line on
//   # open: <pattern id>   after this line, open a fresh composition room with that starter
//                          (`# open: none` opens an empty room)
//   # lang: <en|pt|es>     switch the hub's language
//   # goto: <place>        when this story ends, continue with that place's story
// Controls: Enter / Space / click to continue (or finish the line being typed), 1-9 or
// click/tap a choice, Esc or Back to leave.
import { Story } from 'inkjs';
import { CAST, PLACES, storyFor } from './places.js';

const CPS = 40; // typewriter characters per second
const reduced = matchMedia('(prefers-reduced-motion: reduce)');

export function createScene(root, { onOpenStarter, onLang, getVars }) {
  const $ = (s) => root.querySelector(s);
  const el = { room: $('.scene-room'), backdrop: $('.scene-room img'), name: $('.nameplate'), portrait: $('.portrait img'),
    text: $('.line'), choices: $('.choices'), more: $('.more'), back: $('.scene-back'), dialog: $('.dialog') };

  let story = null, speaker = null, typing = null, waiting = false, pendingOpen = null, pendingGoto = null, done = null;

  function setSpeaker(id) {
    const who = CAST[id];
    if (!who || id === speaker) return;
    speaker = id;
    el.name.textContent = who.name;
    el.portrait.src = who.portrait;
    el.portrait.alt = who.name;
  }

  function parseTags(tags) {
    const out = {};
    for (const t of tags ?? []) {
      const i = t.indexOf(':');
      out[(i < 0 ? t : t.slice(0, i)).trim()] = i < 0 ? true : t.slice(i + 1).trim();
    }
    return out;
  }

  function type(text) {
    el.more.hidden = true;
    clearInterval(typing?.timer);
    if (reduced.matches || !text) { el.text.textContent = text; typing = null; return afterLine(); }
    let n = 0;
    typing = { text, timer: setInterval(() => {
      n += 1;
      el.text.textContent = text.slice(0, n);
      if (n >= text.length) finishTyping();
    }, 1000 / CPS) };
  }
  function finishTyping() {
    if (!typing) return;
    clearInterval(typing.timer);
    el.text.textContent = typing.text;
    typing = null;
    afterLine();
  }

  // after a line is fully shown: wait, show choices, open a room, or end
  function afterLine() {
    if (pendingOpen) {
      const id = pendingOpen;
      pendingOpen = null;
      setTimeout(() => onOpenStarter(id), 700);
      return;
    }
    if (!story.canContinue && story.currentChoices.length) return showChoices();
    waiting = true;
    el.more.hidden = false;
  }

  function next() {
    waiting = false;
    el.more.hidden = true;
    while (story.canContinue) {
      const line = story.Continue().trim();
      const tags = parseTags(story.currentTags);
      if (tags.speaker) setSpeaker(tags.speaker);
      if (tags.open) pendingOpen = tags.open;
      if (tags.lang) onLang?.(tags.lang);
      if (tags.goto) pendingGoto = tags.goto;
      if (line) return type(line);
      if (pendingOpen) return afterLine();
    }
    if (story.currentChoices.length) return showChoices();
    if (pendingGoto) { const g = pendingGoto; pendingGoto = null; return start(g); }
    close(); // the story ended
  }

  function showChoices() {
    el.choices.replaceChildren(...story.currentChoices.map((c, i) => {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = `<span class="key">${i + 1}</span>`;
      b.append(c.text);
      b.addEventListener('click', (e) => { e.stopPropagation(); choose(i); });
      li.append(b);
      return li;
    }));
    el.choices.hidden = false;
    el.choices.querySelector('button')?.focus({ preventScroll: true });
  }

  function choose(i) {
    if (!story || i >= story.currentChoices.length || el.choices.hidden) return;
    el.choices.hidden = true;
    el.choices.replaceChildren();
    story.ChooseChoiceIndex(i);
    next();
  }

  function advance() {
    if (typing) finishTyping();
    else if (waiting) next();
  }

  // load a place's story into the open overlay
  function start(placeId) {
    const place = PLACES[placeId];
    if (!place) return close();
    story = new Story(storyFor(placeId));
    for (const [k, v] of Object.entries(getVars?.(placeId) ?? {})) story.variablesState[k] = v;
    speaker = null;
    setSpeaker(place.host);
    el.room.hidden = !place.backdrop;
    if (place.backdrop) el.backdrop.src = place.backdrop;
    root.classList.toggle('outdoors', !place.backdrop);
    el.text.textContent = '';
    el.choices.hidden = true;
    el.choices.replaceChildren();
    root.hidden = false;
    next();
  }

  function open(placeId) {
    if (!PLACES[placeId]) return Promise.resolve();
    const p = new Promise((r) => { done = r; });
    start(placeId);
    return p;
  }

  function close() {
    if (root.hidden) return;
    clearInterval(typing?.timer);
    typing = null; waiting = false; pendingOpen = null; pendingGoto = null; story = null;
    root.hidden = true;
    const r = done; done = null; r?.();
  }

  el.dialog.addEventListener('click', advance);
  el.back.addEventListener('click', (e) => { e.stopPropagation(); close(); });
  addEventListener('keydown', (e) => {
    if (root.hidden) return;
    if (e.code === 'Escape') { close(); e.preventDefault(); return; }
    const digit = /^(Digit|Numpad)([1-9])$/.exec(e.code);
    if (digit) { choose(Number(digit[2]) - 1); e.preventDefault(); return; }
    // Enter/Space on a focused choice button is the button's own click
    if ((e.code === 'Enter' || e.code === 'Space') && el.choices.hidden) { advance(); e.preventDefault(); }
  }, true);

  return { open, close, get isOpen() { return !root.hidden; }, get story() { return story; } };
}
