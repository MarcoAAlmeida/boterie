interface QueueMessage {
    bot_name: string;
    message: string;
}

interface SceneEmitterEnv {
    BOTERIE_SCENE_QUEUE: Queue<QueueMessage>;
}

interface StartSceneResponse {
    success: boolean;
    message: string;
    events_queued?: number;
}

export default {
    async fetch(request: Request, env: SceneEmitterEnv): Promise<Response> {
        // Handle CORS preflight request
        if (request.method === 'OPTIONS') {
            return new Response(null, {
                status: 200,
                headers: {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type',
                },
            });
        }

        // Only allow POST to /boterie/v1.0/scene/start
        if (request.method !== 'POST') {
            return new Response(JSON.stringify({ success: false, message: 'Method not allowed' }), {
                status: 405,
                headers: {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                },
            });
        }

        const url = new URL(request.url);
        if (url.pathname !== '/boterie/v1.0/scene/start') {
            return new Response(JSON.stringify({ success: false, message: 'Endpoint not found' }), {
                status: 404,
                headers: {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                },
            });
        }

        try {
            // Hardcoded scene events as per requirements
            const sceneEvents: Array<{ delay: number; bot_name: string; message: string }> = [
                { delay: 0, bot_name: 'narrator', message: '❄️ the first cold shower 🚿' },
                { delay: 6, bot_name: 'actor', message: '🐒 even the monkey seems to want' },
                { delay: 12, bot_name: 'narrator', message: '🌾 a little coat of straw 🧥' },
            ];

            // Send events to queue with cumulative delays
            for (const event of sceneEvents) {
                const queueMessage: QueueMessage = {
                    bot_name: event.bot_name,
                    message: event.message,
                };

                await env.BOTERIE_SCENE_QUEUE.send(queueMessage, {
                    delaySeconds: event.delay,
                });

                console.log(`Queued event with ${event.delay}s delay: ${event.bot_name} - "${event.message}"`);
            }

            const response: StartSceneResponse = {
                success: true,
                message: 'Scene started successfully',
                events_queued: sceneEvents.length,
            };

            return new Response(JSON.stringify(response), {
                status: 200,
                headers: {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                },
            });
        } catch (error) {
            console.error('Error starting scene:', error);

            const response: StartSceneResponse = {
                success: false,
                message: 'Failed to start scene',
            };

            return new Response(JSON.stringify(response), {
                status: 500,
                headers: {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                },
            });
        }
    },
};
