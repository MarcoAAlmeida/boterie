# Telegram Queues - Phase 3

## Overview

This phase introduces a Cloudflare Queue Worker system to handle asynchronous processing for the Telegram bot ecosystem.

## Architecture Flow

1. **BoterieDashboard** → `POST /boterie/v1.0/scene/start` → **SceneEmitter**
2. **SceneEmitter** → Cloudflare Queue `boterie-scene` (with delays) → **BotConsumer**
3. **BotConsumer** → Telegram API → **Target Group**

## Components

> **Note**: BoterieDashboard will be developed in a later phase. For now, the SceneEmitter endpoint can be triggered directly via HTTP POST.

### SceneEmitter (`telegram-queues/scene-emitter`)

- Single HTTP endpoint: `POST /boterie/v1.0/scene/start` (no body required)
- Processes one POST request at a time
- Sends sequence of delayed events to `boterie-scene` queue
- Each event payload: `{ bot_name: string, message: string }`

#### Hardcoded Scene Events

When handling the POST request, SceneEmitter emits three events to the `boterie-scene` queue with cumulative delays:

1. `delay=0s, bot_name="narrator", message="the first cold shower"`
2. `delay=5s, bot_name="narrator", message="even the monkey seems to want"`
3. `delay=10s, bot_name="narrator", message="a little coat of straw"`

#### Implementation Requirements

- Cloudflare Worker with Queue producer binding to `boterie-scene`
- TypeScript with proper type definitions for queue messages
- Error handling for queue operations
- JSON response indicating success/failure

### BotConsumer (`telegram-queues/bot-consumer`)

- Consumes messages from `boterie-scene` queue
- Preconfigured with single `TELEGRAM_GROUP_ID` for Phase 3
- For each queue message:
  1. Extract `bot_name` and `message` from payload
  2. Lookup corresponding bot token from `BOTS_CONFIG`
  3. If bot cannot be resolved or any exception occurs, log error and continue
  4. Instantiate Grammy bot with that token
  5. Send `message` to the configured `TELEGRAM_GROUP_ID`

#### Telegram Bot Token Management

For managing multiple bot tokens, BotConsumer uses a single JSON configuration stored as a Cloudflare Worker secret. This approach stores all bot tokens and their metadata in a single `BOTS_CONFIG` environment variable containing a JSON object with bot configurations.

Each bot configuration includes the token, a human-readable name, and an enabled/disabled flag for easy management. A `BotConfigManager` class handles parsing the JSON configuration and provides methods to retrieve specific bot tokens, get all enabled bots, and validate bot access.

## Project Structure

```text
telegram-queues/
├── scene-emitter/          # Cloudflare Worker
├── bot-consumer/           # Cloudflare Worker + Queue Consumer
└── shared/                 # Shared types and utilities
```


