# Message Flow

## Basic Sequence

1. User sends `/start` command
2. NarratorBot notifies Scene Director to start sequence
3. Scene Director decides "ping" should be sent (as first message or after a "pong")
4. Scene Director tells Narrator to say "ping"
5. NarratorBot sends "ping" to channel
6. Scene Director waits for NarratorBot to notify that ANY message was received in channel
7. After notification, Scene Director waits for minimum delay (10s)
8. Scene Director decides "pong" should be sent (after a "ping")
9. Scene Director tells Character to say "pong"
10. Character sends "pong" to channel
11. Scene Director waits for NarratorBot to notify that ANY message was received in channel
12. After notification, Scene Director waits for minimum delay (10s)
13. Repeat from step 3 until timeout (5 minutes by default)

## Key Points

- NarratorBot does not need to validate message content
- Only our bots will be speaking in the channel
- Scene Director controls the message sequence
- NarratorBot just needs to notify when ANY message appears in the channel
- Scene Director already knows what message it told which bot to send
- Minimum delay (10s) is enforced between messages
- Scene times out after 5 minutes (configurable)
- There is no need for a webhook for characterBot

## Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant NarratorBot
    participant SceneDirector
    participant CharacterBot
    participant Channel

    User->>NarratorBot: /start
    NarratorBot->>SceneDirector: startScene()
    
    loop Until timeout (5 min)
        SceneDirector->>NarratorBot: say("ping")
        NarratorBot->>Channel: sends "ping"
        Channel->>NarratorBot: message received
        NarratorBot->>SceneDirector: onMessage()
        Note over SceneDirector: Waits 10s
        
        SceneDirector->>CharacterBot: say("pong")
        CharacterBot->>Channel: sends "pong"
        Channel->>NarratorBot: message received
        NarratorBot->>SceneDirector: onMessage()
        Note over SceneDirector: Waits 10s
    end

    SceneDirector->>Channel: timeout message
    Note over SceneDirector: Scene ends
```
