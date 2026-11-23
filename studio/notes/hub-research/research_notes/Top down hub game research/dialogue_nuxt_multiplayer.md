# Dialogue layer, Nuxt 4 embedding, and multiplayer on Cloudflare for the jaime.stream hub

Research date: 2026-11-23. About 20 tool calls. Several primary pages (WorkAdventure docs, boardgame.io changelog, Colyseus docs) could not be fetched or gave thin results; those points are in Gaps. Where a point comes from the researcher's prior knowledge and was not checked this session, it is marked "(prior knowledge, unverified)".

## 1. Dialogue/narrative systems for the web (Ink, Yarn Spinner, Twine, JSON trees)

### Takeaway
Ink + inkjs is the only mature, MIT-licensed narrative runtime with an active JS port and a free editor (Inky). Yarn Spinner has no official JS runtime in 2026, only young community ports. For "host greets, one choice (Enter/Back)" a typed JSON/TS dialogue tree is enough to start. Moving to Ink later is cheap because Ink's runtime model (lines, tags, choices) maps onto the same scene-card UI.

### Cited Findings
- Ink is released under the MIT license. Its JS port, inkjs, is community-maintained, is "usually one major version behind" the main engine, and is what Inky bundles for web export — [inkle/ink README](https://github.com/inkle/ink)
- At runtime the story exposes `currentChoices`, and you pick one with `ChooseChoiceIndex(i)`. Choices use `*` with nesting, and gather points (`-`) rejoin the flow — [inkle/ink README](https://github.com/inkle/ink)
- inkjs is MIT and has zero dependencies. `inkjs/full` includes the compiler; the default import is lighter. Typings come from `inkjs/types`. Usage is `new inkjs.Story(json)`, `story.Continue()`, `story.currentChoices`, plus `variablesState`. The README has a table mapping inklecate to inkjs versions (inklecate 1.2.0 ↔ inkjs 2.3.0) — [y-lohse/inkjs](https://github.com/y-lohse/inkjs)
- inkjs releases page: v2.4.0 (marked Latest) on 17 Feb, v2.3.2 on 07 Apr, v2.3.1 on 18 Nov, v2.3.0 on 28 Aug. The page shows no years — [inkjs releases](https://github.com/y-lohse/inkjs/releases). IFWiki dates v2.3.1 to 18 Nov 2024 — [IFWiki: Inkjs](https://www.ifwiki.org/Inkjs)
- Inky, the ink editor (MIT, © 2016 inkle Ltd), is a desktop IDE with play-as-you-write, error highlighting and JSON export — [inkle/inky](https://github.com/inkle/inky). An engines database lists Inky 0.15.2 as the latest release, dated 5 May 2026 — [enginesdatabase.com](https://enginesdatabase.com/engine/inky). Inky 0.15.0 shipped inkjs 2.2.3 — [newreleases.io](https://newreleases.io/project/github/inkle/inky/release/0.15.0)
- inkle still ships its own games on ink. TR-49 is a recent inkle title — [inkle press kit TR-49](https://www.inklestudios.com/press/tr-49/)
- Yarn Spinner: the "Yarn Spinner in 2026" post lists Unity, Unreal and Godot integrations and a web playground ("Try Yarn Spinner"). It says the compiler and runtime stay free and open source. It does not mention an official JS runtime — [Yarn Spinner in 2026](https://yarnspinner.dev/blog/yarn-spinner-in-2026/)
- Community JS options for Yarn: `yarn-spinner-runner-ts` v0.1.5 targets Yarn Spinner 3.x and has a React adapter. Its own compatibility checklist says variables are stored but not substituted into line text, and it has very few downloads — [yarn-spinner-runner-ts README](https://unpkg.com/yarn-spinner-runner-ts@0.1.5-c/README.md), [compatibility checklist](https://app.unpkg.com/yarn-spinner-runner-ts@0.1.5-c/files/docs/compatibility-checklist.md), [pkgstats](https://www.pkgstats.com/pkg:yarn-spinner-runner-ts). `bondage.js` is an older Yarn 2.x-era parser — [npm bondage](https://npmjs.com/package/bondage)
- The Rust `yarnspinner_runtime` crate reached 0.8.0 in March 2026. It is a work in progress without official support and is not a JS option (WASM would be a DIY path) — [docs.rs yarnspinner_runtime](https://docs.rs/yarnspinner_runtime)

### Inferences
- Ink features relevant later (prior knowledge, unverified this session): knots (`=== greet_host ===`) and stitches, sticky choices `+` versus once-only `*`, `VAR` globals, `#tags` per line (usable for `#portrait:smile`, `#action:enter`), `EXTERNAL` functions bound with `story.BindExternalFunction`, `story.ObserveVariable`, and state save/load via `story.state.toJson()`/`LoadJson`. One compiled `.ink.json` per host, or one story with a knot per house.
- Fit for "host greeting + Enter/Back": a TS object `{ hostId, portrait, lines: string[], choices: [{label:'Enter', action:{type:'navigate', to:'/app/composition/<id>?load=<patternId>'}}, {label:'Back', action:{type:'close'}}] }` is ~20 lines of code, has no dependency, and is easy to generate from D1 per composition room. Ink becomes worth it once there are branches, conditional lines based on visit count (Ink tracks this natively), or writers who want an editor.
- Bridge pattern: whichever format is used, put it behind a small `DialogueRunner` interface (`next(): {text, tags} | {choices}`, `choose(i)`). The JSON tree and inkjs can then be swapped without touching the Vue scene card.
- Twine/Twee (Harlowe/SugarCube) is built for whole-page hypertext stories that own the DOM. It is a poor fit for embedding a single choice in a game overlay. Prior knowledge; no 2026 source fetched.
- Dialogic is a Godot-only addon (prior knowledge). The "Dialogic-style" idea (timeline of events: text, portrait change, choice, signal) is easy to copy with a JSON array of events.
- AI angle specific to jaime: because @jah and hosts are AI chat participants (Workers AI), a hybrid is natural. Authored Ink/JSON gives the fixed greeting and the Enter/Back choice, and an optional "talk" choice hands off to the LLM. Keep navigation choices authored, not generated.

### Gaps
- The exact year of inkjs v2.4.0 (17 Feb) is not shown on the releases page. It is most likely 2026, given v2.3.1 = Nov 2024 per IFWiki. That is an inference.
- No measured bundle size for inkjs was found (the README gives none). Check with bundlephobia or `pnpm build` output.
- No 2026 status for Twine 2 / Twee 3 / Chapbook was checked.

## 2. Web visual-novel presentation libraries (Monogatari, Ren'Py web, Tuesday JS, Pixi'VN)

### Takeaway
Full VN engines want to own the whole page and its save/menu systems. For one scene card overlaid on a hub, a Nuxt UI modal or slideover (portrait + text + buttons) is simpler and themeable. Pixi'VN is the most active Pixi-based option, but it is GPL-3.0, which matters if jaime is not GPL.

### Cited Findings
- Pixi'VN is a TypeScript VN library on PixiJS, under GPL-3.0, by DRincs Productions. npm snapshots show versions up to 1.8.1, and it has React templates — [Pixi'VN README](https://github.com/DRincs-Productions/pixi-vn/blob/main/README.md), [npm @drincs/pixi-vn](https://npmjs.com/package/%40drincs%2Fpixi-vn), [pixi-vn-react-template](https://github.com/DRincs-Productions/pixi-vn-react-template), [Pixi'VN site](https://pixi-vn.web.app)
- Monogatari is an MIT "simple web visual novel engine" that does not use Pixi — [Monogatari repo](https://github.com/ceets/Monogatari)
- VN.js (PIXI 5.x) was archived on 10 May 2021, an example of Pixi VN helpers lapsing — [ash-r1/VN.js](https://github.com/ash-r1/VN.js)

### Inferences
- Ren'Py web export (prior knowledge) produces a self-contained WASM/Emscripten build. It is heavy (multi-MB) and runs in an iframe. It can't easily share state with Nuxt, so it is a poor fit.
- Tuesday JS (prior knowledge) is a small JSON-driven VN engine with its own editor. Its maintenance status in 2026 was not verified.
- Recommendation: render the scene card as a Vue component (Nuxt UI `UModal` or a custom absolutely-positioned panel) over the canvas. The portrait is a PNG from the jah/host art pipeline, the text has a typewriter effect, and there are two `UButton`s. Pixi only pauses input while the card is open.

### Gaps
- Last-commit dates for Monogatari, Pixi'VN, Tuesday JS and Ren'Py web were not verified this session.

## 3. Embedding PixiJS (or Phaser) in Nuxt 4 / Vue 3

### Takeaway
Create the Pixi `Application` client-side only (`.client.vue` component or `<ClientOnly>`). It must be initialised with `await app.init()` (v8 is async). Keep game state (player position, last door) in a module-level singleton or Pinia store, not in the canvas. Then decide between destroying and recreating the app on route change (simple, reload assets from the cache) and keeping it alive (`<NuxtPage keepalive>`) for an instant return. Overlay Vue UI with normal DOM stacked above the canvas.

### Cited Findings
- PixiJS v8 must be initialised asynchronously: `new Application()` then `await app.init({...})`, then append `app.canvas` — [PixiJS v8 migration guide](https://pixijs.com/8.x/guides/migrations/v8), [PixiJS Application guide](https://pixijs.com/8.x/guides/components/application)
- `resizeTo` accepts `window` or an HTMLElement. `destroy()` takes `removeView` as its first argument and `{children, texture, textureSource}` as its second. `autoStart` defaults to true — [PixiJS Application guide](https://pixijs.com/8.x/guides/components/application)
- Teardown pitfall: with PixiJS 8.13+, navigating away from and back to a Pixi view crashed (`destroy` on undefined) until both `releaseGlobalResources` and `removeView` were set to true on destroy. This was reported in pixi-react, but the pattern applies to any SPA framework — [pixi-react PR/issue 639](https://github-users.yhajoa.workers.dev/pixijs/pixi-react/pull/639)
- PixiJS 8.16.0 release notes (latest v8 blog post found) — [PixiJS 8.16.0](https://pixijs.com/blog/8.16.0)
- Nuxt `<NuxtPage>` has a `keepalive` prop (boolean or KeepAliveProps) to preserve page state. It is off by default and can be set per page via `definePageMeta`. `pageKey` controls re-render. Because `<NuxtPage>` uses `<Suspense>`, the new page mounts before the old one unmounts, which differs from typical Vue — [Nuxt 4 docs: NuxtPage](https://nuxt.com/docs/4.x/api/components/nuxt-page)
- Nuxt recommends `<ClientOnly>` with a fallback slot for client-only rendering (skeleton loader) — [Nuxt releases](https://redirect.github.com/nuxt/nuxt/releases)
- Vue/Nuxt wrappers exist (`vue3-pixi`, `vue3-pixi-nuxt`) for declarative Pixi in Vue templates — [vue3-pixi README](https://cdn.jsdelivr.net/npm/vue3-pixi@1.0.2/README.md), [vue3-pixi-nuxt](https://www.npmjs.com/package/vue3-pixi-nuxt)

### Inferences
- Recommended shape for jaime:
  1. `components/HubGame.client.vue` mounts a `div ref`. `onMounted` calls `game.mount(el)` and `onBeforeUnmount` calls `game.unmount()`.
  2. `game` is a plain TS module (`app/game/hub.ts`) that owns the Pixi `Application`, the ticker, input and the scene graph. Vue never makes Pixi objects reactive (wrapping Pixi objects in `ref()` causes heavy proxy overhead and bugs; use `shallowRef` or none). Prior knowledge.
  3. Pinia store `useHubStore` holds the serialisable state: `playerPos`, `facing`, `lastDoorId`, `dialogOpen`, `activeHostId`. The game writes on door enter, and Vue reads it to show the scene card.
  4. On "Enter": the game pauses (`app.ticker.stop()`), the store records `lastDoorId`, and `navigateTo('/app/composition/<id>?load=<patternId>')`. On return to `/`, the game re-mounts and spawns at `doors[lastDoorId].spawn` (one tile in front of the door, facing away). Persist `lastDoorId` in `sessionStorage` too, so it survives a hard reload or a direct link back.
  5. Simple first: destroy on unmount with `destroy({removeView:true, releaseGlobalResources:true}, {children:true})`. `Assets` keeps a cache, so re-entry is fast. Try `keepalive` only if re-init cost is noticeable. With keepalive, use `onDeactivated`/`onActivated` to stop and start the ticker, because a kept-alive canvas keeps rendering otherwise.
- SSR: Pixi touches `window`/`document`/WebGL at import time in some paths. Import it dynamically inside `onMounted` (`const { Application } = await import('pixi.js')`), or rely on `.client.vue`, so the Worker SSR bundle never evaluates it. Render an SSR fallback (title + "Enter the hub" link + accessible list of rooms) for SEO, no-JS and crawlers.
- Overlays: position the canvas `absolute inset-0` and the Nuxt UI dialog above it via teleport (Nuxt UI modals teleport to body). Block game keyboard input while `dialogOpen` (check the store in the input handler) so arrow keys don't move the player behind the modal.
- Assets: use Pixi v8 `Assets.init({manifest})` with bundles (`hub-core`, `hub-hosts`) and `Assets.loadBundle`. Serve the files from `public/` or R2 behind Cloudflare cache. Spritesheets come from the animation pipeline.
- Phaser 3 vs Pixi v8: Phaser brings scenes, arcade physics, a Tiled loader and input out of the box. Pixi is lighter and only renders, so a top-down hub needs a small custom collision and tilemap layer (or `@pixi/tilemap`). The jah platformer plan already targets Pixi, so staying on Pixi shares code. Prior knowledge.

### Gaps
- No authoritative Nuxt + Pixi v8 blog post covering route teardown was found. The pattern above is synthesised from the Pixi and Nuxt docs and the pixi-react issue.
- `releaseGlobalResources` is not documented on the Pixi Application guide page fetched. Confirm it in the API reference.
- The exact `definePageMeta({ keepalive })` syntax was not quoted on the fetched page.

## 4. Multiplayer on Cloudflare (Durable Objects, PartyServer, boardgame.io, Colyseus, Agents SDK)

### Takeaway
Live hub presence works well with one Durable Object per hub map/room. Use WebSockets via the Hibernation API, or PartyServer, which jaime-style code can adopt with little friction and which ships y-partyserver for Yjs. Clients send position at 5–10 Hz only while moving, and the DO broadcasts batched snapshots that clients interpolate. On Workers Paid this costs cents to low dollars a month at hobby scale. Turn-based minigames fit boardgame.io via bgio-partykit (one DO per match), but boardgame.io itself appears to be in low-maintenance mode and bgio-partykit is a 0.1.0 third-party package. Colyseus does not run on Workers.

### Cited Findings
- Durable Objects pricing on Workers Paid: 1M requests/month included, then USD 0.15/M. Duration: 400,000 GB-s included, then USD 12.50 per million GB-s, billed on 128 MB per object. Incoming WebSocket messages are billed 20:1 (100 messages = 5 requests), and opening a connection counts as 1 request. Outgoing messages and protocol pings are free. `setWebSocketAutoResponse` replies incur no duration charge. Minimum is USD 5/month — [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)
- SQLite-backed DO storage: 25B rows read, 50M rows written and 5 GB-month included, then USD 0.001/M reads, USD 1.00/M writes, USD 0.20/GB-month. Billing target date was 7 Jan 2026 — [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)
- Cloudflare's worked example with hibernation (100 objects × 100 sockets, 1 msg/min each, 10 ms handlers) costs USD 20.65/month, against USD 142.95 for a comparable non-hibernating chat — [DO pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)
- How hibernation works: `ctx.acceptWebSocket(ws)`, and the DO may be evicted while clients stay connected. In-memory state is lost and the constructor reruns on the next message. Duration is not billed while hibernated. Alarms, in-flight requests and `setTimeout`/`setInterval` prevent hibernation. `serializeAttachment` stores up to 16,384 bytes per connection. Batch small messages into fewer frames. Pings are auto-answered. With compatibility date ≥ 2026-04-07 the runtime auto-replies to Close frames — [DO WebSockets best practices](https://developers.cloudflare.com/durable-objects/best-practices/websockets/)
- PartyKit: Cloudflare acquired PartyKit in April 2024 — [Cloudflare blog](https://blog.cloudflare.com/cloudflare-acquires-partykit), [PartyKit blog](https://blog.partykit.io/posts/partykit-is-joining-cloudflare/). The `cloudflare/partykit` monorepo (ISC licence) now hosts `partyserver` (DO-based rooms, lifecycle hooks, broadcast), `partysocket` (reconnecting client), `y-partyserver` (Yjs), `partysub` (pubsub over N DOs), `partysync` (experimental DO→client state sync), `partywhen` (scheduling) and `hono-party`. The README still says "Work in Progress". It has 720 commits, 1.3k stars and 62 open issues — [cloudflare/partykit](https://github.com/cloudflare/partykit). PartyServer does not auto-infer DO bindings or migrations the way the old PartyKit CLI did — [threepointone/partyserver](https://github.com/threepointone/partyserver)
- Version numbers for partyserver differ across mirrors (0.5.6 on jsDelivr, 0.5.3 on Socket) — [jsDelivr README](https://cdn.jsdelivr.net/npm/partyserver@0.5.6/README.md), [Socket](https://socket.dev/npm/package/partyserver/overview/0.5.3)
- Cloudflare Agents SDK state sync: `this.setState()` persists to SQLite and broadcasts to all connected clients. Clients use `useAgent` (React) and can `setState` back. `validateStateChange` can reject changes and `onStateChanged(state, source)` runs after a change. State survives restarts and hibernation — [Agents: store and sync state](https://developers.cloudflare.com/agents/api-reference/store-and-sync-state/)
- boardgame.io: the GitHub repo shows no Releases entries; it has 59 open issues and 14 open PRs — [boardgame.io releases](https://github.com/boardgameio/boardgame.io/releases). Changelog location — [CHANGELOG.md](https://www.github.com/boardgameio/boardgame.io/blob/main/docs/documentation/CHANGELOG.md)
- bgio-partykit 0.1.0 is "a library and CLI for deploying boardgame.io multiplayer games to Cloudflare Workers using PartyKit" with no client changes. It uses one DO per match and claims the full boardgame.io lobby REST API. Only one third-party listing was found — [pkgstats: bgio-partykit](https://www.pkgstats.com/pkg:bgio-partykit)
- Colyseus: no official Cloudflare Workers/DO support was found. Third-party tutorials list it as an alternative to DO game servers, not an integration — [tech-insider DO game server guide](https://tech-insider.org/cloudflare-durable-objects-game-server-setup-2026/)
- A Cloudflare blog shows a real-time multiplayer game run entirely on Workers + DOs over WebSockets — [Building real-time games using Workers, DOs and Unity](https://blog.cloudflare.com/building-real-time-games-using-workers-durable-objects-and-unity)

### Inferences
- Rough cost model for hub presence (derived from the cited prices; assumptions stated):
  - One hub DO, 10 Hz position updates while moving. A moving player sends 36,000 msgs/hour, which bills as 1,800 requests. Even 100 player-hours of movement a month (3.6M msgs) is 180k billable requests, inside the 1M included.
  - Duration: a tick loop (`setInterval`) or a constant message stream keeps the DO awake. Awake 8 h/day for 30 days = 864,000 s × 0.125 GB ≈ 108,000 GB-s, inside the 400,000 included. Awake 24/7 ≈ 324,000 GB-s, still inside. Paying beyond USD 5/month needs many concurrently active rooms (for example 5 hubs awake 24/7 ≈ 1.6M GB-s, about USD 15 extra).
  - Takeaway: at jaime.stream scale, presence is effectively covered by the USD 5 Workers Paid minimum. Design so that the server tick runs only while at least one client is connected and moving. Otherwise rely on hibernation and pure relay.
- Presence protocol suggestion: clients send `{x,y,dir,anim,seq}` at 10 Hz only while input changes. The DO keeps the latest state per connection (in memory plus `serializeAttachment` for the spawn point) and broadcasts a batched snapshot at 5–10 Hz (or relays immediately). Clients render remote avatars about 100–150 ms in the past and lerp between snapshots. Use authoritative-lite rules: the server clamps speed and teleport distance. Send join/leave and name/avatar as separate events. Use JSON first, then binary (msgpack/ArrayBuffer) if needed.
- Sharding: one DO per hub instance (for example `hub:main`). If it gets busy, cap at N players per instance and spill to `hub:main-2`, like Gather's member caps. One DO is single-threaded, so many hundreds of 10 Hz players in one room would be the limit to test.
- Fit:
  - Live hub presence: raw DO hibernation API or PartyServer (`onConnect`/`onMessage`/`broadcast`, plus partysocket's reconnect for free). jaime already uses DOs with Yjs, so y-partyserver could also replace a hand-rolled Yjs DO.
  - Turn-based minigames: boardgame.io (moves, turns, phases, secret state, lobby) via bgio-partykit, one DO per match. Risk: boardgame.io is low-activity and bgio-partykit is 0.1.0. Pin versions and keep game logic pure so it could move to a hand-written DO.
  - Agents SDK `setState`: good for low-frequency shared state (room topic, who's hosting, @jah's mood), not for 10 Hz positions, since every `setState` persists to SQLite and costs row writes. Use it for the AI host per house.
  - Colyseus: needs a Node server (VM/container), so it doesn't fit a Workers-only stack.

### Gaps
- No 2026 release date was confirmed for partyserver or boardgame.io (the boardgame.io changelog wasn't fetched). The last boardgame.io npm release was 0.50.x circa 2022–2023 (prior knowledge, unverified), so treat it as maintenance mode until checked.
- The bgio-partykit source repo and maintainer were not found. Verify on npm/GitHub before depending on it. The jaime-games plan should note this.
- Measured per-DO message throughput limits for game ticks were not found in official docs this session.
- Whether Cloudflare "Agents" has an official non-React client (`AgentClient`) was not confirmed on the fetched page.

## 5. Comparable products: Gather, WorkAdventure, Habbo

### Takeaway
All three map spatial zones to conversations. WorkAdventure is the closest open-source analogue: Tiled JSON maps, Phaser client, and named areas that trigger actions (open a website or co-website, join a meeting room). That matches "walk into a house → scene card → open /app/composition/<id>". Gather 2.0 (Sept 2025) is a rebuilt, closed product with proximity video and member caps per space.

### Cited Findings
- WorkAdventure is open source and self-hostable. The repo's top-level services include `play` (front end + WebSocket server), `back` (room state/game logic), `map-storage`, `libs`, `desktop` and `synapse` (Matrix chat). Its LiveKit config files suggest LiveKit for video — [workadventure/workadventure](https://github.com/workadventure/workadventure)
- A deployment guide lists the services `play` (front + WebSocket server), `back` (room state and game logic), `mapstorage` (maps volume at `/maps`), chat upload and favicon, backed by Redis. It pins v1.34.4. Maps built in Tiled are uploaded as ZIP or linked from elsewhere, and editing in Tiled is recommended over the built-in map editor — [Railway WorkAdventure template](https://railway.com/deploy/workadventure.md)
- Historically a "pusher" container sat between front and back as a dispatcher. Older docs required Tiled JSON maps (Tiled 1.3+) with an object layer named `floorLayer` and a `start` layer for spawn — [Kraut.World WorkAdventure fork README](https://git.kraut.space/Kraut.World/server/raw/commit/66ec11176be449a540c6d9c9d78bbf738af0c2ed/README.md), [LibreAdventure](https://pagure.io/libreadventure). These are 2020–21 era docs and may be outdated.
- Gather 2.0 was offered to teams from 15 Sep 2025 and rebuilt "from the ground up". Spaces are capped (up to 100 or up to 500 members at once by tier). Audio/video gets clearer as you walk closer and fades as you walk away. The office builder is "Gather Studio", and the roadmap includes AI agent presence in spaces — [What's New in Gather 2.0](https://www.gather.town/whats-new-2-0), [Compare Gather versions](https://www.gather.town/compare), [Gather roadmap](https://www.gather.town/roadmap), [Spatial audio & video](https://support.gather.town/hc/en-us/articles/15909782743444)
- Gather rebuilt its audio pipeline after 2.0 launch quality complaints — [createwith.com](https://www.createwith.com/tool/gather-town/updates/gather-town-rebuilds-audio-pipeline-from-scratch-to-fix-reliability-issues-in-20)

### Inferences
- WorkAdventure patterns worth copying (prior knowledge of its docs/scripting API, unverified this session): maps are Tiled JSON with object-layer "areas" carrying properties (`openWebsite`, `openWebsiteTrigger: onaction` shows a "press SPACE to open" prompt, `jitsiRoom`/meeting rooms, `silent`, `exitUrl` to go to another map). The scripting API offers `WA.room.area.onEnter('name')`, `WA.ui.displayActionMessage` and `WA.nav.openCoWebSite`. For jaime: author the hub in Tiled, give each door an object with properties `{ composition: '<id>', pattern: '<patternId>', host: '<hostId>' }`, and have the game read those to build the scene card. The data stays in the map, not in code.
- WorkAdventure keeps the live position channel (play/pusher → back) separate from map storage and from video. jaime would do the same: hub DO for presence, D1/R2 for maps and rooms, existing composition DOs for Yjs.
- Habbo (prior knowledge): isometric hotel where each room is a user-owned space you enter from a navigator. "Room = social space" is the same mental model as "house = composition room".
- Licence: WorkAdventure has historically used AGPL-3.0 with a Commons Clause (prior knowledge). The fetched page did not show the LICENSE, so verify before copying code or assets.

### Gaps
- The official WorkAdventure architecture doc URL tried (`docs.workadventu.re/developer/architecture/`) returned 404. Current architecture is inferred from the repo layout and a deploy guide.
- The WorkAdventure licence was not confirmed this session.
- Habbo was not researched with sources.

## Image URLs for presentation captions

- Inky editor (animated GIF): https://github.com/inkle/inky/raw/master/resources/screenshot.gif. Source page [inkle/inky](https://github.com/inkle/inky). The repo is MIT; the screenshot's licence is not stated separately, so assume © inkle Ltd and credit it.
- WorkAdventure office map: https://github.com/workadventure/workadventure/raw/master/README-MAP.png. Source page [workadventure/workadventure](https://github.com/workadventure/workadventure). Licence not confirmed (see Gaps), so credit "WorkAdventure / TheCodingMachine" and verify before public reuse.
- Gather: no direct image URL was captured. Gather marketing images are proprietary; link to [What's New in Gather 2.0](https://www.gather.town/whats-new-2-0) instead of embedding.
