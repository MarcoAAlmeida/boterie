// Placeholder player: ink story + shot cards. Real images replace cards when
// shots.json gets an "image" path (served from public/).
import { Story } from "inkjs";
import shotList from "../shots.json";
import * as compiled from "./generated/index.js";
import { initAudio, handleTag, stopAll, setVolume, getVolume, typeKey, typeReturn, typeBell } from "./audio.js";

const UI = {
  pt: {
    name: "Português",
    presents: "Revista Tal Qual apresenta",
    title: "A Última Corrida",
    episode: "Episódio 1",
    start: "Começar",
    restart: "Recomeçar",
    image: "IMAGEM A GERAR",
    clip: "CLIPE A GERAR",
    first: "Primeiro quadro",
    last: "Último quadro",
    motion: "Movimento",
    negative: "Negativo extra",
    tap: "toque para continuar",
    sound: "som",
  },
  en: {
    name: "English",
    presents: "Revista Tal Qual presents",
    title: "The Last Fare",
    episode: "Episode 1",
    start: "Start",
    restart: "Start over",
    image: "IMAGE TO GENERATE",
    clip: "CLIP TO GENERATE",
    first: "First frame",
    last: "Last frame",
    motion: "Motion",
    negative: "Extra negative",
    tap: "tap to continue",
    sound: "sound",
  },
};

const app = document.getElementById("app");
const recipe = shotList.recipe;
const NAMES = { dalva: "Dalva", aurelio: "Aurélio" };
const fill = (s) => (s || "").replace(/\{(\w+)\}/g, (m, k) => NAMES[k] || m);
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

let story, ui, stage, text, choices, hint;
let taps = 0, lines = 0; // exposed for the click-count test (old player: one tap per line)
Object.defineProperty(window, "__taps", { get: () => ({ taps, lines }) });

function languageScreen() {
  app.innerHTML = `
    <section class="cover">
      <p class="kicker">Revista Tal Qual</p>
      <h1>A Última Corrida<br><span>The Last Fare</span></h1>
      <div class="langs"></div>
    </section>`;
  const box = app.querySelector(".langs");
  for (const [code, t] of Object.entries(UI)) {
    const b = document.createElement("button");
    b.textContent = compiled[code] ? t.name : `${t.name} (em breve / soon)`;
    b.disabled = !compiled[code];
    b.onclick = () => titleScreen(code);
    box.append(b);
  }
}

function titleScreen(lang) {
  ui = UI[lang];
  document.documentElement.lang = lang === "pt" ? "pt-BR" : "en";
  app.innerHTML = `
    <section class="cover">
      <p class="kicker">${ui.presents}</p>
      <h1>${ui.title}</h1>
      <p class="episode">${ui.episode}</p>
      <div class="langs"><button>${ui.start}</button></div>
      <div class="captions cover-captions"></div>
      <label class="volume cover-volume">🔊<input type="range" min="0" max="1" step="0.05" value="${getVolume()}"></label>
    </section>`;
  // The language click is a user gesture, so audio can start here.
  initAudio(lang, app.querySelector(".captions"));
  handleTag("music", "title");
  app.querySelector(".cover-volume input").oninput = (e) => setVolume(Number(e.target.value));
  app.querySelector("button").onclick = () => play(lang);
}

function play(lang) {
  story = new Story(compiled[lang]);
  pending = null;
  stopTyping();
  taps = 0;
  lines = 0;
  app.innerHTML = `
    <div class="game">
      <div class="stage"><div class="captions"></div><label class="volume" title="${ui.sound}">🔊<input type="range" min="0" max="1" step="0.05" value="${getVolume()}"></label></div>
      <div class="textbox"><div class="text"></div><div class="choices"></div><div class="hint">${ui.tap} ▼</div></div>
    </div>`;
  stage = app.querySelector(".stage");
  text = app.querySelector(".text");
  choices = app.querySelector(".choices");
  hint = app.querySelector(".hint");
  initAudio(lang, app.querySelector(".stage .captions"));
  const vol = app.querySelector(".volume");
  vol.onclick = (e) => e.stopPropagation();
  vol.querySelector("input").oninput = (e) => setVolume(Number(e.target.value));
  app.querySelector(".textbox").onclick = () => step();
  step();
}

function showShot(id, isClip) {
  const s = shotList.shots[id];
  if (!s) {
    setStage(`<div class="card"><div class="badge">?? ${esc(id)}</div></div>`);
    return;
  }
  if (s.image) {
    setStage(`<img src="${esc(s.image)}" alt="${esc(id)}">`);
    return;
  }
  const neg = s.negative_extra ? `<p class="neg">${ui.negative}: ${esc(s.negative_extra)}</p>` : "";
  const body = isClip
    ? `<p><b>${ui.first}:</b> ${esc(fill(s.first_frame))}</p>
       <p><b>${ui.last}:</b> ${esc(fill(s.last_frame))}</p>
       <p><b>${ui.motion}:</b> ${esc(s.motion)}</p>`
    : `<p class="prompt">${esc(fill(s.prompt))}</p>${neg}`;
  setStage(`
    <div class="card${isClip ? " clip" : ""}">
      <div class="badge">${isClip ? "▶ " + ui.clip : ui.image} · ${esc(id)}</div>
      <div class="framing">${esc(s.framing || "")}</div>
      ${body}
    </div>`);
}

// Replaces the picture but keeps the caption layer and the mute button.
function setStage(html) {
  stage.querySelector(".shot")?.remove();
  const d = document.createElement("div");
  d.className = "shot";
  d.innerHTML = html;
  stage.prepend(d);
}

// Dalva is typing her account: lines appear letter by letter with key clicks. A tap while
// she types finishes the beat at once, so the tap count doesn't grow for impatient players.
const CPS = 45;
let typing = []; // [{ p, text, i }]
let typer = null;
let onTyped = null; // runs when the beat is fully on the page

function addLine(line, cls = "") {
  if (cls !== "chosen") lines++;
  const p = document.createElement("p");
  if (cls) p.className = cls;
  text.append(p);
  if (cls === "chosen") {
    p.textContent = line;
    text.scrollTop = text.scrollHeight;
    return;
  }
  p.classList.add("typing");
  typing.push({ p, text: line, i: 0 });
  if (!typer) typer = setInterval(typeTick, 1000 / CPS);
}

function typeTick() {
  const cur = typing[0];
  if (!cur) return doneTyping();
  const ch = cur.text[cur.i++];
  cur.p.textContent = cur.text.slice(0, cur.i);
  if (ch && ch !== " ") typeKey();
  if (cur.i >= cur.text.length) {
    cur.p.classList.remove("typing");
    typing.shift();
    if (typing.length) typeReturn();
    else {
      typeBell();
      return doneTyping();
    }
  }
  text.scrollTop = text.scrollHeight;
}

function stopTyping() {
  if (typer) clearInterval(typer);
  typer = null;
  typing = [];
  onTyped = null;
}

function doneTyping() {
  for (const t of typing) {
    t.p.textContent = t.text;
    t.p.classList.remove("typing");
  }
  const f = onTyped;
  stopTyping();
  text.scrollTop = text.scrollHeight;
  f?.();
}

// Each tap shows a short beat (lines up to about BEAT characters), stopping early
// when a new shot comes so the picture never changes under unread text.
const BEAT = 220;
let pending = null; // a line whose cutscene/clip tag must wait for the next tap

function render(line, tags) {
  for (const tag of tags) {
    const [key, val] = tag.split(":").map((x) => x.trim());
    if (key === "cutscene") {
      text.innerHTML = "";
      showShot(val, false);
    } else if (key === "clip") {
      showShot(val, true);
    } else {
      handleTag(key, val);
    }
  }
  if (line) addLine(line, tags.some((t) => t.trim() === "end") ? "end" : "");
}

function step() {
  if (typing.length) return doneTyping();
  if (choices.childElementCount) return;
  taps++;
  let shown = 0;
  if (pending) {
    render(pending.line, pending.tags);
    shown += pending.line.length;
    pending = null;
  }
  while (story.canContinue && shown < BEAT) {
    const line = story.Continue().trim();
    const tags = [...story.currentTags];
    const newShot = tags.some((t) => /^(cutscene|clip)\s*:/.test(t.trim()));
    if (newShot && shown > 0) {
      pending = { line, tags };
      break;
    }
    render(line, tags);
    shown += line.length;
  }
  hint.hidden = true;
  if (typing.length) onTyped = afterBeat;
  else afterBeat();
}

function afterBeat() {
  if (story.canContinue || pending) {
    hint.hidden = false;
    return;
  }
  hint.hidden = true;
  if (story.currentChoices.length) {
    for (const c of story.currentChoices) {
      const b = document.createElement("button");
      b.textContent = c.text;
      b.onclick = (e) => {
        e.stopPropagation();
        choices.innerHTML = "";
        addLine("› " + c.text, "chosen");
        story.ChooseChoiceIndex(c.index);
        step();
      };
      choices.append(b);
    }
  } else {
    const b = document.createElement("button");
    b.textContent = ui.restart;
    b.onclick = (e) => {
      e.stopPropagation();
      stopAll();
      stopTyping();
      languageScreen();
    };
    choices.append(b);
  }
}

document.addEventListener("keydown", (e) => {
  if ((e.key === " " || e.key === "Enter") && story && text?.isConnected) {
    e.preventDefault();
    step();
  }
});

languageScreen();
