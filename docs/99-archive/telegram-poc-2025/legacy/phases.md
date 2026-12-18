# Phases

Working on a multi-media project to recreate play scenes on Telegram channels.

| tag | Description                                     |
| --- | ----------------------------------------------- |
| 0.2 | simple ping pong between Narrator and Character |
| 0.1 | smallest possible POC                           |

## 0.2 - ping pong - 20250907

implemented on folder '/telegram-ping-pong'

Two bot tokens can be supplied as secrets to cloudfare:

- NARRATOR_BOT_TOKEN
- CHARACTER_BOT_TOKEN

This will be a different worker than the one on deployed on sub-project "telegram-grammy-cloudfare-bot"

### Components

#### 1. Narrator Bot

- Listens to channel messages
- When receives `/start`, notifies SceneDirector to begin sequence
- No other commands processed, while sequence is in motion
- Does not speak directly - waits for SceneDirector to tell it what to say

#### 2. Character Bot

- Passive component - does not listen to channel
- Only speaks when SceneDirector tells it to
- Says "pong" when instructed

#### 3. SceneDirector (Main Controller)

- Controls all bot communications
- Keeps track of last speaking bot
- Manages timing:
  - 10 second delay between messages (configurable)
  - 5 minute total duration (configurable)
- Sequence control:
  1. Tells Narrator to say "ping"
  2. Waits 10 seconds
  3. Tells Character to say "pong"
  4. Repeats until timeout
  5. sends a message to channel, informing of timeout
  6. Narrator bot can process '/start' commands again

### Technical Implementation

- Single Cloudflare Worker hosting all components
- grammY framework for bot implementations
- Webhook endpoint needed only for Narrator:

  ```text
  /webhook/narrator
  ```

- Character bot needs no webhook - purely reactive to SceneDirector

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Narrator
    participant SceneDirector
    participant Character

    User->>Narrator: /start
    Narrator->>SceneDirector: notifyStart()
    loop For 5 minutes
        SceneDirector->>Narrator: say("ping")
        Note right of SceneDirector: Waits 10s
        SceneDirector->>Character: say("pong")
        Note right of SceneDirector: Waits 10s
    end
```

## 0.1 - 20250906

smallest POC
