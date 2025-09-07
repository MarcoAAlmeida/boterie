# Telegram Bot Project Summary

## Completed Steps

1. Created project structure
2. Installed dependencies:
   - `grammy` - Telegram bot framework
   - `@cloudflare/workers-types` - Type definitions for Cloudflare Workers
   - `wrangler` - Cloudflare Workers CLI tool
3. Set up TypeScript configuration
4. Created bot code in `src/bot.ts` and `src/index.ts`
5. Configured `wrangler.toml` for Cloudflare Workers deployment

## Deployment Guide

### 1. Create Telegram Bot

1. Open Telegram and message [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow instructions to:
   - Set bot name
   - Set bot username
4. Save the API token provided

### 2. Configure Cloudflare

1. Log in to Cloudflare account:

   ```bash
   npx wrangler login
   ```

2. Set bot token as secret:

   ```bash
   npx wrangler secret put BOT_TOKEN
   ```

   When prompted, paste your Telegram bot token

### 3. Deploy

1. Navigate to the project directory:

   ```bash
   cd telegram-grammy-cloudflare-bot
   ```

2. Verify your Cloudflare login status:

   ```bash
   npx wrangler whoami
   ```

   If not logged in, you'll be prompted to authenticate.

3. Deploy to Cloudflare Workers:

   ```bash
   npx wrangler deploy
   ```

4. Monitor deployment:

   ```bash
   # List your workers
   npx wrangler worker list
   
   # View real-time logs
   npx wrangler tail telegram-grammy-cloudflare-bot
   ```

5. Note your deployed URL:
   `https://telegram-grammy-cloudflare-bot.*.workers.dev`

The deployment process will use the configuration from your `wrangler.toml`:

```toml
name = "telegram-grammy-cloudflare-bot"
main = "src/index.ts"
compatibility_date = "2025-09-05"
workers_dev = true

[observability.logs]
enabled = true
```

### 4. Set Up Webhook

1. Replace placeholders and run:

   ```bash
   curl -X POST https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook \
   -H "Content-Type: application/json" \
   -d '{"url":"https://your-worker-url.workers.dev"}'
   ```

### 5. Test Bot

1. Open Telegram
2. Find your bot by username
3. Send `/start` command
4. Verify you receive "Hello from Cloudflare Worker!"

## Project Structure

```
telegram-grammy-cloudflare-bot/
├── src/
│   ├── bot.ts      # Bot logic
│   └── index.ts    # Cloudflare Worker entry
├── docs/
│   └── index.md    # This documentation
├── wrangler.toml   # Cloudflare configuration
├── package.json    # Dependencies
└── tsconfig.json   # TypeScript configuration
```
