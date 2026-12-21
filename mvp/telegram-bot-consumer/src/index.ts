
import { Bot } from 'grammy';
import { MessageBatch } from './message_batch';


// The bots' tokens are Worker secrets, never in the code:
//   npx wrangler secret put NARRATOR_BOT_TOKEN
//   npx wrangler secret put ACTOR_BOT_TOKEN
const BOTS_CONFIG = {
  narrator: { secret: 'NARRATOR_BOT_TOKEN', description: 'Narrator bot' },
  actor: { secret: 'ACTOR_BOT_TOKEN', description: 'Actor bot' },
} as const;

type BotId = keyof typeof BOTS_CONFIG;

interface QueueMessage {
  bot_id: BotId;
  message: string;
  scene_id: number;
  group_id: string;
}

interface TelegramMessageConsumerEnv {
  NARRATOR_BOT_TOKEN?: string;
  ACTOR_BOT_TOKEN?: string;
}

export default {
  async queue(batch: MessageBatch<QueueMessage>, env: TelegramMessageConsumerEnv): Promise<void> {
    console.log(`[queue] Received batch of ${batch.messages.length} messages`);
    for (const msg of batch.messages) {
      const { bot_id, message, group_id } = msg.body;
  const botConfig = BOTS_CONFIG[bot_id as BotId];
      if (!botConfig) {
        console.error(`[queue] Bot config not found for bot_id: ${bot_id}`);
        msg.ack();
        continue;
      }
      try {
        const token = env[botConfig.secret];
        if (!token) throw new Error(`secret ${botConfig.secret} is not set`);
        const bot = new Bot(token);
        console.log(`[queue] Sending message as ${bot_id} to group ${group_id}: ${message}`);
        await bot.api.sendMessage(group_id, message);
        console.log(`[queue] Message sent successfully by ${bot_id}`);
        msg.ack();
      } catch (err) {
        console.error(`[queue] Error sending message for bot_id ${bot_id}:`, err);
        msg.retry();
      }
    }
  },

  async fetch(request: Request): Promise<Response> {
    return new Response('TelegramMessageConsumer is running (queue only)', {
      status: 200,
      headers: { 'Content-Type': 'text/plain' },
    });
  },
};
