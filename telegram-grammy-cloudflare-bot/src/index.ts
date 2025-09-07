import { Bot } from "grammy";

interface Env {
  BOT_TOKEN: string;
}

async function handleRequest(request: Request, env: Env) {
  try {
    if (request.method !== "POST") {
      return new Response("Only POST requests are accepted", { status: 405 });
    }

    const bot = new Bot(env.BOT_TOKEN);
    await bot.init();
    
    // Helper function to add timestamp to messages
    const withTimestamp = (message: string) => {
      const now = new Date().toISOString();
      return `${message}\n\nTimestamp: ${now}`;
    };

    // Command handlers
    bot.command("start", async (ctx) => {
      await ctx.reply(withTimestamp("Hello! I can respond to:\n- Commands (try /help)\n- Regular messages\n- Buttons (see below)"), {
        reply_markup: {
          inline_keyboard: [[
            { text: "Click me!", callback_data: "button_clicked" }
          ]]
        }
      });
    });

    bot.command("help", async (ctx) => {
      await ctx.reply(withTimestamp("Available commands:\n/start - Start the bot\n/help - Show this help message"));
    });

    // Handle regular text messages
    bot.on("message:text", async (ctx) => {
      if (ctx.message.text.toLowerCase().includes("hello")) {
        await ctx.reply(withTimestamp("Hello to you too! 👋"));
      } else {
        await ctx.reply(withTimestamp(`You said: ${ctx.message.text}`));
      }
    });

    // Handle button clicks
    bot.on("callback_query:data", async (ctx) => {
      if (ctx.callbackQuery.data === "button_clicked") {
        await ctx.answerCallbackQuery({
          text: withTimestamp("Button was clicked!")
        });
        await ctx.reply(withTimestamp("Thanks for clicking the button! 🎉"));
      }
    });

    const update = await request.json();
    await bot.handleUpdate(update);
    
    return new Response("OK", { status: 200 });
  } catch (error) {
    if (error instanceof Error) {
      console.error('Bot error:', error.message);
    }
    return new Response("Error processing request", { status: 500 });
  }
}

export default { fetch: handleRequest };
