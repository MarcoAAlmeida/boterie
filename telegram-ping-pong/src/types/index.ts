export interface Env {
    NARRATOR_BOT_TOKEN: string;
    CHARACTER_BOT_TOKEN: string;
    TARGET_GROUP_ID?: string;
}

export type BotType = 'narrator' | 'actor';

// Type for initiator of ping-pong sequence
export type SequenceInitiator = 'actor' | 'narrator';
