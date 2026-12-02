---
layout: doc
docs_section: developer
title: Developer guides
description: Practical Chenile guides for building, securing, scaling and extending services.
permalink: /developer-docs/
---

# Developer guides

Evaluating adoption? [Is Chenile right for your project?]({{ '/is-chenile-right-for-your-project/' | relative_url }}) explains its place in an existing Spring Boot application, the tradeoffs and a suggested first pilot.

These guides focus on implementing Chenile services and safely extending their runtime behavior. They are grouped by the same four themes as the [topics]({{ '/topics/' | relative_url }}): each guide is the reference for a topic, whose How it works, Concept and Developer Docs tabs connect the walkthrough, explanation and reference. Use the sidebar to move between guides, or the Docs menu for tutorials and release notes.

## Tutorials

- [Get started]({{ '/get-started/' | relative_url }}) — generate and run your first Chenile service with jgen.
- [Process deployment tutorial (p1)]({{ '/tutorials/process-deployment/' | relative_url }}) — end to end with the p1 sample: declare the processes, generate the server + worker deployment, implement the splitter/executor/aggregator, and run it over Kafka — with an animated schematic. {% include available-since.html version="2.1.34" %}
- [Workflow transitions]({{ '/tutorials/workflow/' | relative_url }}) — add a typed action and verify persistence and rejected events.
- [Tenant-aware queries]({{ '/tutorials/tenant-aware-query/' | relative_url }}) — route one query to separate databases and prove isolation.
- [Adding a policy]({{ '/tutorials/adding-a-policy/' | relative_url }}) — attach a request interceptor and check success and rejection.
- [All tutorials]({{ '/tutorials/' | relative_url }})

## Foundations

- [Annotation-based Chenile services]({{ '/developer/annotation-based-services/' | relative_url }}) — define a service with annotations on a plain bean (no Spring REST controller) and make registry registration optional.
- [Security &amp; the auth framework]({{ '/developer/security/' | relative_url }}) — the legacy Keycloak-integrated framework and the new Spring-Security auth-server / gateway / resource-server framework, and the responsibility split between framework and application.
- [Cucumber step libraries]({{ '/developer/cucumber-steps/' | relative_url }}) — every ready-made Gherkin step: REST steps over MockMvc, in-process service steps, workflow enablement steps, Keycloak token steps and the integration-test library.

## Runtime and integration

- [Beyond HTTP: events, schedules and file watch]({{ '/developer/entry-points/' | relative_url }}) — other than HTTP, everything is a Chenile event: subscribe an operation, raise events from code, schedules (JSON, code, database), file watch and topic mapping. {% include available-since.html version="2.1.36" %}
- [Trigger framework architecture]({{ '/developer/trigger-framework/' | relative_url }}) — the `TriggerService` every internal event source uses: the in-memory default, and the durable outbox-backed implementation with retries, status and process correlation.
- [Runtime internals]({{ '/developer/runtime-internals/' | relative_url }}) — the `ChenileExchange`, the `chenile-highway` interceptor chain, body typing, argument binding, JSON service definitions and events.
- [Messaging transports]({{ '/developer/messaging-transports/' | relative_url }}) — configure MQTT, Kafka, Azure Event Hubs, in-JVM pub/sub and the cloud-edge switch behind the one pub/sub interface.
- [Polymorphic contracts]({{ '/developer/polymorphic-contracts/' | relative_url }}) — one operation, many variants: the variants a provider lists, and how MCP, OpenAPI 3.1, security and the service registry use them. {% include available-since.html version="2.1.37" %}
- [MCP — services as AI tools]({{ '/developer/mcp/' | relative_url }}) — expose services, workflows and queries to AI agents over the Model Context Protocol.
- [Exchange lifecycle]({{ '/developer/exchange-lifecycle/' | relative_url }}) — ChenileExchange is the central runtime object in Chenile. Nearly every important piece of framework behavior is expressed by reading from it or writing to it.
- [Interceptor chain]({{ '/developer/interceptor-chain/' | relative_url }}) — the concrete Chenile interceptor flow is in chenile-core/src/main/resources/org/chenile/core/chenile-core.xml.
- [Transformation]({{ '/developer/transformation/' | relative_url }}) — Chenile’s transformation subsystem is responsible for turning an incoming raw request body into the Java object that the target service method expects.
- [ServiceInvoker and domain binding]({{ '/developer/service-invoker/' | relative_url }}) — ServiceInvoker is the final bridge between Chenile’s transport-neutral execution context and your application’s domain-oriented service methods.
- [Service definition JSON]({{ '/developer/service-definition-json/' | relative_url }}) — Register Chenile services from JSON files instead of controller annotations: the file format, operations and parameters, and how definitions are validated.
- [Response headers]({{ '/developer/response-headers/' | relative_url }}) — a service result can implement org.chenile.base.response.ResponseHeadersAware to provide response headers. The interface lives in chenile-base; service APIs need no dependency on chenile-http, servlet response objects,…
- [Service registry and proxies]({{ '/developer/registry-and-proxies/' | relative_url }}) — this guide documents how chenile-service-registry and chenile-proxies work together, and how to replace direct RestClient usage with a Chenile proxy.
- [Service registry modules]({{ '/developer/service-registry/' | relative_url }}) — this guide documents chenile-service-registry itself: what it stores, how it is hosted, how clients read from it, and where its cache and startup behavior fit into a Chenile deployment.
- [Azure Event Hubs configuration]({{ '/developer/azure-event-hubs/' | relative_url }}) — this document explains the runtime configuration used by the chenile-azure module, what each property means, how the module resolves Event Hub names, and which test cases verify the behavior.

## Data and workflows

- [Workflow service internals]({{ '/developer/workflow-internals/' | relative_url }}) — how `PATCH /{svc}/{id}/{event}` becomes typed business logic: payload typing, convention-named actions, hooks, auto-states and event security.
- [Extending STM workflows]({{ '/developer/stm-workflow-extension/' | relative_url }}) — XML-overlay vs. configuration properties when a workflow must vary by module, tenant or deployment; plus the per-request `EntityStore` selection contract.
- [Multi-tenant workflow extension sample]({{ '/developer/multitenant-workflow-extension/' | relative_url }}) — apply the XML-overlay pattern to a reusable vehicle workflow.
- [Chenile Query &amp; JDBC Query Catalog]({{ '/developer/query-catalog/' | relative_url }}) — metadata-driven MyBatis queries and the startup-loaded JDBC catalog for reviewed promotion of query definitions.
- [Process management]({{ '/developer/process-management/' | relative_url }}) — orchestrate long-running parent/child processes, map-reduce style, with in-VM, queue-based or JDBC/KEDA worker modes.
- [Durable process outbox]({{ '/developer/process-outbox/' | relative_url }}) — make every consequence of a process transition survive a crash: receipts, lease fencing, retries, dead-letter and replay. {% include available-since.html version="2.1.31" %}
- [Process administration, API &amp; dashboard]({{ '/developer/process-admin/' | relative_url }}) — schedules, manual triggers, definitions, process trees and end-to-end traces from a React console and a runnable admin server. {% include available-since.html version="2.1.31" %}
- [Process management vs. Temporal]({{ '/developer/process-vs-temporal/' | relative_url }}) — orchestration as data in your database, or as replayed code on a cluster.
- [Numeric JPA identifiers]({{ '/developer/jpa-numeric-ids/' | relative_url }}) — database- or application-generated Long/Integer IDs in ordinary JPA entities, without changing workflow APIs.
- [The STM module]({{ '/developer/stm/' | relative_url }}) — the stm module: the standalone state machine engine inside chenile-core — flows, states, events, actions, and the XML and Java that define them.
- [Deploying process management]({{ '/developer/process-deployment/' | relative_url }}) — this document describes the reference deployment topology for Chenile Process Management: how to run it in production as a small set of cooperating Chenile mini monoliths rather than a single process. It is the basis…
- [Process definitions service]({{ '/developer/process-definitions/' | relative_url }}) — process-api exposes ProcessDefinitionService and the existing ProcessDef model. process-service implements validation and persistence in ProcessDefinitionServiceImpl and exposes a thin Chenile…

## Platform and tooling

- [Config Maven plugin]({{ '/developer/config-maven-plugin/' | relative_url }}) — generate the service-registry JSON of a deployable at build time.
- [JGen blueprint reference]({{ '/developer/jgen-blueprints/' | relative_url }}) — every built-in blueprint and its prompts, including server/worker process deployments, composable and aggregated generation, and declarative validation; aligned to Chenile {{ site.development_version }}.
- [Admin UI]({{ '/developer/admin-ui/' | relative_url }}) — a drop-in React console at `/chenile/admin` for inspecting services, definitions, health, workflow diagrams and the service registry.
- [External API logging]({{ '/developer/external-api-logging/' | relative_url }}) — capture and publish inbound/outbound third-party API traffic for audit.
- [Configuration (cconfig)]({{ '/developer/configuration/' | relative_url }}) — this guide documents cconfig, the Chenile modular configuration system, with emphasis on the current OWIZ-based runtime flow, the built-in configuration commands, and the file/resource lookup conventions.
- [Trajectories]({{ '/developer/trajectories/' | relative_url }}) — trajectories are Chenile’s runtime service-override mechanism. They allow the framework to keep the same logical service id and operation contract while switching the actual service implementation for selected requests.

## Contributing

- [Building Chenile with Claude]({{ '/developer/claude/' | relative_url }}) — the Chenile plugin for Claude: framework knowledge, house rules and JGen skills, installed with `/plugin install chenile@chenile-plugins`.
- [Releasing Chenile]({{ '/developer/release-process/' | relative_url }}) — the 11-repository release train, annotated tags, and the parent-first Maven Central gate.

## Releases

- [Release notes]({{ '/release-notes/' | relative_url }}) — per-version notes, in the sidebar.

## Start with the source

The runnable examples and framework source are the definitive implementation references:

- [Chenile core](https://github.com/ajapros/chenile-core) · [Chenile samples](https://github.com/ajapros/chenile-samples)
