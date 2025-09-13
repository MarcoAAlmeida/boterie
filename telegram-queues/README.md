# Telegram Queues - Phase 3 Implementation

This directory contains the Phase 3 implementation of the Boterie project, introducing a Cloudflare Queue Worker system for asynchronous processing of Telegram bot messages.

## Architecture

```
BoterieDashboard → POST /boterie/v1.0/scene/start → SceneEmitter
SceneEmitter → Cloudflare Queue (boterie-scene) → BotConsumer  
BotConsumer → Telegram API → Target Group
```

## Components

### 1. SceneEmitter (`scene-emitter/`)
- **Purpose**: HTTP endpoint that triggers scene sequences
- **Endpoint**: `POST /boterie/v1.0/scene/start`
- **Function**: Sends hardcoded scene events to the `boterie-scene` queue with delays
- **Events**: 
  - `delay=0s, bot_name="narrator", message="the first cold shower"`
  - `delay=5s, bot_name="narrator", message="even the monkey seems to want"`
  - `delay=10s, bot_name="narrator", message="a little coat of straw"`

### 2. BotConsumer (`bot-consumer/`)
- **Purpose**: Processes messages from the queue and sends them to Telegram
- **Function**: Consumes `boterie-scene` queue messages and forwards them to configured Telegram group
- **Configuration**: Uses `BOTS_CONFIG` environment variable for bot token management

### 3. Type Definitions
- **Location**: Embedded within each worker's source code
- **Purpose**: TypeScript interfaces for queue messages, bot configurations, and API responses
- **Note**: Types are duplicated in each worker for simplicity and to avoid cross-project dependencies

## Deployment

Each component is a separate Cloudflare Worker with its own `wrangler.toml` configuration.

### SceneEmitter Deployment
```bash
cd scene-emitter
pnpm install
pnpm run build
wrangler deploy
```

### BotConsumer Deployment
```bash
cd bot-consumer
pnpm install
pnpm run build
wrangler deploy
```

## Configuration

### SceneEmitter
- No additional configuration required
- Uses queue producer binding to `boterie-scene`

### BotConsumer
- `BOTS_CONFIG`: JSON string with bot configurations
- `TELEGRAM_GROUP_ID`: Target Telegram group ID for messages

Example `BOTS_CONFIG`:
```json
{
  "narrator": {
    "name": "Narrator Bot",
    "token": "your_bot_token_here",
    "enabled": true
  }
}
```

## Testing

### Test SceneEmitter
```bash
curl -X POST https://your-worker.workers.dev/boterie/v1.0/scene/start
```

Expected response:
```json
{
  "success": true,
  "message": "Scene started successfully",
  "events_queued": 3
}
```

### Monitor BotConsumer
Check Cloudflare Worker logs to see queue message processing.

## Dependencies

- **grammy**: Telegram Bot API framework
- **@cloudflare/workers-types**: TypeScript definitions for Cloudflare Workers
- **TypeScript**: Language and build tool
- **wrangler**: Cloudflare Workers CLI
