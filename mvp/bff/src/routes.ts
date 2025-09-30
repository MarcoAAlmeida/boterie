import type { IRequest } from 'itty-router';

// Hardcoded data for MVP
const TELEGRAM_GROUP_ID = '-1001234567890';
const BOTS = [
  { id: 'narrator', description: 'Narrator bot' },
  { id: 'actor', description: 'Actor bot' },
];
const SCRIPT = [
  { bot_id: 'narrator', content: 'The curtain rises.' },
  { bot_id: 'actor', content: 'What a beautiful day!' },
  { bot_id: 'narrator', content: 'A mysterious figure appears.' },
  { bot_id: 'actor', content: 'Who goes there?' },
  { bot_id: 'narrator', content: 'End of scene.' },
];

// Handler for POST /boterie/v0/scene/0/trigger
export async function triggerSceneHandler(request: IRequest, env: any) {
  try {
    // Prepare events with increasing delay
    const events = SCRIPT.map((line, idx) => ({
      bot_id: line.bot_id,
      message: line.content,
      scene_id: 0,
      group_id: TELEGRAM_GROUP_ID,
      delay: idx * 5, // 0s, 5s, 10s, ...
    }));

    // Enqueue all events to boterie-scene queue
    for (const event of events) {
      await env.BOTERIE_SCENE_QUEUE.send(event, { delaySeconds: event.delay });
      // Log for observability
      console.log(`[BFF] Queued event:`, event);
    }

    return new Response(
      JSON.stringify({ success: true, message: 'Scene triggered', events_queued: events.length }),
      { status: 201, headers: { 'Content-Type': 'application/json' } }
    );
  } catch (err) {
    console.error('[BFF] Error triggering scene:', err);
    return new Response(
      JSON.stringify({ success: false, message: 'Failed to trigger scene' }),
      { status: 500, headers: { 'Content-Type': 'application/json' } }
    );
  }
}
