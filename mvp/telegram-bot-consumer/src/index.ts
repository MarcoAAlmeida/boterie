
import { Bot } from 'grammy';
import { MessageBatch } from './message_batch';


// Hardcoded config for MVP experiment
const BOTS_CONFIG = {
  narrator: {
    token: '7574421810:AAG8J6kTBqNNt4V4TkqkQYCXceRqGnXkUkU', 
    description: 'Narrator bot',
  },
  actor: {
    token: '8432669426:AAHY7yOuwuPyjEOFq0SwIepat2BZ8pWvv6M',
    description: 'Actor bot',
  },
} as const;

type BotId = keyof typeof BOTS_CONFIG;

interface QueueMessage {
  bot_id: BotId;
  message: string;
  scene_id: number;
  group_id: string;
}

interface TelegramMessageConsumerEnv {
  // In future, BOTS_CONFIG can be injected as secret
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
        const bot = new Bot(botConfig.token);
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
