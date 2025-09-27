# BotConsumer

Cloudflare Worker that consumes messages from the `boterie-scene` queue and sends them to Telegram.

## Queue Processing

- Consumes messages from `boterie-scene` queue
- Looks up bot token using `BotConfigManager`
- Creates Grammy bot instance
- Sends message to configured Telegram group

## Configuration

### Environment Variables

- `BOTS_CONFIG`: JSON string with bot configurations
- `TELEGRAM_GROUP_ID`: Target Telegram group ID

### Example BOTS_CONFIG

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

### Setting BOTS_CONFIG Secret

```bash
cd bot-consumer
wrangler secret put BOTS_CONFIG
# Paste the JSON configuration when prompted
```

## Build and Deploy

```bash
pnpm install
pnpm run build
wrangler deploy
```

## Monitoring

Check Cloudflare Worker logs to monitor queue message processing and any errors.
