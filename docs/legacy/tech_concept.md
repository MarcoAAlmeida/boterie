# Technical Concepts for Boterie

## Core Bot API Methods

### Character Appearance Management
1. **Profile Photo Management**
   ```typescript
   // Upload new profile photo
   photos.uploadProfilePhoto({
     file: InputFile  // photo or video file
   })

   // Get current photos
   photos.getUserPhotos({
     user_id: number,
     offset: number,
     limit: number
   })

   // Delete photos if needed
   photos.deletePhotos({
     id: InputPhoto[]  // array of photo IDs to remove
   })
   ```

2. **Name Management**
   ```typescript
   // Set bot's name (visible in chat)
   bot.api.setName(name: string)
   
   // Set bot's description
   bot.api.setDescription(description: string)
   ```

### Message Handling
1. **Basic Messages**
   ```typescript
   messages.sendMessage({
     peer: InputPeer,
     message: string,
     parse_mode: 'MarkdownV2' | 'HTML'  // for rich text formatting
   })
   ```

2. **Rich Media**
   ```typescript
   // Send photos/media during dialogue
   messages.sendMedia({
     peer: InputPeer,
     media: InputMedia,
     message: string  // caption
   })
   ```

## Implementation Strategy

### Character State Management
```typescript
interface CharacterState {
  photoId: string;
  displayName: string;
  currentRole: string;
  lastPhotoChange: Date;
}

class CharacterManager {
  private states: Map<string, CharacterState>;
  private readonly MIN_PHOTO_CHANGE_INTERVAL = 30000; // 30 seconds

  async updateCharacterAppearance(
    botId: string, 
    newState: Partial<CharacterState>
  ): Promise<boolean> {
    // Implement rate-limited state changes
  }
}
```

### Scene Management
```typescript
interface SceneDefinition {
  duration: number;
  characters: {
    botId: string;
    states: CharacterState[];
    dialogueLines: string[];
  }[];
}

class SceneManager {
  async executeScene(scene: SceneDefinition): Promise<void> {
    // Handle character transitions and dialogue
  }
}
```

## Deployment Considerations

### Cloudflare Workers Integration

#### Single-Worker Multi-Bot Architecture

```typescript
// Bot Configuration in KV
interface BotConfig {
  botId: string;
  token: string;
  name: string;
  active: boolean;
  settings?: {
    allowedChats?: number[];
    rateLimit?: number;
  };
}

// Queue Message Structure
interface QueueMessage {
  botId: string;
  chatId: number;
  text: string;
  type: 'text' | 'command' | 'response';
  metadata?: Record<string, unknown>;
}

// Bot Manager
class BotManager {
  private bots: Map<string, Bot> = new Map();
  
  async initializeBots(kv: KVNamespace): Promise<void> {
    const { keys } = await kv.list({ prefix: 'bot:' });
    for (const key of keys) {
      const config = await kv.get<BotConfig>(key.name, 'json');
      if (config?.active) {
        this.bots.set(config.botId, new Bot(config.token));
      }
    }
  }
}
```

#### Architecture Components

- **KV Storage**: Stores bot configurations and states
- **Message Queue**: Handles asynchronous message processing
- **Bot Manager**: In-memory management of active bot instances
- **Single Worker**: Processes all bot updates and queue messages

### Resource Management

1. **Photo Storage**
   - Pre-upload all character photos
   - Store photo IDs in KV storage
   - Implement cleanup for unused photos

2. **State Persistence**
   - Use Cloudflare KV for scene definitions
   - Cache active character states
   - Implement recovery mechanisms

## Rate Limiting Strategy

### Profile Changes

```typescript
class RateLimiter {
  private changes: Map<string, Date>;
  
  canChangeProfile(botId: string): boolean {
    const lastChange = this.changes.get(botId);
    if (!lastChange) return true;
    
    const now = new Date();
    return now.getTime() - lastChange.getTime() >= 30000;
  }
}
```

### Message Sending

- Implement per-bot message queues
- Respect Telegram's rate limits
- Buffer messages during high activity

## Error Handling

### Recovery Scenarios

1. Failed photo changes
2. Message delivery failures
3. Scene interruptions

### Logging Strategy

```typescript
interface BotEvent {
  type: 'photo_change' | 'name_change' | 'message';
  success: boolean;
  error?: Error;
  timestamp: Date;
}

class EventLogger {
  async logEvent(event: BotEvent): Promise<void> {
    // Implement logging to monitor bot behavior
  }
}
```

## Future Considerations

1. **Scaling**
   - Bot pool management
   - Multi-channel support
   - Parallel scene execution

2. **Performance**
   - Cache optimization
   - Resource cleanup
   - State synchronization

3. **Monitoring**
   - Rate limit tracking
   - Error rate monitoring
   - Scene execution metrics
