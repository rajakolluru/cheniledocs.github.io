---
permalink: /concepts/12-jgen/
title: "jgen: blueprint code generation, in depth"
short: "jgen code generation"
order: 12
summary: "jgen (in chenile-gen) scaffolds whole Chenile projects from blueprints — service, workflow, MyBatis query, interceptor, monolith and more. Choose a blueprint, answer a few questions, and get a project that compiles against the standard runtime."
---

## Stop hand-building modules

Every Chenile service has the same shape — an `api` module, a `service` module, POMs that inherit from `chenile-parent`, test harnesses, config. Typing that by hand is error-prone and slow. **jgen** — the code generator in the neighbouring `chenile-gen` repository — generates it from a **blueprint**.

The flow is always the same four moves:

1. **choose a blueprint**,
2. **provide input values** (service name, package, options),
3. jgen **copies a template tree** and fills in names, packages and conditional modules,
4. the generated project **compiles against the standard Chenile runtime libraries**.

## The built-in blueprints

Pick a blueprint below to see what it generates and what it depends on:

<div class="jsx" data-jsx="blueprint"></div>

The blueprints cover the shapes a Chenile system is made of: plain services, workflows (standard or generated from
your own state machine), metadata-driven queries, deployable mini-monoliths, non-HTTP services, interceptors,
integration tests, process management deployments and batch jobs. **`chenile-ecosystem`** composes the standard ones
into a complete, already-wired system, and **`jgen-blueprint`** is a blueprint that generates new blueprints. Every
blueprint's prompts and defaults are in the [JGen blueprint reference](/developer/jgen-blueprints/).

## Samples come built in

jgen ships sample inputs and templates with each blueprint, so you can generate a working project on the first run and read the output to learn the conventions. A generated `wfcustom` project, for instance, contains the STM XML, the generated actions and hooks discovered [by convention](/concepts/09-registry-and-proxies/), a health checker, BDD tests, and the PlantUML/Mermaid diagram wiring — a complete, buildable service you can run immediately.

<div class="callout key"><div class="t">Why this matters</div>
Blueprints encode Chenile's conventions as executable templates. New services start correct — consistent structure, the right dependencies, tests and diagrams in place — so teams spend their time on business logic, not scaffolding.</div>

<p style="margin-top:1.4em">Want to build your own? The next chapter is a full authoring guide — the anatomy of a blueprint and how to scaffold a new one. <a href="/concepts/15-blueprints/"><b>Writing blueprints →</b></a></p>
