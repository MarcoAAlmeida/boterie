// Sound for the player, driven by ink tags:
//   # music: <id>|none   one music track at a time, crossfaded
//   # amb: <id>|none     one ambience loop at a time, crossfaded
//   # sfx: <id>          one-shot effect or stinger
//   # hum: on|up|swell|off   the suitcase leitmotif, made with Web Audio (no file)
// Cues live in sounds.json. A cue without a "file" shows a caption instead, so the
// game stays playable (and readable without sound) while assets are missing.
import soundList from "../sounds.json";

const FADE = 1.5; // seconds

let ctx = null;
let master = null;
let muted = false;
let lang = "pt";
let captionBox = null;
const channels = { music: null, amb: null }; // { id, el, gain }
let hum = null; // { nodes, gain }

export function initAudio(language, box) {
  lang = language;
  captionBox = box;
  if (!ctx) {
    // Must run inside a user gesture (the Start button), or browsers keep audio locked.
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain();
    master.connect(ctx.destination);
  }
  ctx.resume();
  master.gain.value = muted ? 0 : 1;
}

export function setMuted(m) {
  muted = m;
  if (master) master.gain.setTargetAtTime(m ? 0 : 1, ctx.currentTime, 0.1);
}
export const isMuted = () => muted;

export function stopAll() {
  for (const ch of Object.keys(channels)) fadeOut(ch);
  humTo("off");
}

function caption(cue, persistent, channel) {
  if (!captionBox) return;
  const text = (lang === "en" ? cue.caption_en : cue.caption_pt) || cue.caption_pt || "";
  const el = document.createElement("div");
  el.className = "caption " + cue.type;
  el.textContent = (cue.type === "music" ? "♪ " : "") + text;
  if (persistent) {
    captionBox.querySelector(`[data-ch="${channel}"]`)?.remove();
    el.dataset.ch = channel;
  } else {
    setTimeout(() => el.remove(), 3500);
  }
  captionBox.append(el);
  // Fast tapping can stack captions: keep at most 4 one-shots on screen.
  const shots = [...captionBox.querySelectorAll(".caption:not([data-ch])")];
  shots.slice(0, Math.max(0, shots.length - 4)).forEach((x) => x.remove());
}

function fadeOut(ch) {
  const cur = channels[ch];
  captionBox?.querySelector(`[data-ch="${ch}"]`)?.remove();
  if (!cur) return;
  channels[ch] = null;
  if (cur.gain) {
    const t = ctx.currentTime;
    cur.gain.gain.setValueAtTime(cur.gain.gain.value, t);
    cur.gain.gain.linearRampToValueAtTime(0, t + FADE);
    setTimeout(() => cur.el.pause(), FADE * 1000 + 50);
  }
}

function playLoop(ch, id) {
  if (channels[ch]?.id === id) return;
  fadeOut(ch);
  if (id === "none") return;
  const cue = soundList.cues[id];
  if (!cue) return console.warn("unknown sound", id);
  if (!cue.file) {
    channels[ch] = { id, el: null, gain: null };
    caption(cue, true, ch);
    return;
  }
  const el = new Audio(cue.file);
  el.loop = cue.loop !== false;
  const src = ctx.createMediaElementSource(el);
  const gain = ctx.createGain();
  gain.gain.value = 0;
  src.connect(gain).connect(master);
  gain.gain.linearRampToValueAtTime(cue.volume ?? 0.8, ctx.currentTime + FADE);
  el.play().catch(() => {});
  channels[ch] = { id, el, gain };
}

function playOnce(id) {
  const cue = soundList.cues[id];
  if (!cue) return console.warn("unknown sound", id);
  if (!cue.file) return caption(cue, false);
  const el = new Audio(cue.file);
  const src = ctx.createMediaElementSource(el);
  const gain = ctx.createGain();
  gain.gain.value = cue.volume ?? 1;
  src.connect(gain).connect(master);
  el.play().catch(() => {});
  if (cue.max) {
    // Long takes used as stingers: keep the first "max" seconds, then fade out.
    setTimeout(() => {
      gain.gain.setTargetAtTime(0, ctx.currentTime, 0.6);
      setTimeout(() => el.pause(), 3000);
    }, cue.max * 1000);
  }
}

// The suitcase: two low detuned sines (a slow beat), a little filtered noise, and on "swell"
// a theremin-like sine with vibrato gliding upward. Levels: on (faint), up (present), swell (ending).
function humTo(level) {
  if (!ctx) return;
  const t = ctx.currentTime;
  if (level === "off") {
    if (hum) {
      hum.gain.gain.setTargetAtTime(0, t, 1.2);
      const h = hum;
      setTimeout(() => h.nodes.forEach((n) => n.stop?.()), 6000);
      hum = null;
    }
    return;
  }
  if (!hum) {
    const gain = ctx.createGain();
    gain.gain.value = 0;
    gain.connect(master);
    const a = ctx.createOscillator();
    a.frequency.value = 55;
    const b = ctx.createOscillator();
    b.frequency.value = 55.7;
    const buf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const noise = ctx.createBufferSource();
    noise.buffer = buf;
    noise.loop = true;
    const lp = ctx.createBiquadFilter();
    lp.type = "lowpass";
    lp.frequency.value = 180;
    const ng = ctx.createGain();
    ng.gain.value = 0.15;
    a.connect(gain);
    b.connect(gain);
    noise.connect(lp).connect(ng).connect(gain);
    [a, b, noise].forEach((n) => n.start());
    hum = { gain, nodes: [a, b, noise], theremin: null };
    caption({ type: "sfx", caption_pt: "a mala zumbe", caption_en: "the suitcase hums" }, false);
  }
  const target = { on: 0.06, up: 0.14, swell: 0.22 }[level] ?? 0.06;
  hum.gain.gain.setTargetAtTime(target, t, 1.5);
  if (level === "swell" && !hum.theremin) {
    const th = ctx.createOscillator();
    th.type = "sine";
    th.frequency.setValueAtTime(330, t);
    th.frequency.exponentialRampToValueAtTime(660, t + 8);
    const vib = ctx.createOscillator();
    vib.frequency.value = 6;
    const vibAmt = ctx.createGain();
    vibAmt.gain.value = 8;
    vib.connect(vibAmt).connect(th.frequency);
    const tg = ctx.createGain();
    tg.gain.value = 0;
    tg.gain.linearRampToValueAtTime(0.12, t + 4);
    th.connect(tg).connect(hum.gain);
    th.start();
    vib.start();
    hum.nodes.push(th, vib);
    hum.theremin = th;
    caption({ type: "sfx", caption_pt: "um teremim sobe de dentro da mala", caption_en: "a theremin rises from the suitcase" }, false);
  }
}

export function handleTag(key, val) {
  if (!ctx) return false;
  if (key === "music") playLoop("music", val);
  else if (key === "amb") playLoop("amb", val);
  else if (key === "sfx") playOnce(val);
  else if (key === "hum") humTo(val);
  else return false;
  return true;
}
