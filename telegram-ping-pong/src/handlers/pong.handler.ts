import { Bot, Context } from "grammy";
import { CoordinatorService } from "../services/coordinator.service";

export function setupPongCommand(bot: Bot, botName: string, targetGroupId: number, coordinatorService?: CoordinatorService): void {
  console.log(`[${botName}] Setting up /pong command handler, target group: ${targetGroupId}`);
  
  bot.command("pong", async (ctx: Context) => {
    console.log(`[${botName}] Received /pong command`);
    
    try {
      // If coordinator service is provided, use it to start a sequence
      if (coordinatorService) {
        // Start the ping-pong sequence with narrator as initiator
        await coordinatorService.startPingPongSequence('narrator');
        // Reply to the user who issued the command
        await ctx.reply(`Starting pong-ping sequence in target group (${targetGroupId})`);
        
        
        console.log(`[${botName}] Started pong-ping sequence via coordinator`);
      } else {
        // Fallback to original behavior if coordinator is not provided
        await bot.api.sendMessage(targetGroupId, "pong!");
        await ctx.reply(`Successfully sent "pong!" message to target group (${targetGroupId})`);
        console.log(`[${botName}] Sent pong message to group ${targetGroupId}`);
      }
    } catch (error: unknown) {
      console.error(`[${botName}] Error sending pong message:`, error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      await ctx.reply(`Error: Failed to send pong message to target group. ${errorMessage}`);
    }
  });
}
