import { Bot } from "grammy";
import { setupHealthcheckCommand } from "../handlers/healthcheck.handler";
import { setupStartCommand } from "../handlers/start.handler";
import { setupPingCommand } from "../handlers/ping.handler";
import { setupTargetGroupMessageHandler } from "../handlers/targetGroup.handler";
import { CoordinatorService } from "./coordinator.service";

export class ActorService {
    private targetGroupId: number = 0;
    private coordinatorService?: CoordinatorService;
    
    constructor(private bot: Bot, targetGroupId?: number) {
        if (targetGroupId) {
            this.targetGroupId = targetGroupId;
        }
        // Don't call setupHandlers here - will be called after coordinator is set
    }
    
    public setupCoordinator(coordinator: CoordinatorService): void {
        this.coordinatorService = coordinator;
        // Setup handlers with coordinator
        this.setupHandlers();
    }
    
    public async sendMessageToTargetGroup(message: string): Promise<void> {
        console.log(`[ActorService] Sending message to target group: ${message}`);
        try {
            await this.bot.api.sendMessage(this.targetGroupId, message);
            console.log(`[ActorService] Message sent to target group ${this.targetGroupId}`);
        } catch (error) {
            console.error(`[ActorService] Error sending message:`, error);
            throw error;
        }
    }

    public async init(): Promise<void> {
        await this.bot.init();
        
        // Log the bot's username to help with debugging
        try {
            const me = await this.bot.api.getMe();
            console.log('[ActorService] Bot initialized with username:', me.username);
            console.log('[ActorService] To address this bot in a group, use: /healthcheck@' + me.username);
        } catch (error) {
            console.error('[ActorService] Error getting bot info:', error);
        }
    }

    private setupHandlers(): void {
        console.log('[ActorService] Setting up message handlers');
        
        // Setup health check command
        setupHealthcheckCommand(this.bot, "ActorBot");
        
        // Setup start command
        setupStartCommand(this.bot, "ActorBot");
        
        // Setup ping command
        setupPingCommand(this.bot, "ActorBot", this.targetGroupId, this.coordinatorService);
        
        // Setup target group message handler
        setupTargetGroupMessageHandler(this.bot, "ActorBot", this.targetGroupId);
        
        console.log(`[ActorService] Handlers configured with target group ID: ${this.targetGroupId}`);
    }

    getBot(): Bot {
        return this.bot;
    }
}
