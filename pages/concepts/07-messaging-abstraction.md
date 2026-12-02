---
permalink: /concepts/07-messaging-abstraction/
title: "Messaging: one interface, many transports"
short: "Messaging abstraction"
order: 7
summary: "chenile-messaging applies the same discipline to events. Services depend on a small messaging interface; MQTT, Kafka, Azure and in-JVM are swappable implementations behind it — and every message runs the same pipeline as an HTTP call."
---

## The same idea, now for events

The through-line of this whole story is one move repeated: **separate the interface from the implementation, and decide the rest by configuration.** We did it for [services](/concepts/02-definition-vs-implementation/), for [policies](/concepts/05-how-chenile-helps/), and for [tests](/concepts/06-bdd-testing/). `chenile-messaging` does it for **messaging**.

A service that publishes or consumes events should not know — or care — whether the bytes travel over MQTT, Kafka, an Azure service, or never leave the JVM. It should depend on a **messaging interface**. The broker is an implementation detail chosen at deployment time.

<div class="callout key">
  <div class="t">The move</div>
  Your code depends on the <code>chenile-pub-sub</code> interface. The transport — MQTT, Kafka, Azure, in-JVM — is a swappable implementation selected by configuration. Change the broker without changing a line of business code.
</div>

<p style="text-align:center;margin:2em 0"><img src="/assets/img/chenile-messaging.svg" alt="One ChenilePub/ChenileSub interface with MQTT, Kafka, Azure and in-JVM implementations, all feeding the same interception pipeline"></p>

## The interface — `chenile-pub-sub`

The abstraction is deliberately tiny: one interface to publish and one to consume. That is the entire contract a
service sees. Publishing can also be addressed to a **service operation** rather than a raw topic, with the binding
resolved through the service registry (the same registry that carries a service's policies), so messaging is a
first-class entry point, not a side channel. The interfaces are in the [messaging guide](/developer/messaging-transports/#the-interface).

## The implementations — pick your transport

Each transport is a separate module that **implements** the same interface: MQTT for IoT and edge fan-out, Kafka for
durable high-throughput streams, Azure Event Hubs for managed cloud messaging, and an in-JVM implementation with no
broker at all. Nothing in your service changes when you swap one for another; the
[messaging guide](/developer/messaging-transports/) says how to configure each.

The in-JVM implementation is the clearest proof that the abstraction is real: the identical publishing code runs against a Kafka cluster or entirely inside one process, decided by which module you deploy.

## Why this complements the rest of Chenile

The payoff is bigger than transport portability. Because `chenile-core` normalizes **every** trigger into a `ChenileExchange` and runs it through the **same interception pipeline**, an inbound message is processed exactly like an HTTP request:

- The same **service policies** apply — security, multi-tenancy, i18n, logging, idempotency ([part 3](/concepts/03-service-policies/)). You don't write a second authorization path for events.
- The same **service implementation** can be reached by REST, by an in-process [proxy](/repositories/), or by a message — without rewriting it. A Chenile service is, in effect, protocol-agnostic; Chenile acts as an in-VM message bus that also speaks HTTP.
- **`cloud-edge-switch`** builds on this to route the same messages between edge devices and a cloud broker, so an event can originate at the edge and be handled centrally with identical logic.

### A message is one way to raise a Chenile event

Other than HTTP, Chenile treats everything as an event. A message received on a topic is mapped onto an
internal **Chenile event** (by default the event id is the topic), and every operation subscribed to that event runs. A schedule coming due and a file
arriving in a watched folder raise Chenile events in exactly the same way, so a subscriber does not care which of
them fired it. See [Everything but HTTP is an event](/concepts/17-events/).

<div class="callout">
  <div class="t">In one line</div>
  Messaging in Chenile is not a bolt-on. It's the same architecture — interface over implementation, one pipeline for every entry point — extended from request/response to events. Choose your broker in configuration; keep your business logic and your policies exactly as they are.
</div>
