import { Bot, Context } from "grammy";
import { setupHealthcheckCommand } from "../handlers/healthcheck.handler";
import { setupStartCommand } from "../handlers/start.handler";
import { setupPongCommand } from "../handlers/pong.handler";
import { setupTargetGroupMessageHandler } from "../handlers/targetGroup.handler";
import { CoordinatorService } from "./coordinator.service";

export class NarratorService {
    private coordinatorService?: CoordinatorService;
    
    constructor(
        private bot: Bot,
        private targetGroupId: number
    ) {
        // Don't call setupHandlers here - will be called after coordinator is set
    }
    
    public setupCoordinator(coordinator: CoordinatorService): void {
        this.coordinatorService = coordinator;
        // Setup handlers with coordinator
        this.setupHandlers();
    }
    
    public async sendMessageToTargetGroup(message: string): Promise<void> {
        console.log(`[NarratorService] Sending message to target group: ${message}`);
        try {
            await this.bot.api.sendMessage(this.targetGroupId, message);
            console.log(`[NarratorService] Message sent to target group ${this.targetGroupId}`);
        } catch (error) {
            console.error(`[NarratorService] Error sending message:`, error);
            throw error;
        }
    }

    public async init(): Promise<void> {
        await this.bot.init();
        
        // Log the bot's username to help with debugging
        try {
            const me = await this.bot.api.getMe();
            console.log('[NarratorService] Bot initialized with username:', me.username);
            console.log('[NarratorService] To address this bot in a group, use: /healthcheck@' + me.username);
        } catch (error) {
            console.error('[NarratorService] Error getting bot info:', error);
        }
    }

    private setupHandlers(): void {
        console.log('[NarratorService] Setting up message handlers');
        
        // Setup health check command
        setupHealthcheckCommand(this.bot, "NarratorBot");
        
        // Setup start command
        setupStartCommand(this.bot, "NarratorBot");
        
        // Setup pong command
        setupPongCommand(this.bot, "NarratorBot", this.targetGroupId, this.coordinatorService);
        
        // Setup target group message handler
        setupTargetGroupMessageHandler(this.bot, "NarratorBot", this.targetGroupId);
        
        console.log(`[NarratorService] Handlers configured with target group ID: ${this.targetGroupId}`);
    }

    getBot(): Bot {
        return this.bot;
    }
}
