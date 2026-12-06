// Standalone end credits: the montage video under an old-style roll.
// The roll is driven by the video's clock (not a CSS animation), so pause, seek and stalls keep
// names and pictures in step. It runs from ROLL_FROM to ROLL_TO seconds; at COLOUR_AT the
// greyed montage turns back to colour for the finale (the cab-back sequence and the push-in).
// ?video: the montage alone, in colour, no roll.
import { fit } from "./screen.js";

const ROLL_FROM = 1.5;
const ROLL_TO = 58; // the reel ends at 60 s; the finale plays without text
const COLOUR_AT = 60;

const stage = document.getElementById("stage");
const bg = document.getElementById("bg");
const roll = document.getElementById("roll");
const start = document.getElementById("start");
const plain = new URLSearchParams(location.search).has("video");
fit(stage);
if (plain) stage.classList.add("plain");

// role, then names; "cast" rows are [character, actor]
const CREDITS = [
  { title: "A Última Corrida", sub: "Episódio 1" },
  { role: "Elenco", cast: [["Dalva", "Nina Velásquez"], ["A mala", "ela mesma"], ["O carro preto", "ele mesmo"]] },
  { role: "Com", names: ["Aurélio, o passageiro", "Sargento Moura"] },
  { role: "Roteiro", names: ["escrito em ink", "lido por inkjs"] },
  { role: "Imagens", names: ["Qwen-Image-Edit 2511", "com Lightning, 4 passos", "SDXL 1.0 com Pulp Cover Art", "e IP-Adapter Plus", "em ComfyUI"] },
  { role: "Música", names: ["ACE-Step 1.5"], note: "tema de Dalva, o carro preto, e este jazz" },
  { role: "Efeitos sonoros", names: ["BigSoundBank", "gravações de Joseph Sardin, CC0"] },
  { role: "Máquina de escrever, mala e teremim", names: ["sintetizados em Web Audio"] },
  { role: "Montagem", names: ["Python, Pillow e ffmpeg"] },
  { role: "Player", names: ["JavaScript e Vite"] },
  { role: "Placas de vídeo", names: ["RunPod"] },
  { role: "Exibição", names: ["Cloudflare Workers", "jaime.stream"] },
  { role: "Assistente de produção", names: ["Claude Code"] },
  { role: "Direção", names: ["—"] },
  { fine: "Os personagens e acontecimentos desta história são fictícios. Nenhum táxi foi ferido durante as filmagens. A mala passa bem." },
  { end: "FIM" },
];

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
roll.innerHTML = CREDITS.map((c) => {
  if (c.title) return `<p class="title">${esc(c.title)}</p><p class="sub">${esc(c.sub)}</p>`;
  if (c.fine) return `<div class="block"><p class="fine">${esc(c.fine)}</p></div>`;
  if (c.end) return `<div class="block"><p class="end">${esc(c.end)}</p></div>`;
  let h = `<div class="block"><p class="role">${esc(c.role)}</p>`;
  if (c.cast) h += `<div class="cast">${c.cast.map(([a, b]) => `<span>${esc(a)}</span><span>·</span><span>${esc(b)}</span>`).join("")}</div>`;
  if (c.names) h += c.names.map((n) => `<p class="name">${esc(n)}</p>`).join("");
  if (c.note) h += `<p class="note">${esc(c.note)}</p>`;
  return h + "</div>";
}).join("");

// from just below the stage to just above it
function place() {
  const t = bg.currentTime;
  const k = Math.min(1, Math.max(0, (t - ROLL_FROM) / (ROLL_TO - ROLL_FROM)));
  const H = stage.clientHeight;
  const y = H - k * (H + roll.offsetHeight);
  roll.style.transform = `translateY(${y}px)`;
  bg.classList.toggle("colour", t >= COLOUR_AT);
  requestAnimationFrame(place); // always follow the video clock (play, pause, seek)
}
requestAnimationFrame(place);

start.onclick = () => {
  start.hidden = true;
  bg.currentTime = 0;
  bg.play();
};
bg.onended = () => { start.textContent = "↺ De novo"; start.hidden = false; };
// tap the picture to pause or resume
bg.onclick = () => (bg.paused ? bg.play() : bg.pause());
