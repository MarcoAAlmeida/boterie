# Boterie BFF (Durable Object)

This is the BFF for the boterie MVP, implemented as a Cloudflare Durable Object. It exposes a REST endpoint to trigger a scene, which enqueues a series of events to the `boterie-scene` queue for Telegram bots to play out a script.

## Architecture

- The Durable Object class is `SceneBff` (see `src/index.ts`).
- All requests are routed to a singleton instance of this Durable Object.
- The Durable Object exposes:
  - `POST /boterie/v0/scene/0/trigger`: Triggers the hardcoded scene (see `src/routes.ts`).
  - Enqueues a series of `message.updated` events to the queue, alternating between two bots, with increasing delay.

## Local Development

- Install dependencies: `pnpm install`
- Build: `pnpm build`
- Run locally: `pnpm dev` (uses Wrangler)

## Cloudflare Bindings

- `SCENE_BFF`: Durable Object binding for the BFF
- `BOTERIE_SCENE_QUEUE`: Cloudflare Queue for scene events

## Observability

- Logs are emitted for each enqueued event and on errors.

## See Also

- [docs/model/05.mvp.md](../../docs/model/05.mvp.md)


## Trigger Scene via curl

To trigger the hardcoded scene and enqueue events, use:

```
curl -X POST https://boterie-bff.marcoalmeida-dev-br.workers.dev/boterie/v0/scene/0/trigger
```
