---
permalink: /concepts/09-registry-and-proxies/
title: "Service registry & proxies: calling services through their interface"
short: "Registry & proxies"
order: 9
summary: "Chenile ships its own service registry and a proxy framework. Call another service through its Java interface — Chenile routes the call locally or remotely and runs a client-side interceptor chain on the way out."
---

## The mirror image of the last mile

Everything so far has been about the *server* side of a call — the pipeline that runs around a service implementation. But a service is also a **client** of other services, and the outbound side deserves the same treatment: you shouldn't hand-write transport code, and cross-cutting concerns shouldn't be sprinkled into caller logic.

Chenile provides two pieces that make this work together: its own **service registry** and a **proxy framework** with **client-side interception**.

## Chenile ships its own service registry

To call another service you need to know where it lives and how to invoke it: its operations, their URLs and
parameters. `chenile-service-registry` holds exactly that, for every service. Deployables publish their services to
it when they start, and clients read the definitions through a small delegate that caches them and notices when
they change.

It is also the registry that carries a service's **policy configuration**, so "how to reach a service" and "what
policies apply to it" live in one place. Not every service belongs in the catalogue: one service, or a whole
deployable, can opt out of publishing while still reading from it. How to host, configure and read the registry is in
the [service registry guides](/developer/registry-and-proxies/).

## The proxy framework: call the interface, not the wire

<div class="callout"><div class="t">See it move</div>The animated walkthrough on <a href="/how-it-works/proxies/">Proxies, near and far</a> follows one call from <code>order-service</code> to <code>inventory-service</code>, local and remote, with the headers, near and far interceptors, and error translation at every step.</div>

The proxy framework (`chenile-proxies`) lets one service invoke another **through its Java interface**, with no
hand-written transport. You ask Chenile for a proxy of the target interface and call its methods; the proxy
implements the interface, so the caller is completely insulated from transport, and the request's context
(correlation, identity, tenant) flows across the call.

<p style="text-align:center;margin:2em 0"><img src="/assets/img/chenile-proxy.svg" alt="A client calls a service through its interface; a client-side interceptor chain runs, then the call is routed locally in-VM or remotely over HTTP or events, using the service registry"></p>

## Local or remote — decided at runtime

Whether a call stays in the JVM or crosses the network is decided per call, and the caller's code is identical
either way. If the target runs in the same deployable, the proxy calls it in process; if not, it calls it over HTTP,
using the registry to know how to reach it, or publishes an event through the
[messaging](/concepts/07-messaging-abstraction/) layer.

This is what lets a **modulith** work: services call each other through proxies today, and can be split into
separate deployables tomorrow. Where a service runs becomes a deployment concern, not a code change.

## Client-side interception

Here is the part that mirrors the server. On the way *out*, the proxy runs a **client-side interceptor chain**
(Chenile calls these **client processors**). Just as server-side interceptors implement service policies, client
processors implement **outbound** policies: propagating headers and the auth token, logging the outbound call,
retries and timeouts, and turning the raw response back into typed objects with errors surfaced consistently.

The chain is configurable per service and per operation, so you can add a retry policy to one operation, or an extra
header to one service, purely by configuration. The configuration is in the
[registry and proxies guide](/developer/registry-and-proxies/#client-side-interceptors-and-proxy-modes).

<div class="callout key">
  <div class="t">The symmetry</div>
  Server side: a request runs through the interception pipeline before your implementation. Client side: an outbound call runs through the client-processor chain before it leaves. <strong>One interception philosophy, both directions</strong> — and both configured, not hand-coded.
</div>
