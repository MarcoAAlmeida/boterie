# goals

The name of this repo is 'boterie', and it will work in monorepo style, with multiple folders/projects.

We´re implementing a POC for a multi-media project to re-crate play scenes on Telegram channels

## Project Phases

| Phase | Description                                                                     | Folder                                             |
| ----- | ------------------------------------------------------------------------------- | -------------------------------------------------- |
| 1     | Create a simple bot that responds to a command with a message                   | telegram-grammy-cloudflare-bot                     |
| 2     | Propose an architecture to manage multiple bots from a single Cloudflare worker | telegram-ping-pong                                 |
| 3     | added Cloudfare Queue workers for scene management                              | telegram-queues                                    |
| 4     | added a Nuxt UI 4 dashboard template deployed at NuxtHub                        | https://github.com/MarcoAAlmeida/boterie_dashboard |
|       |                                                                                 |                                                    |

We´re done with stages 1 to 4.

Dashboard was added as a separate repo to facilitate deployment at NuxtHub, but it´s also a submodule of this repo.

# Project Structure


For the bff project (~/pub/boterie/mvp/bff), always use pnpm for installing dependencies and running scripts.

On 'docs' folder we´ll keep the documentation for the project

Please use the links on 'docs/references.md' to help you understand the context.

# Architecture and Tech stack

We´re deploying on Cloudflare workers

TypeScript and grammy framework are used to implement Telegram bots.

MCP servers for

- workers-documentation, for Cloudflare workers documentation
- workers-observability, for Cloudflare workers monitoring
- telegram-mcp, for direct interactions with Telegram

# Coding style

- use type hinting in any language that supports it
- use OO style

# Markdown style

- keep markdown simple, don´t use unnecessary bolds or italics (especially on bullet lists)

# Interaction style
- To test the BFF endpoint and observe logs:
  1. Use curl to trigger a new scene: 
	  curl -X POST <BFF_URL>/boterie/v0/scene/0/trigger
  2. Use MCP workers-observability to monitor Cloudflare Worker logs and events for debugging and observability.

- BE PROACTIVE - if you see think there is a course of action, TAKE IT, don´t wait for me to tell you

- When running terminal commands, always cd to the full project path and check with pwd before running any sequence of commands.
- When asking questions, add numbers to each question, so that I can answer them easily
- When reading files, do it 100 lines at a time
