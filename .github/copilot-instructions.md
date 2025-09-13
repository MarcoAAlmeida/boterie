# goals

The name of this repo is 'boterie', and it will work in monorepo style, with multiple folders/projects.

We´re implementing a POC for a multi-media project to re-crate play scenes on Telegram channels

## Project Phases

| Phase | Description                                                                     | Folder                         |
| ----- | ------------------------------------------------------------------------------- | ------------------------------ |
| 1     | Create a simple bot that responds to a command with a message                   | telegram-grammy-cloudflare-bot |
| 2     | Propose an architecture to manage multiple bots from a single Cloudflare worker | telegram-ping-pong             |
|       |                                                                                 |                                |

We´re done with stages 1 and 2.

# Project Structure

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
- keep markdown simple, don´t use unnecessary bolds or italics (especially on lists)


# Interaction style
- When asking questions, add numbers to each question, so that I can answer them easily


