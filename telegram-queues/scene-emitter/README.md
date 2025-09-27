# SceneEmitter

Cloudflare Worker that provides an HTTP endpoint to trigger scene sequences. 

## Endpoint

`POST /boterie/v1.0/scene/start`

## Functionality

When called, emits three hardcoded events to the `boterie-scene` queue:

1. `delay=0s, bot_name="narrator", message="the first cold shower"`
2. `delay=5s, bot_name="narrator", message="even the monkey seems to want"`  
3. `delay=10s, bot_name="narrator", message="a little coat of straw"`

## Response

```json
{
  "success": true,
  "message": "Scene started successfully", 
  "events_queued": 3
}
```

## Build and Deploy

```bash
pnpm install
pnpm run build
wrangler deploy
```
