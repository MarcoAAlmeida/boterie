import type { IRequest } from 'itty-router';

// Hardcoded data for MVP
const TELEGRAM_GROUP_ID = '-4838332547';
const BOTS = [
  { id: 'narrator', description: 'Narrator bot' },
  { id: 'actor', description: 'Actor bot' },
];
const SCRIPT = [
  { bot_id: 'narrator', content: 'When shall we three meet again?' },
  { bot_id: 'actor', content: 'In thunder, lightning, or in rain?' },
  { bot_id: 'narrator', content: 'When the hurlyburly’s done,' },
  { bot_id: 'actor', content: 'When the battle’s lost and won.' },
  { bot_id: 'narrator', content: 'That will be ere the set of sun.' },
  { bot_id: 'actor', content: 'Where the place?' },
  { bot_id: 'narrator', content: 'Upon the heath.' },
  { bot_id: 'actor', content: 'There to meet with Macbeth.' },
  { bot_id: 'narrator', content: 'Fair is foul, and foul is fair:' },
  { bot_id: 'actor', content: 'Hover through the fog and filthy air.' },
  { bot_id: 'narrator', content: 'A drum, a drum! Macbeth doth come.' },
  { bot_id: 'actor', content: 'The weird sisters, hand in hand,' },
  { bot_id: 'narrator', content: 'Posters of the sea and land,' },
  { bot_id: 'actor', content: 'Thus do go about, about:' },
  { bot_id: 'narrator', content: 'Thrice to thine and thrice to mine,' },
  { bot_id: 'actor', content: 'And thrice again, to make up nine.' }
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
      delay: idx * 4, // 0s, 4s, 8s, ...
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
