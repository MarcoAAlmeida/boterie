# Boterie Telegram Message Consumer (Cloudflare Worker)

This worker consumes messages from the `boterie-scene` Cloudflare Queue and sends them to a Telegram group using the appropriate bot.

## Features

- Listens to the `boterie-scene` queue.
- Two bots ("narrator" and "actor"), their tokens read from Worker secrets.
- Sends messages to a hardcoded Telegram group using the Grammy API.
- Logs all key actions and errors for observability.

## Local Development

1. Install dependencies:
   ```bash
   pnpm install
   ```
2. Run locally (with Wrangler):
   ```bash
   pnpm dev
   ```

## Cloudflare Deployment

1. Set up your `wrangler.toml` with the correct queue binding and environment variables if needed.
2. Deploy the worker:
   ```bash
   pnpm deploy
   ```
   or
   ```bash
   npx wrangler deploy
   ```
3. Make sure your queue (`boterie-scene`) exists and is bound to this worker in `wrangler.toml`.

## Configuration

- **Bot tokens**: Worker secrets, never in the code: `npx wrangler secret put NARRATOR_BOT_TOKEN` and `npx wrangler secret put ACTOR_BOT_TOKEN`.
- **Queue Binding**: Ensure `boterie-scene` is bound in `wrangler.toml`.

## Observability

- Logs are emitted for each processed message and on errors.
- Use Cloudflare Workers Observability tools to monitor logs and events.

## See Also

- [docs/model/05.mvp.md](../../docs/model/05.mvp.md)
- [../bff/README.md](../bff/README.md)

