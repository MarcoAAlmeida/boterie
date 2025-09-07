# Telegram Ping Pong

## Deployment to Cloudflare Workers

### Prerequisites

1. Install Cloudflare Wrangler CLI globally:

   ```bash
   npm install -g wrangler
   ```

2. Authenticate with Cloudflare:

   ```bash
   wrangler login
   ```

3. Set up your Telegram Bot:
   - Create a new bot through BotFather
   - Save your bot token securely

### Configuration

1. Set up your environment variables in Cloudflare. You'll need two bot tokens:

   ```bash
   # Set up Narrator bot token
   wrangler secret put NARRATOR_BOT_TOKEN

   # Set up Character bot token
   wrangler secret put CHARACTER_BOT_TOKEN
   ```

   When prompted, enter the respective bot tokens you received from BotFather.

2. Configure timing parameters in `wrangler.toml`:

   ```toml
   [vars]
   MESSAGE_DELAY = "10000"    # Delay between messages in milliseconds (default: 10 seconds)
   SCENE_TIMEOUT = "300000"   # Total scene duration in milliseconds (default: 5 minutes)
   ```

   These values can be adjusted according to your needs.

3. Verify your `wrangler.toml` configuration:
   - Ensure the worker name is correct
   - Check that the main entry point is set to `src/index.ts`
   - Verify that observability logs are enabled
   - Confirm all environment variables are properly set

### Deployment Steps

1. Build and deploy to Cloudflare:

   ```bash
   wrangler deploy
   ```

[Check the Cloudfare dashboard](https://dash.cloudflare.com/6adc5558f4a1a795f736e4a2388f7e79/workers/services/view/telegram-ping-pong/production/settings)

2. After successful deployment, you'll receive a URL for your worker (e.g. https://telegram-ping-pong.marcoalmeida-dev-br.workers.dev)

actually: 


3. Set up the Telegram webhook for the Narrator bot:

   ```bash
   curl -X POST https://api.telegram.org/bot<NARRATOR_BOT_TOKEN>/setWebhook \
        -H "Content-Type: application/json" \
        -d '{"url": "https://telegram-ping-pong.marcoalmeida-dev-br.workers.dev/webhook/narrator"}'
   ```

   Note: Only the Narrator bot needs a webhook since it's the only one that listens to channel messages. The Character bot is purely reactive and controlled by the SceneDirector.

### Monitoring and Logs

1. View real-time logs:

   ```bash
   wrangler tail
   ```

2. Monitor your worker through the Cloudflare Dashboard:
   - Go to workers.cloudflare.com
   - Select your worker
   - Navigate to "Quick Edit" or "Logs" tabs

### Troubleshooting

1. If deployment fails:
   - Check your wrangler authentication
   - Verify your `wrangler.toml` configuration
   - Ensure all required environment variables are set

2. If webhook setup fails:
   - Verify your bot token is correct
   - Check that your worker URL is accessible
   - Ensure your worker is responding to POST requests
