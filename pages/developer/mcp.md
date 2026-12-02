---
layout: doc
title: MCP — Chenile services as AI tools
description: Expose Chenile services, workflows and queries to AI agents over the Model Context Protocol, reusing the same operation metadata Chenile already has.
permalink: /developer/mcp/
---

# MCP — Chenile services as AI tools

Chenile already knows a great deal about each service: its operations, their parameters and body types, and their metadata. `chenile-mcp` reuses that to expose Chenile operations to AI agents over the **Model Context Protocol (MCP)** — so a service can be *called by a model* the same way it is called over HTTP or a proxy, and behind the same [interception pipeline](/concepts/10-owiz/).

## What it does

`chenile-mcp` (in `chenile-core`) turns Chenile operations into MCP **tool callbacks**. Its `ChenileMCPInitializer` discovers eligible operations and registers them; `ChenileToolCallback` adapts a Chenile operation to an MCP tool. `@ChenileMCP` marks a service or operation for MCP; the tool's name and description are the operation's contract name and description (`@ChenileOperation(contractName, description)`) {% include available-since.html version="2.1.37" %}. A polymorphic operation becomes one tool per variant, from the same variants chenile-core publishes to OpenAPI and the registry: see [polymorphic contracts](/developer/polymorphic-contracts/). Every caller sees every tool; each call is authorized by the operation's interceptors.

`ChenileToolCallback` is a transport adapter: it builds a `ChenileExchange` from the tool call (the body as JSON, typed inside the highway; header parameters as headers; the caller's `x-` and `Authorization` headers when the Streamable HTTP server is used) and calls `ChenileEntryPoint` {% include available-since.html version="2.1.36" %}. Because the tool call enters the normal pipeline, **your security, tenancy, logging and validation policies apply to agent calls automatically** — you don't get a second, unguarded door for AI traffic.

## Workflows and queries too

The blueprint layer adds MCP for higher-level patterns:

- **`workflow-mcp`** — adds MCP to a workflow service. `StmBodyTypeSelector` lists one variant per event, so `processById` becomes one tool per event, each with its own typed payload and ACLs, and an agent can drive the state machine's transitions.
- **`query-mcp`** — exposes a [Chenile Query](/concepts/11-chenile-query/) service: one tool per query (`mcpQuerySearch_<query>`), with that query's filter, sort and paging schema, and no bespoke tool code.

## Why it matters

You describe a service once, in Chenile's usual way, and it becomes reachable by REST, by proxy, by message — and now by an AI agent — with identical governance. MCP support is **opt-in**: add the module and enable it for the operations you want an agent to see, and keep everything else private.

<div class="callout"><div class="t">Where to look</div>
Engine: <code>org.chenile.mcp</code> in <code>chenile-core/chenile-mcp</code> (<code>ChenileMCPInitializer</code>, <code>ChenileToolCallback</code>); the polymorph model is in <code>org.chenile.core.polymorph</code>. Blueprints: <code>workflow-mcp</code> and <code>query-mcp</code> in <code>chenile-query-workflow-blueprints</code>. A service generated with the <code>chenile-service</code> blueprint can enable MCP support at generation time (the <code>enableMCP</code> option).</div>
