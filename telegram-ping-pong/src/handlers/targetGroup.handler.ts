import { Bot, Context } from "grammy";

export function setupTargetGroupMessageHandler(bot: Bot, botName: string, targetGroupId: number): void {
  console.log(`[${botName}] Setting up target group message handler for group ID: ${targetGroupId}`);
  
  // Only process messages from the target group
  bot.on("message", async (ctx: Context) => {
    // Skip if not from target group
    if (ctx.chat?.id !== targetGroupId) {
      return;
    }

    // Log the message from target group
    const messageType = ctx.message?.text ? "text" : "non-text";
    const messageContent = ctx.message?.text || JSON.stringify(ctx.message);
    console.log(`[${botName}] Received ${messageType} message from target group: ${messageContent}`);
    
    // You can add additional processing logic here if needed
  });
}
