# Phase

## First

smallest POC

## Second Phase

Working on a multi-media project to recreate play scenes on Telegram channels.

### Components

#### 1. Narrator Bot

- Listens to channel messages
- When receives `/start`, notifies SceneDirector to begin sequence
- No other commands processed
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
