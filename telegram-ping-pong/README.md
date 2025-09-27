# Telegram Ping Pong Bot

A simple Telegram bot setup with two bots: a Narrator and an Actor that can interact in the same Telegram group.

## Setup

1. Create two bots using BotFather:
   - NarratorBot
   - ActorBot

2. Add both bots to a group and make them administrators

3. Configure environment variables in `wrangler.toml`:
   - `NARRATOR_BOT_TOKEN` - Your narrator bot token
   - `CHARACTER_BOT_TOKEN` - Your actor bot token
   - `TARGET_GROUP_ID` - Your group ID (will be displayed in logs when you run `/healthcheck` in the group)

## Available Commands

- `/healthcheck` - Check if the bot is alive and display chat information
- `/start` - Simple greeting (in private chats only)

## Development

```bash
# Install dependencies
npm install

# Run locally
npx wrangler dev

# Deploy to Cloudflare Workers
npx wrangler deploy
```

## Setting up Webhooks

For each bot, you need to set up a webhook to receive updates:

```bash
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://your-worker.your-subdomain.workers.dev/webhook/narrator
https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=https://your-worker.your-subdomain.workers.dev/webhook/actor
```
