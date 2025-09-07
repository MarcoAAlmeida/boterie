import { Bot, Context } from "grammy";
import { CoordinatorService } from "../services/coordinator.service";

// CoordinatorService is passed as a dependency
export function setupPingCommand(bot: Bot, botName: string, targetGroupId: number, coordinatorService?: CoordinatorService): void {
  console.log(`[${botName}] Setting up /ping command handler, target group: ${targetGroupId}`);
  
  bot.command("ping", async (ctx: Context) => {
    console.log(`[${botName}] Received /ping command`);
    
    try {
      if (coordinatorService) {
        // Start the ping-pong sequence with actor as initiator
        await coordinatorService.startPingPongSequence('actor');

        // Reply to the user who issued the command
        await ctx.reply(`Starting ping-pong sequence in target group (${targetGroupId})`);
        
        console.log(`[${botName}] Started ping-pong sequence via coordinator`);
      } else {
        // Fallback to original behavior if coordinator is not provided
        await bot.api.sendMessage(targetGroupId, "ping!");
        await ctx.reply(`Successfully sent "ping!" message to target group (${targetGroupId})`);
        console.log(`[${botName}] Sent ping message to group ${targetGroupId}`);
      }
    } catch (error: unknown) {
      console.error(`[${botName}] Error processing ping command:`, error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      await ctx.reply(`Error: Failed to process ping command. ${errorMessage}`);
    }
  });
}
