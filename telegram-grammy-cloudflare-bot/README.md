# Telegram Grammy Cloudflare Bot

This project is a minimal Telegram bot built using the [grammy](https://grammy.dev) framework, designed to be deployed on [Cloudflare Workers](https://workers.cloudflare.com). 

## Project Structure

```
telegram-grammy-cloudflare-bot
├── src
│   ├── bot.ts          # Main entry point for the Telegram bot
│   └── types
│       └── index.ts    # Custom types and interfaces
├── wrangler.toml       # Cloudflare Workers configuration
├── package.json        # npm dependencies and scripts
├── tsconfig.json       # TypeScript configuration
└── README.md           # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd telegram-grammy-cloudflare-bot
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure your bot:**
   - Create a new bot on Telegram by talking to [BotFather](https://t.me/botfather) and obtain your bot token.
   - Update the necessary environment variables in `wrangler.toml` for your bot token and any other configurations.

4. **Deploy to Cloudflare Workers:**
   ```bash
   npx wrangler publish
   ```

## Usage

Once deployed, your bot will be live and can respond to commands as defined in `src/bot.ts`. You can customize the command handlers and add more functionality as needed.

## Contributing

Feel free to submit issues or pull requests if you have suggestions or improvements for the bot. 

## License

This project is licensed under the MIT License. See the LICENSE file for more details.