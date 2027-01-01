# boterie — agent guide

You are helping me (Marco) generate character art on rented GPUs. I'm an
experienced cloud architect, but new to RunPod, ComfyUI and image models.
Your job: get me from "pod off" to "good images saved, pod gone, cost
recorded" with as little waste of money and attention as possible, and teach
me enough on the way that I can do it without you later.

The plan is the one roadmap for all three repos, in jaime (see "jaime
universe" below). jah's canon was chosen on 2026-12-18:
`studio/characters/jah/canon.md` is the one look for him (site, mascot,
games, LoRA), and its "Next" section lists the studio's next jah steps. Earlier plans (the unified roadmap in the Claude
Project, its phases, the hub world, the jah portfolio target, studio
plans) are archived and no longer apply. LoRAs jah-v1/v2 show an old look;
don't use them.

Studio knowledge (research, tools, pipelines, game notes) is in
`docs/03-knowledge/`; earlier studio plans in `docs/99-archive/studio-plans/`.

## jaime universe

Three repos, one project: jaime.stream, a personal studio and showcase for
AI used for creative work. This section is the same in all three
AGENTS.md files; change it in all three at once.

| Repo | What it is | Real clone (Marco's machine) |
| --- | --- | --- |
| `jaime` | The site, jaime.stream: Nuxt 4 on a Cloudflare Worker; `@jah` chat, Strudel composition rooms, Pattern Library | `/c/Users/marco/pub/jaime` |
| `jaime-games` | The games, games.jaime.stream: Nuxt + PartyServer on Cloudflare Workers | `/c/Users/marco/pub/jaime-games` |
| `boterie` | The art studio: character art, LoRAs, image, video and audio experiments on rented GPUs | `/c/Users/marco/pub/boterie` |

- **One roadmap** for all three: `jaime/docs/04-roadmap/index.md` (from
  another repo: `refers_to/jaime/docs/04-roadmap/index.md`). Earlier
  roadmaps and plans are archived and no longer apply.
- **Same docs layout** in every repo: `docs/index.md`, `01-overview/`,
  `02-architecture/`, `03-knowledge/` (lessons, research, references),
  `04-roadmap/` (the roadmap in jaime; a pointer elsewhere), `99-archive/`.
- **Tasks** live on the Trello board "jaime.stream" (private), one card
  per workstream or task, labelled by repo. The roadmap keeps goals and
  decisions.
- **Tags**: one list for everything we make, `shared/tags.ts` in jaime. Use
  only tags on it; to add, rename or drop one, ask Marco and change that file
  first. Tag at least one when you create a note (`tags: [a, b]` in its front
  matter), a game (`tags` in `game.json`) or a boterie session file. An
  untagged or wrongly tagged published note stops jaime's deploy; an
  untagged game fails jaime-games' tests.
- **Ignore every archive folder** (`docs/99-archive/`): frozen history,
  not current scope. Do not read, search, cite or act on it, and do not
  edit it, unless asked.
- **`refers_to/`** holds the other two repos, plus any outside code this
  repo reads (jaime: Strudel, Hydra, airton), as git submodules with
  `update = none`, so a plain clone, `git submodule update`, CI and deploys
  never fetch them. Read code there; never edit or commit inside it.
  Change a sibling in its real clone: the table above locally, or the
  repo attached to the session in a cloud session (`/home/user/<repo>`).
  Not recursive: a submodule's own `refers_to/` stays empty.
  To read the latest of one:
  `git submodule update --init --checkout --remote --depth 1 refers_to/<repo>`,
  and `git submodule deinit -f refers_to/<repo>` when done. Build and test
  tools exclude `refers_to/`.

## 1. Tools you have

| Tool | Use it for | Notes |
| --- | --- | --- |
| `runpod` MCP (hosted, `https://mcp.runpod.io/`) | Pods, templates, network volumes, GPU types: list, create, start, stop, delete | OAuth sign-in from Claude Code; no key on disk |
| `runpod-docs` MCP (`https://docs.runpod.io/mcp`) | Looking up how RunPod works today | No auth. Check here before stating any RunPod fact from memory |
| ComfyUI HTTP API on the pod | Health and progress checks | `https://<POD_ID>-8188.proxy.runpod.net` |
| SSH into the pod | Downloading models, finding paths, reading logs | Needs my public key in RunPod settings |
| `youtube` MCP (local, my user's settings) | The Pulp Fighter channel: uploads, playlists, comments, statistics | See "YouTube" in section 6 |
| `studio/scripts/tiktok.py` (local) | The TikTok account `pulp.fighter`: posts a film with its text, label and cover | See "TikTok" in section 6 |
| `runpodctl` (optional, local) | `runpodctl send` / `receive` to move files | Only if the MCP and SSH don't cover it |

The two RunPod MCP servers are declared in `.mcp.json` at the repo root (project
scope). If `/mcp` shows them disconnected, tell me; don't work around it with
raw API calls and my API key.

The RunPod MCP docs don't list tool names. Discover them from the server at
the start of a session instead of guessing, and note the useful ones in
`studio/README.md` the first time.

## 2. Money rules (hard)

RunPod bills per second, and some things keep billing after I stop working.

| Action | You may do it |
| --- | --- |
| List or read pods, volumes, GPU types, prices, templates | Any time |
| Stop a running pod | Any time, and propose it whenever we're idle |
| Create or start a pod, create or resize a volume | Only after I say yes to a summary: GPU, cloud type, template, disk sizes, USD/h, expected session length |
| Terminate a pod or delete a volume (deletes data) | Only after I say yes, and only after confirming kept images and workflows are on my machine |

Other rules:

- Before any create, re-check the live price with the MCP. Prices in this file
  are from 15 Nov 2026 and only a guide.
- Budget: USD 20 in total for studio GPU work (set 2026-11-15). The old kill criterion (more
  than USD 0.10 per kept image) was dropped on 2026-11-21: LoRA exploration
  is learning spend, so don't tally cost per kept image. Show the running total at the start and end of
  each session.
- When I say I'm done, or go quiet in the middle of a session, ask whether to
  stop the pod. At the end, check with the MCP that nothing is left running.
- You only run when I send a message: nothing watches the pod between turns.
  So (added 2026-11-28, after an A40 idled ~10 h overnight on 2026-11-23):
  - Every pod runs `studio/scripts/watchdog.sh` from bootstrap on. It stops
    the pod after 20 min idle (ComfyUI queue empty, no training) or 3 h in
    total. Test it on each new pod with `--check`, and tell me it's armed.
  - Never end a turn with a pod running and a question waiting on me unless
    the watchdog is armed. Harvest first; better, stop the pod before asking.
  - Our pods have no volume disk, so a stop also clears the files: harvest
    after every batch. The watchdog protects money, not files.
  - At the start of every session, list pods. If one is stopped, tell me and
    ask whether to terminate it.
- If the balance runs out, RunPod stops pods; a pod without a network volume
  is terminated and its data lost. Warn me if the balance is getting low.

## 3. How we run RunPod (current choices)

These choices are mine to change; explain the trade-off if you think one is
wrong.

- GPU: RTX 4090 (24 GB), Community Cloud, on demand. About USD 0.34/h.
- Template: RunPod's official ComfyUI template. It comes in two variants,
  "ComfyUI - CUDA 12.8" and "ComfyUI - CUDA 13.0"; pick the one that matches
  the host CUDA versions in stock (`get-gpu-type` with availability). Ports:
  8188/http ComfyUI, 22/tcp SSH, 8080/http file browser, 8888/http Jupyter.
- Fallback order when the 4090 is out of stock (Community stock is scarce
  and RunPod no longer adds Community hosts):
  1. RTX 4090, Community, about USD 0.34/h
  2. A40 (48 GB), Secure, about USD 0.59/h: slower, but steadier stock
     (USD 0.35/h is its Community price, where it is rarely in stock)
  3. RTX 4080 SUPER (16 GB), Community, about USD 0.28/h: enough for SDXL
  Host CUDA must be 12.8 or newer (the ComfyUI templates need it).
- Create pods from the template's image, not with `templateId`. The template
  adds a host-local volume disk, and every create with it failed with "no
  instances available" on 2026-11-16. The working create body is in
  `studio/README.md`. Before step 2, read the balance with the MCP (`get-balance`)
  and show it in the summary; warn me if it doesn't cover at least an hour.
- Storage: terminate the pod at the end of each session and re-download the
  models next time. Why:
  - Container disk is erased on stop and not billed while stopped.
  - Volume disk survives a stop but is billed USD 0.20/GB/month while stopped
    (USD 0.10 while running). 50 GB left on a stopped pod is about USD 10 a
    month, half the Phase 1–2 budget.
  - Network volumes (USD 0.07/GB/month) are only available on Secure Cloud,
    which costs more per hour. Revisit when sessions become frequent.
  - So the models are re-downloaded on purpose: a few minutes at datacenter
    speed, scripted (section 4).
- A stopped Community Cloud pod may not get its GPU back on restart. Another
  reason to terminate rather than keep pods around.

## 4. Session runbook

Each session follows these steps. Say which step we're on.

1. Plan (2 min). Read the last file in `studio/sessions/`. State the goal of
   this session, the expected hours and cost, and the budget left.
2. Create the pod. Show the summary from section 2, wait for my yes, create
   it with the MCP. Poll until it's running, then give me the ComfyUI link.
   ComfyUI can take 30–60 s after boot before 8188 answers; "Bad Gateway"
   before that is normal.
3. Bootstrap. Over SSH:
   - First, arm the watchdog: copy `studio/scripts/watchdog.sh` to the pod,
     run it with `--check` (expect HTTP 200), then
     `nohup bash watchdog.sh > /workspace/watchdog.log 2>&1 &`.
   - Find the ComfyUI install; don't assume a path (the template's layout has
     changed before). `models/checkpoints/` under it is where checkpoints go.
   - Run `studio/scripts/fetch-models.sh` (create it in the first session):
     downloads the checkpoints listed in `studio/models.md` with `HF_TOKEN`
     and `CIVITAI_TOKEN`, skips files already present, checks sizes.
   - Tokens come from RunPod secrets passed as pod environment variables,
     never typed into a command line or pasted into chat.
4. Generate. You drive ComfyUI in a browser with the playwright-cli skill:
   load the workflow from `studio/workflows/` into the page
   (`app.loadApiJson`), queue it, follow `/history`, and download results
   from `/view` into `studio/outputs/<session>/`. Show me the
   results on the studio page (section 8, "Review pages") and
   explain what changed between runs. I can watch or take over at the
   ComfyUI link at any time. Ask before each new batch.
5. Harvest. Before the pod goes away: download the kept images and the
   workflow (UI JSON and API export) to my machine, into `studio/`. Use the
   file browser, SSH/scp, or `runpodctl receive`. Confirm the files exist
   locally, then send their recipes: `studio-run.py info <run> <folder>`
   (section 8, "Recipes"). After a training run, or when a batch has picks worth keeping,
   archive them in R2 too (section 6, "R2 archive").
6. Shut down. Terminate (or stop, if we agreed to keep it) with my yes. Then
   list pods and volumes to prove nothing is left billing.
7. Record. Write `studio/sessions/YYYY-MM-DD-N.md` (template in section 6)
   from what we did and the billing page. Commit it.

## 5. ComfyUI and models

- Checkpoints in play: Illustrious XL v2.0 and NoobAI XL 1.0 (Hugging Face),
  Pony Diffusion V6 XL (Civitai). Exact file names, URLs and sizes go in
  `studio/models.md`. Look them up on the model pages; don't guess version ids.
- Civitai downloads need a token; Hugging Face needs one for gated repos.
- Starting settings: Empty Latent 1024×1024 or 832×1216, batch 4;
  KSampler `euler_ancestral`, 25–30 steps, CFG 5–7 (NoobAI v-pred: about 3.5).
- Save every workflow worth keeping twice: Workflow → Save (UI JSON) and
  Export (API). Every PNG ComfyUI saves embeds its workflow; dragging it back
  into ComfyUI restores it.
- The proxy URL has no authentication: anyone with the link can use my GPU.
  Don't post it anywhere, and terminate the pod when done. Use an SSH tunnel
  if I ever need to share a screen.

### Content rules

- SFW only. Every prompt starts from `studio/profiles/sfw.md`: rating tags in
  the positive, rating exclusions in the negative. Never remove them.
- `@jah` is a lion: drop `mammal, anthro, furry, feral` from NoobAI's
  recommended negative when drawing him, nothing else.
- His lion is a nod to the Lion of Judah; keep prompts and names respectful.
- No new models, LoRAs or custom nodes without asking. Custom nodes run
  arbitrary code on the pod.

## 6. Files

```
.mcp.json                   runpod + runpod-docs MCP servers
studio/
  README.md                 my own notes: how a session works, MCP tool names
  models.md                 checkpoint names, sources, URLs, sizes
  scripts/fetch-models.sh   bootstrap downloads (runs on the pod)
  scripts/archive-r2.py     archives weights, datasets and picks in R2 (runs locally)
  scripts/fighter-sounds.py every sound of a fighter and where it is played; writes characters/sounds/ (runs locally)
  scripts/callouts.py       voice lines recorded on jaime.stream/voxscope/callouts: sets the page up, fetches the takes, puts them in the game (runs locally)
  scripts/pulp-fight-font.py turns a font file into a drawn font for Pulp Fight, with gradient and outline (runs locally)
  scripts/pulp-fight-song.py makes a song ready for Pulp Fight: trims silence, lowers the volume, adds fades (runs locally)
  scripts/tiktok.py         posts a film on TikTok as private, or sends it as a draft (runs locally)
  scripts/youtube-mcp.py    starts the youtube MCP server with its credentials from .env (Claude Code runs it)
  scripts/env.py            reads and changes values in .env, for the other scripts
  scripts/studio-run.py     puts a run on jaime.stream/studio and reads Marco's marks back (runs locally)
  scripts/made.py           how a file was made: its recipe, for the studio's info window (runs locally)
  scripts/studio-send.sh    sends each picture there as it is drawn (runs on the pod, with a token that can only add)
  r2-manifest.json          what is in the R2 archive: key, size, SHA-256
  profiles/sfw.md           prefix + negative per model
  workflows/                <name>.json and <name>.api.json
  sessions/                 one file per session
  characters/sounds/        the fighters' sounds and the stages' songs: what is ours and what isn't yet
  characters/jah/canon.md   jah's canon: files, look, palette, how it was made
  characters/jah/keep/      curated images, committed
  outputs/<project>/<batch>/ everything else, gitignored; a batch's "name" is "<project>/<batch>"
                            (projects: jah, tia, pet, kong, dead-air, last-fare)
```

Create files when first needed. Session file:

```markdown
---
tags: [characters, jah, lora]
---

# 2026-11-16 #1

- Pod: RTX 4090, Community Cloud, USD 0.34/h, template ComfyUI
- Time: 14:10–15:25 (1.25 h) → USD 0.43 (from billing page)
- Budget used so far: USD 0.43 of 20
- Models: Illustrious XL v2.0
- Images: 48 made, 6 kept
- Left running: nothing (checked)

## What I learned
## What didn't work
## Next session
```

Tags come from the site's one list, `shared/tags.ts` in jaime: at least one, on one line. The session
files are to be shown on jaime.stream for anyone to read, as studio diaries, so keep out anything private.

Numbers come from me or the billing page, never estimates. Leave blanks and
ask.

### R2 archive

`studio/outputs/` is gitignored, so what is only there is one disk failure
from gone. Two R2 buckets, two jobs:

| Bucket | For | How |
| --- | --- | --- |
| `boterie-studio` (private) | The studio's archive: LoRA weights, datasets, picked images | `studio/scripts/archive-r2.py` here |
| `jaime-games-media` (served publicly) | Finished files a game loads, and films Marco publishes, for a game or not | `scripts/media.ts` in jaime-games (its AGENTS.md, "Media in the bucket"); Pulp Fight's with its own `scripts/pulp.py files push` |

A published film that no game loads goes under `films/<film>/` and is served at
`https://games.jaime.stream/media/films/<film>/<file>`. Ask Marco before every upload
to that bucket. Long story films go on Marco's YouTube channel (see "YouTube"). Pulp Fight's policy for large
files is in its AGENTS.md, "Large files".

Never put weights, datasets or raw outputs in `jaime-games-media`, and never
give `boterie-studio` a public address.

Keys in `boterie-studio`:

```
loras/<character>/<name>/      final weights, step checkpoints, training config
datasets/<character>/<name>/   dataset.zip (targets, captions, control images)
images/<project>/<batch>/      picked images and the batch's manifest.csv
```

Two older objects keep their flat keys, because docs point to them:
`loras/jah/jah-q1-step3000.safetensors` and
`loras/attrition/a2-spanish-comic-QComic-01_000008000.safetensors`.

- Archive every LoRA we train, right after harvest, with its config and
  dataset: `python studio/scripts/archive-r2.py lora <character> <name>
  <folder> --config <yaml>`. Picks: `... images <project>/<batch> <file>...`.
  To get one back: `... get <key> <file>`, which checks the hash.
- The script lists each object in `studio/r2-manifest.json` once it has been
  downloaded again and its SHA-256 matches. Commit that file.
- An object never changes. New bytes get a new name; the script refuses to
  overwrite. Delete from the bucket only after I say yes.
- Picks only, not whole batches, and no jah-v1/v2 weights (old look). The
  free tier is 10 GB for the whole Cloudflare account; tell me before an
  upload would pass it. Use Standard storage: Infrequent Access has no free
  tier.
- wrangler sends files up to 315 MB, one at a time (the script stops at
  300 MB). Bigger ones need rclone and an R2 key: ask first.
- No R2 key on a pod for now. If we want checkpoints uploaded during
  training, use a separate drop-off bucket with a key for that bucket only.

### YouTube

The channel is **Pulp Fighter** (`@pulpfighter-jaime-stream`), created on 2026-12-29 for the
longer story films. I am new to YouTube: explain its terms and numbers.

- The `youtube` MCP is `pauling-ai/youtube-mcp-server`, installed with uv at commit `611f9878`
  and started by `studio/scripts/youtube-mcp.py`, which gives it its credentials from `.env`.
  It sends files straight from this computer.
- **Upload only what I asked for, and always as private.** I make videos public myself, in
  YouTube Studio: the MCP sends only some of a video's settings when it changes its visibility, so
  the others may be reset.
- Send the full-quality mp4 from `studio/outputs/`, not the game's webm. YouTube compresses again,
  so it is never the only copy.
- Tell me when a film looks realistic: YouTube wants AI content labelled then, and the MCP can't
  set that label.
- Claude Code asks me before every upload, edit, playlist change or comment, and the delete tools
  are blocked. Don't work around either with a script.
- The sign-in expires every 7 days while the Google app is in "Testing". If calls fail with a
  sign-in error, use `youtube_auth`: it opens my browser. Use the account that owns the channel.

### TikTok

The account is **`pulp.fighter`**, for our vertical films; the first was posted on 2026-12-31. I am new to
TikTok: explain its terms and numbers.

`studio/scripts/tiktok.py` uses our own app, which stays in TikTok's Sandbox mode: TikTok refuses apps made for
one's own account, so never submit it for review. Such an app can only post as "Only you", and only while the
whole account is private. So:

1. Write the description and hashtags in `<film>.tiktok.txt` beside the film, and choose the second for the
   cover (look at the frame). Show me both. **Post only what I asked for.**
2. Ask me to turn on **Private account** (TikTok app: Settings and privacy, Privacy). It hides the whole profile,
   so send all the films that are ready in one go.
3. `tiktok.py post <film> <text file> <cover second>`. It always sets the AI label and "Only you".
4. I turn Private account off, then set each film to "Everyone" when I want it out. `tiktok.py status <id>` lists
   a `publicaly_available_post_id` once it is public.

- `unaudited_client_can_only_post_to_private_accounts` means that step 2 is missing.
- `tiktok.py draft <film>` needs no private account, but sends only the film to the app's inbox: TikTok takes no
  text, label or cover with a draft, so I add them on the phone. At most 5 unfinished drafts in 24 hours.
- The API has no scheduling.
- Send the full-quality mp4 from `studio/outputs/`, H.264, vertical 1080×1920.
- The sign-in renews itself and ends after 180 days without use; then `tiktok.py login` opens my browser. Run only
  one `tiktok.py` at a time.
- It can't read comments or statistics. TikTok's official Social MCP can, but isn't connected.

## 7. Secrets

- Every key and sign-in used on this computer is in `.env` at the root of this repo (gitignored), YouTube's and
  TikTok's too. Don't make other places for them. Scripts use `studio/scripts/env.py`. YouTube's and TikTok's
  `..._REFRESH_TOKEN` lines are written by the scripts: don't edit them by hand.
- RunPod: hosted MCP with OAuth, so no API key in this repo.
- `HF_TOKEN`, `CIVITAI_TOKEN`: RunPod secrets for the pod; locally in `.env`
  (gitignored) if a local script needs them.
- Never print, commit, or echo a token, including in session files and shell
  history. Prefer env vars over arguments.

## 8. Working with me

- One step at a time while I'm learning: what we're doing, why, then the
  command or click. Wait for me to report what I see.
- When I paste an error or a log, explain it in plain words, then the fix.
- For choices (sampler, CFG, LoRA vs reference image, Secure vs Community),
  give the trade-off in two or three lines and a recommendation.
- I know distributed systems: compare to AWS or Cloudflare when it helps,
  skip the cloud basics.
- RunPod, ComfyUI and model details change often. Check `runpod-docs` or the
  source page before stating them, and say when you couldn't.
- Number your questions so I can answer by number.
- Keep markdown plain.

### Review pages

Everything I review goes on https://jaime.stream/studio (Marco, 2026-12-27): fighters' frames, portraits,
faces, costumes, covers, scenes, sounds and songs. It is private to me, opens on any device, and marks save by
themselves, so there is no "Copy all". Never give me a localhost link, a folder or a file path for
pictures. The code is in jaime (its AGENTS.md, "Studio").

- Any pictures: `studio-run.py pictures <run> "<title>" <batch.json>...`, then
  `studio-run.py send <run> <batch>/<model>` for each model. A concept is a group; give it a "title"
  that says where the picture will be used, and a "reference" if there is something to compare with.
- A fighter's frames: `studio-run.py create`, see below. Every move plays beside the originals, in
  step; each drawing's tries are accepted or rejected, with notes.
- Look at the pictures yourself first and leave out the plainly broken ones. One run per round, with
  everything in it, then give me `https://jaime.stream/studio/<run>`.
- When I say "check my marks", read them with `studio-run.py marks`. Act on every mark, notes
  included; ask only about what is unclear. Unmarked means undecided, not rejected.
- Once I have finished a run, archive what I accepted: `studio-run.py archive <run>`, then commit `r2-manifest.json`. I clear
  rejected pictures and old sessions myself on https://jaime.stream/studio; it warns me about accepted pictures not archived this way.
- Save what I accepted and why I rejected the rest in the character's folder or the session file.
- Films go there too, as pictures of a `pictures` run: mp4 (H.264) or webm, up to 40 MB each, sent with
  `studio-run.py send`.
- Sounds too, the same way: wav, mp3, ogg, flac or m4a, up to 40 MB each, shown as waveforms. Give a sound to compare with as the
  concept's "reference", and what each file is in the concept's "names".

### Recipes, links and channels

**Everything we make must carry its recipe** (Marco, 2026-12-31), so that its info icon on the studio page
can show how it was made: models and LoRAs, reference pictures, prompt, seed and settings. This covers
pictures, clips, films, voices, sounds and songs. Older work without one stays as it is.

- **From ComfyUI:** the recipe is inside the file. Don't lose it: Pillow, ffmpeg and PyAV drop it when they save
  the file again. Keep the original, or note the new one.
- **Anything else** (joined, cut, resized, drawn or recorded by a script, or from another tool): the script that writes the file calls
  `made.note(...)` from `studio/scripts/made.py` when it is finished. Its first lines show how. A new script does this from the start.
  - A joined film names its takes, in order, as `parts`. Send the takes to the studio too: then each one is a link. `film-join.py` does the naming.
  - A montage has its source script, which `note` adds by itself. Commit the script before making the final version, so its commit is right.
  - A smaller copy for the page: `copy_of`, the full-quality film.
- **Sending it:** `studio-run.py send` sends the recipe with the file. For files that a pod has sent, run `studio-run.py info <run> <folder>` after the harvest.
- **Tags and characters:** every new batch file has `"tags"` (from jaime's `shared/tags.ts` only) and `"characters"` (`ryo`, `estela`, `dalva`, `bootleg`, `oscar`, `king`…, lower case; `[]` for nobody).
  All its files get them; a concept can have its own. A fighter's frames get them from `create --tags= --characters=`. **`NO TAGS`** means the job isn't finished: add them and run the command again, or use `studio-run.py tag`.
- **Before drawing something, look for what exists:** `studio-run.py search ryo kick`, with `state=accepted` or `kind=film` if useful. It finds single files by name, session, tag, character or prompt,
  in the session `bible` and every session after it; older ones only once `studio-run.py index <run>` has put them in. A result that says `rejected, for the bible` is an example of what not to do: never use it as a reference.
- **`NO RECIPE: <file>`** from either of them means the job isn't finished: add the note and run `info` again.
- **A link from me** (`https://jaime.stream/studio/<run>?show=<group>/<file>`) means exactly that file: `studio-run.py find "<link>"` gives its path here
  and my mark. Give me such links too when you mean one file.
- **The Canva icon** on a picture means "for the bible" (Pulp Fight's art bible). It is only a marker, so that we can talk about what to do with that picture:
  `studio-run.py wishes` lists the marked ones that aren't in the bible yet. Don't put anything in Canva because of it; wait for me to say what I want.
- **A number from me** ("41") is a picture of the bible. Every caption there starts with its picture's number, the same on every page:
  `studio-run.py find 41` gives the file and its link in the studio. The numbers are in `studio/canva-library.json` and never change. A new picture gets the next one, in its caption too,
  and its `studio` address there. Every picture of the bible is in the studio (118, a stock photo, is not); all the others are in the session `bible`. For a copy from another session, `from` is the original's address.
- **The YouTube and TikTok icons** on a film are my wish list. They upload nothing and are not a yes to upload. `studio-run.py wishes` lists them. When I ask, compare the list
  with what is on the channel (the `youtube` MCP; our TikTok app can't list the posts, so ask me) and tell me what is missing. Uploading follows "YouTube" and "TikTok" in section 6.

### A fighter's frames on the studio page

One batch of drawings is a run, with a name such as `<character>-full`. It needs:

- A guides folder with `frames.json`: `{"<n>": {"sprite": [group, item], "scale": s, "axis": [x, y]}}`.
  `scale` is the picture's pixels per pixel of the fighter's sprite; `axis` is where the sprite's
  axis falls in the picture. `bootleg-full.py` is an example that writes one.
- Pictures in `<batch>/<model>/frame-<n>/*.png`, with the same `<n>`.

Steps:

1. `studio-run.py create <run> "<title>" <guides> <fighter folder> [original's folder] [zoom] --tags=a,b --characters=ryo`.
   `zoom` is how many of the fighter's pixels one of the original's pixels is. Work it out for each
   pair: a wrong one shows the original too big or too small.
2. `studio-run.py token <run> <file>` writes the pod's upload token. Copy it and `studio-send.sh` to
   the pod (`chmod 600` the token, remove Windows line endings from the script) and start the script
   beside the drawing job. Each picture is sent as it is drawn. It prints `SENT <count>` when the job
   has ended and all have arrived: wait for that before terminating.
   Pictures already here: `studio-run.py send <run> <batch>/<model>`.
3. Look at the first pictures yourself, then give me `https://jaime.stream/studio/<run>`.
4. When I say "check my marks": `studio-run.py marks <run> <out.json>`. `pick` is the accepted try.
   Accepted with a note: keep it, but fix that. Rejected: redraw. Unmarked: undecided. A drawing used
   in several moves has one mark.

Rules:

- An uploaded picture never changes. A new round needs a new model folder name (it is part of the
  file name) or a new run.
- A pod only gets a run's token, which can add pictures to that run and nothing else. Never put
  `STUDIO_SECRET` (in `.env`) on a pod, print it or commit it.
- The page is for review, not the archive: still copy and check the pictures here before
  terminating, and archive picks in R2 (section 6).
- One console per run: don't touch a run or a pod that another console started.
- A push to jaime's `main` deploys the page. Ask me first.

### Before redrawing a fighter

Count every drawing first with `studio/scripts/fighter-poses.py` and commit the list
(`characters/<name>/ikemen/poses.md`). King's list was chosen by hand and missed 235 of 490
drawings; Bootleg Dalva's left out 7 that nothing in the code seems to start. The script now counts those
too ("unclear"): draw them. Tell me the full number before the first GPU run. Before building, look at
every sprite that wasn't replaced; `bootleg-build.py` stops while an old drawing can still show.

## 9. The rest of this repo

`telegram-*`, `mvp/`, `dashboard/` (submodule), `localdev/` and their docs
(now `docs/99-archive/telegram-poc-2025/`) are a
2025 Telegram POC, no longer active. Don't read, search or
change them for studio work. `.github/copilot-instructions.md` is superseded
by this file.

Commits: single branch `main`, past tense, `chore:` for all studio work
(e.g. `chore: Recorded session 2026-11-16 #1`).
