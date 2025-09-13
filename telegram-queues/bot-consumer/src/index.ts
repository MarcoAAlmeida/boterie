import { Bot } from 'grammy';

interface QueueMessage {
    bot_name: string;
    message: string;
}

interface BotConfig {
    name: string;
    token: string;
    enabled: boolean;
}

type BotsConfig = Record<string, BotConfig>;

interface BotConsumerEnv {
    BOTS_CONFIG: string; // JSON string containing BotsConfig
    TELEGRAM_GROUP_ID: string;
}

export class BotConfigManager {
    private config: BotsConfig;

    constructor(configJson: string) {
        try {
            this.config = JSON.parse(configJson);
        } catch (error) {
            console.error('Failed to parse BOTS_CONFIG:', error);
            this.config = {};
        }
    }

    getBotToken(botName: string): string | null {
        const botConfig = this.config[botName];
        if (!botConfig) {
            console.warn(`Bot configuration not found for: ${botName}`);
            return null;
        }

        if (!botConfig.enabled) {
            console.warn(`Bot is disabled: ${botName}`);
            return null;
        }

        return botConfig.token;
    }

    getAllEnabledBots(): Array<{ name: string; config: BotConfig }> {
        return Object.entries(this.config)
            .filter(([_, config]) => config.enabled)
            .map(([name, config]) => ({ name, config }));
    }

    validateBotAccess(botName: string): boolean {
        const token = this.getBotToken(botName);
        return token !== null;
    }
}

export default {
    async fetch(request: Request, env: BotConsumerEnv): Promise<Response> {
        return new Response('BotConsumer is running - queue processing only', {
            status: 200,
            headers: { 'Content-Type': 'text/plain' },
        });
    },

    async queue(batch: MessageBatch<QueueMessage>, env: BotConsumerEnv): Promise<void> {
        const configManager = new BotConfigManager(env.BOTS_CONFIG);
        const targetGroupId = env.TELEGRAM_GROUP_ID;

        console.log(`Processing batch of ${batch.messages.length} messages`);

        for (const message of batch.messages) {
            try {
                const { bot_name, message: text } = message.body;

                console.log(`Processing message for bot: ${bot_name}, message: "${text}"`);

                // Get bot token from configuration
                const botToken = configManager.getBotToken(bot_name);
                if (!botToken) {
                    console.error(`Cannot resolve bot token for: ${bot_name}`);
                    message.ack(); // Acknowledge the message to prevent reprocessing
                    continue;
                }

                // Create Grammy bot instance
                const bot = new Bot(botToken);

                // Send message to the configured Telegram group
                await bot.api.sendMessage(targetGroupId, text);

                console.log(`Successfully sent message from ${bot_name}: "${text}"`);

                // Acknowledge successful processing
                message.ack();
            } catch (error) {
                console.error(`Failed to process message for bot ${message.body.bot_name}:`, error);
                
                // Retry the message (don't ack it, let it be retried)
                // The message will be automatically retried based on wrangler.toml config
                message.retry();
            }
        }
    },
};
