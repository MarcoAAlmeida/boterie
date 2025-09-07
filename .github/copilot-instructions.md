# goal

The name of this repo is 'boterie', and it will work in monorepo style, with multiple folders/projects.

We´re implementing a POC for a multi-media project to re-crate play scenes on Telegram channels


We´ll proceed in stages:

1. Create a simple bot that responds to a command with a message
2. propose an architecture to manage multiple bots from a single Cloudflare worker


First stage is done at 'telegram-grammy-cloudflare-bot' folder

On 'docs' folder we´ll keep the documentation for the project

Please use the references on docs/references.md to help you understand the context.

I´m new to Telegram bots and new to Cloudflare workers, but I´m an experienced developer. 

I have provided Copilot agent with access to Cloufare workers-observability MCP server

Let´s not focus too much on code now, I want to discuss architecture, before we move forward towards different stages of the project

we´ll have to discuss several topics, so let´s go one step at a time

try to stay focused, and not jump too much ahead

When asking questions, add numbers to each question, so I can refer to them easily

We´re using TypeScript, type defintions and OO will always preferred