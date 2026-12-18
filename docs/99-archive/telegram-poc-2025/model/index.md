
# Overview

Boterie is an app manages bots to perfom role-playing Screenplays on Telegram groups

## Domain Model

The [domain model](01.domain.md) defines Bots, Roles, Scenes, Screenplays, ScriptedMessages, and Messages

## Persistence Model (Event Sourcing)

The [persistence model](02.persistence.md) defines how we store events in a write-ahed event log based on SQL Cloudfare D1.

The [evemt taxonomies section](03.taxonomies.md) describes states, and state transitions of our domain.

## Implementation

The [components section](04.components.md) provides an overview of how Cloudflare Durable Objects, Workers, and Queues are used to support the Boterie architecture, including the BFF, event processing, and state reconstruction.

## MVP

The [mvp](05.mvp.md) 
