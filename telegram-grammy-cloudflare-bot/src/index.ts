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
      await ctx.reply(withTimestamp("Hello! I can respond to:\n- Commands (try /help)\n- Regular messages\n- Formatting (try /formathelp)\n- Buttons (see below)"), {
        reply_markup: {
          inline_keyboard: [[
            { text: "Click me!", callback_data: "button_clicked" }
          ]]
        }
      });
    });

    bot.command("help", async (ctx) => {
      await ctx.reply(withTimestamp("Available commands:\n/start - Start the bot\n/help - Show this help message\n/format - Show basic text formatting\n/code - Show code blocks with syntax highlighting\n/quote - Show block quote examples\n/combined - Show combined formatting examples\n/formathelp - Show formatting help"));
    });

    // Formatting command handlers
    bot.command("format", async (ctx) => {
      await ctx.reply(
        "Here are some basic formatting examples:\n" +
        "*bold text*\n" +
        "_italic text_\n" +
        "__underlined__\n" +
        "~strikethrough~\n" +
        "||spoiler||\n" +
        "`inline code`\n" +
        "[inline URL](https://telegram\\.org)",
        { parse_mode: "MarkdownV2" }
      );
    });

    bot.command("code", async (ctx) => {
      await ctx.reply(
        "Here's a code example:\n" +
        "```python\n" +
        "def hello_world():\n" +
        "    print('Hello, World!')\n" +
        "    return True\n" +
        "```\n" +
        "\nAnd another one:\n" +
        "```javascript\n" +
        "function greet(name) {\n" +
        "    console.log(`Hello, ${name}!`);\n" +
        "    return true;\n" +
        "}\n" +
        "```",
        { parse_mode: "MarkdownV2" }
      );
    });

    bot.command("quote", async (ctx) => {
      await ctx.reply(
        "Here's a block quote example:\n" +
        ">Single line quote\n\n" +
        ">Multi line quote\n" +
        ">continues here\n" +
        ">and here\n\n" +
        ">Expandable block quote that is\n" +
        ">collapsed by default\n" +
        ">with multiple lines||",
        { parse_mode: "MarkdownV2" }
      );
    });

    bot.command("combined", async (ctx) => {
      await ctx.reply(
        "Combined formatting example:\n\n" +
        "*Bold _italic bold ~italic bold strikethrough ||italic bold strikethrough spoiler||~ __underline italic bold___ bold*\n\n" +
        "Code with formatting:\n" +
        "```javascript\n" +
        "// Bold comment in code block\n" +
        "const greeting = 'Hello!';\n" +
        "```\n\n" +
        ">Quote with *bold* and _italic_",
        { parse_mode: "MarkdownV2" }
      );
    });

    bot.command("formathelp", async (ctx) => {
      await ctx.reply(
        "Formatting Commands Help:\n\n" +
        "/format \\- Show basic text formatting\n" +
        "/code \\- Show code blocks with syntax highlighting\n" +
        "/quote \\- Show block quote examples\n" +
        "/combined \\- Show combined formatting examples\n\n" +
        "Note: Special characters need to be escaped in MarkdownV2:\n" +
        "\\_\\, \\*, \\[, \\], \\(, \\), \\~, \\`, \\>, \\#, \\+, \\-, \\=, \\|, \\{, \\}, \\.\\!",
        { parse_mode: "MarkdownV2" }
      );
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
