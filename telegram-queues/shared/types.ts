export interface QueueMessage {
    bot_name: string;
    message: string;
}

export interface BotConfig {
    name: string;
    token: string;
    enabled: boolean;
}

export type BotsConfig = Record<string, BotConfig>;

export interface SceneEmitterEnv {
    BOTERIE_SCENE_QUEUE: Queue<QueueMessage>;
}

export interface BotConsumerEnv {
    BOTS_CONFIG: string; // JSON string containing BotsConfig
    TELEGRAM_GROUP_ID: string;
}

export interface StartSceneResponse {
    success: boolean;
    message: string;
    events_queued?: number;
}
