

import { Router } from 'itty-router';
import { triggerSceneHandler } from './routes';

// Durable Object class for BFF
export class SceneBff {
  state: any;
  env: any;
  router: any;

  constructor(state: any, env: any) {
    this.state = state;
    this.env = env;
    // Log Durable Object construction
    console.log('[SceneBff] Durable Object constructed');
    // Set up itty-router for this Durable Object
    this.router = Router();
    this.router.post('/boterie/v0/scene/0/trigger', async (request: Request) => {
      console.log('[SceneBff] Route matched: POST /boterie/v0/scene/0/trigger');
      return triggerSceneHandler(request as any, this.env);
    });
    // Add more routes here as needed
    // 404 handler
    this.router.all('*', (request: Request) => {
      console.warn('[SceneBff] 404 Not Found:', request.method, request.url);
      return new Response('Not found', { status: 404 });
    });
  }

  async fetch(request: Request): Promise<Response> {
    // Log incoming request
    console.log('[SceneBff] Incoming request:', {
      method: request.method,
      url: request.url,
      headers: Object.fromEntries(request.headers.entries()),
    });
    try {
      const response = await this.router.handle(request, this.env);
      // Log response status
      console.log('[SceneBff] Response status:', response.status);
      return response;
    } catch (err) {
      // Log error with stack trace (safe for TS)
      const stack = (typeof err === 'object' && err && 'stack' in err) ? (err as any).stack : undefined;
      console.error('[SceneBff] Error handling request:', stack || err);
      return new Response('Internal error', { status: 500 });
    }
  }
}

// Worker entrypoint: route to Durable Object
export default {
  async fetch(request: Request, env: any) {
    // Route all requests to the singleton Durable Object instance
    const id = env.SCENE_BFF.idFromName('singleton');
    const obj = env.SCENE_BFF.get(id);
    return obj.fetch(request);
  },
};
