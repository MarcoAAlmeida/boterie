import { ActorService } from "./actor.service";
import { NarratorService } from "./narrator.service";
import { SequenceInitiator } from "../types";

export class CoordinatorService {
    private static readonly MAX_EXCHANGES = 5;

    constructor(
        private actorService: ActorService,
        private narratorService: NarratorService,
        private targetGroupId: number
    ) {
        console.log('[CoordinatorService] Initialized with target group ID:', targetGroupId);
    }

    /**
     * Execute the entire ping-pong sequence at once
     */
    public async startPingPongSequence(initiator: SequenceInitiator): Promise<void> {
        console.log(`[CoordinatorService] Starting ping-pong sequence with ${initiator} as initiator`);
        
        // Define which service goes first based on initiator
        const firstService = initiator === 'actor' ? this.actorService : this.narratorService;
        const secondService = initiator === 'actor' ? this.narratorService : this.actorService;
        
        // Define the messages based on who initiates
        const firstMessage = initiator === 'actor' ? 'ping!' : 'pong!';
        const secondMessage = initiator === 'actor' ? 'pong!' : 'ping!';
        
        try {
            // Execute the entire sequence of 5 messages
            console.log(`[CoordinatorService] Exchange 1/5 started`);
            await firstService.sendMessageToTargetGroup(firstMessage);
            await this.delay(1000); // 1 second delay between messages
            
            console.log(`[CoordinatorService] Exchange 2/5 started`);
            await secondService.sendMessageToTargetGroup(secondMessage);
            await this.delay(1000);
            
            console.log(`[CoordinatorService] Exchange 3/5 started`);
            await firstService.sendMessageToTargetGroup(firstMessage);
            await this.delay(1000);
            
            console.log(`[CoordinatorService] Exchange 4/5 started`);
            await secondService.sendMessageToTargetGroup(secondMessage);
            await this.delay(1000);
            
            console.log(`[CoordinatorService] Exchange 5/5 started`);
            await firstService.sendMessageToTargetGroup(firstMessage);
            
            console.log('[CoordinatorService] Ping-pong sequence completed');
        } catch (error) {
            console.error('[CoordinatorService] Error in ping-pong sequence:', error);
            throw error;
        }
    }
    
    /**
     * Helper method to add delay between messages
     */
    private delay(ms: number): Promise<void> {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}
