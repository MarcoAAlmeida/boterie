# Telegram Queues Setup Guide

Complete setup guide for deploying the Phase 3 Telegram Queues system.

## Prerequisites

1. **Cloudflare Account** with Workers enabled
2. **Wrangler CLI** installed and authenticated
3. **Telegram Bot Tokens** for your bots

### Getting Telegram Bot Tokens

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Use `/newbot` command to create each bot
3. Save the bot tokens (format: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

## Step 1: Create Cloudflare Queues

Before deploying workers, create the required queues:

```bash
# Create the main queue
wrangler queues create boterie-scene

# Create the dead letter queue (optional but recommended)
wrangler queues create boterie-scene-dlq
```

### Verify Queue Creation

```bash
wrangler queues list
```

You should see both queues listed.

## Step 2: Configure Bot Tokens

The BotConsumer requires a `BOTS_CONFIG` secret containing bot configurations in JSON format.

### Example BOTS_CONFIG JSON

```json
{
  "narrator": {
    "name": "Narrator Bot",
    "token": "7123456789:AAHBfXYZ123abc456DEF789ghi012JKL345",
    "enabled": true
  },
  "actor": {
    "name": "Actor Bot", 
    "token": "7987654321:AAHmnoPQR789stu012VWX345yza678BCD901",
    "enabled": true
  }
}
```

### Set BOTS_CONFIG Secret

**Option 1: Using Wrangler CLI (Recommended)**

```bash
# Navigate to bot-consumer directory
cd bot-consumer

# Set the secret (replace with your actual bot tokens)
wrangler secret put BOTS_CONFIG
# When prompted, paste the JSON configuration above (with real tokens)
```

**Option 2: Using wrangler.toml file (NOT recommended for production)**

Add to `bot-consumer/wrangler.toml` (only for development):

```toml
[vars]
BOTS_CONFIG = '{"narrator":{"name":"Narrator Bot","token":"7123456789:AAHBfXYZ123abc456DEF789ghi012JKL345","enabled":true},"actor":{"name":"Actor Bot","token":"7987654321:AAHmnoPQR789stu012VWX345yza678BCD901","enabled":true}}'
```

**Option 3: Using Cloudflare Dashboard**

1. Go to Cloudflare Dashboard > Workers & Pages
2. Select your `bot-consumer` worker
3. Go to Settings > Variables
4. Add new variable:
   - Name: `BOTS_CONFIG`
   - Type: Secret
   - Value: The JSON configuration

### Configure Telegram Group ID

Set the target Telegram group ID where messages will be sent:

```bash
cd bot-consumer
wrangler secret put TELEGRAM_GROUP_ID
# Enter your group ID (e.g., -1001234567890)
```

Or add to `wrangler.toml`:

```toml
[vars]
TELEGRAM_GROUP_ID = "-1001234567890"
```

## Step 3: Deploy Workers

Deploy in the correct order (consumer before producer):

### Deploy BotConsumer First

```bash
cd bot-consumer
pnpm install
pnpm run build
wrangler deploy
```

### Deploy SceneEmitter Second

```bash
cd ../scene-emitter  
pnpm install
pnpm run build
wrangler deploy
```

## Step 4: Test the Setup

### Test SceneEmitter Endpoint

```bash
# Replace with your actual worker URL
curl -X POST https://scene-emitter.your-account.workers.dev/boterie/v1.0/scene/start
```

Expected response:
```json
{
  "success": true,
  "message": "Scene started successfully",
  "events_queued": 3
}
```

### Monitor BotConsumer Logs

```bash
cd bot-consumer
wrangler tail
```

You should see logs showing:
1. Queue messages being received
2. Bot tokens being resolved
3. Messages being sent to Telegram
4. Success confirmations

## Troubleshooting

### Common Issues

**1. "Cannot resolve bot token" error**
- Check that bot name in queue message matches BOTS_CONFIG keys exactly
- Verify BOTS_CONFIG secret is set correctly
- Ensure bot is enabled in configuration

**2. "Queue not found" error**
- Verify queues were created: `wrangler queues list`
- Check queue names match in wrangler.toml files

**3. "Telegram API error"**
- Verify bot tokens are valid and active
- Check that bots are added to the target Telegram group
- Ensure TELEGRAM_GROUP_ID is correct (negative number for groups)

**4. Messages not being processed**
- Check BotConsumer logs: `wrangler tail` 
- Verify queue consumer configuration in wrangler.toml
- Ensure BotConsumer was deployed before SceneEmitter

### Getting Telegram Group ID

1. Add your bot to the target group
2. Send a message in the group
3. Visit: `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`
4. Look for `"chat":{"id":-1001234567890}` - use this negative number
