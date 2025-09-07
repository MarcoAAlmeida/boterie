import { Bot, Context } from "grammy";

export function setupHealthcheckCommand(bot: Bot, botName: string): void {
  bot.command("healthcheck", async (ctx: Context) => {
    const timestamp = new Date().toISOString();

    // Get the bot's own username
    const me = await bot.api.getMe();

    // Use JSON.stringify to log the complete objects
    console.log(`[${botName}] Bot info (me): ${JSON.stringify(me, null, 2)}`);

    // Log chat info with JSON.stringify
    if (ctx.chat) {
      console.log(`[${botName}] Chat info: ${JSON.stringify(ctx.chat, null, 2)}`);
    }

    // Log sender info with JSON.stringify
    if (ctx.from) {
      console.log(`[${botName}] Sender info: ${JSON.stringify(ctx.from, null, 2)}`);
    }
    
    // Log message with JSON.stringify
    if (ctx.message) {
      console.log(`[${botName}] Message info: ${JSON.stringify(ctx.message, null, 2)}`);
    }
    
    // Log the complete update object
    if (ctx.update) {
      console.log(`[${botName}] Update object: ${JSON.stringify(ctx.update, null, 2)}`);
    }

    await ctx.reply(`${botName} is alive v0! Timestamp: ${timestamp}`);
  });
}
