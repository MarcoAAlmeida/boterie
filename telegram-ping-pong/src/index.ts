import { Bot } from "grammy";
import { ExecutionContext } from "@cloudflare/workers-types";
import { Env } from "./types";
import { NarratorService } from "./services/narrator.service";
import { ActorService } from "./services/actor.service";
import { CoordinatorService } from "./services/coordinator.service";

export default {
    async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
        console.log(`[Worker] Received ${request.method} request to ${request.url}`);

        try {
            // Create bots
            const narratorBot = new Bot(env.NARRATOR_BOT_TOKEN);
            const actorBot = new Bot(env.CHARACTER_BOT_TOKEN);

            // Initialize services
            console.log('[Worker] Creating services...');
            const groupIdValue = env.TARGET_GROUP_ID || "0";
            const targetGroupId = parseInt(groupIdValue);
            console.log(`[Worker] Using target group ID: ${groupIdValue}`);
            if (isNaN(targetGroupId)) {
                console.warn('[Worker] Invalid group ID, using 0 as placeholder');
            }

            const actorService = new ActorService(actorBot, targetGroupId || 0);
            const narratorService = new NarratorService(narratorBot, targetGroupId || 0);
            
            // Create coordinator service to manage ping-pong exchanges
            const coordinatorService = new CoordinatorService(actorService, narratorService, targetGroupId || 0);
            
            // Update services to use coordinator
            actorService.setupCoordinator(coordinatorService);
            narratorService.setupCoordinator(coordinatorService);
            
            // Handle webhook routes
            if (request.url.includes("/webhook/narrator")) {
                try {
                    console.log('[Worker] Processing narrator webhook');
                    await narratorBot.init();
                    await narratorService.init(); // Initialize the service after bot init
                    const update = await request.json();
                    await narratorBot.handleUpdate(update);
                    return new Response("OK", { status: 200 });
                } catch (error) {
                    console.error('[Worker] Error processing narrator webhook:', error);
                    return new Response("Error processing webhook", { status: 500 });
                }
            } else if (request.url.includes("/webhook/actor")) {
                try {
                    console.log('[Worker] Processing actor webhook');
                    await actorBot.init();
                    await actorService.init(); // Initialize the service after bot init
                    const update = await request.json();
                    await actorBot.handleUpdate(update);
                    return new Response("OK", { status: 200 });
                } catch (error) {
                    console.error('[Worker] Error processing actor webhook:', error);
                    return new Response("Error processing webhook", { status: 500 });
                }
            }

            return new Response("Not found", { status: 404 });
        } catch (error) {
            console.error('[Worker] Error during initialization:', error);
            return new Response("Error during initialization", { status: 500 });
        }
    }
};
