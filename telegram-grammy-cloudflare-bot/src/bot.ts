import { Bot } from "grammy";

export function createBot(token: string): Bot {
    const bot = new Bot(token);
    bot.command("start", (ctx) => ctx.reply("Hello from Cloudflare Worker!"));
    return bot;
}