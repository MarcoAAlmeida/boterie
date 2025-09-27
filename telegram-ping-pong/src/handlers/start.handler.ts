import { Bot, Context } from "grammy";

export function setupStartCommand(bot: Bot, botName: string): void {
  console.log(`[${botName}] Setting up /start command handler`);
  
  bot.command("start", async (ctx: Context) => {
    console.log(`[${botName}] Received /start command`);
    
    if (ctx.chat?.type !== 'private') {
      console.log(`[${botName}] Ignoring /start from non-private chat`);
      return;
    }

    try {
      // Show typing indicator for 2 seconds
      await ctx.api.sendChatAction(ctx.chat.id, "typing");
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      let message = `Hello! I am the ${botName} v0.14\nYou can use /healthcheck to check my status.`;
      
      if (botName === "ActorBot") {
        message += "\nYou can also use /ping to send a 'ping!' message to the target group.";
      } else if (botName === "NarratorBot") {
        message += "\nYou can also use /pong to receive a reaction.";
      }
      
      await ctx.reply(message);
      console.log(`[${botName}] Replied to /start command`);
    } catch (error) {
      console.error(`[${botName}] Error replying to /start:`, error);
      await ctx.reply('Error: Something went wrong.');
    }
  });
}
