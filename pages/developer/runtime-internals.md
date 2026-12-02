---
layout: doc
title: Runtime internals — the exchange and the interceptor chain
description: How a request becomes a ChenileExchange, flows through the chenile-highway interceptor chain, gets typed and bound to your method, and comes back as a GenericResponse — for HTTP and events alike.
permalink: /developer/runtime-internals/
---

# Runtime internals — the exchange and the interceptor chain

Every way into a Chenile service — an HTTP request, a Chenile event, a proxy call, an MCP tool call — ends up in the same place: a **`ChenileExchange`** pushed through one **interceptor chain** by `ChenileEntryPoint`. The picture is on [How it works](/how-it-works/transports/). This guide follows a request through that machinery so you can read, debug and extend it. For the concepts behind it, see [service policies](/concepts/03-service-policies/) and [Owiz](/concepts/10-owiz/).

## The exchange

`ChenileExchange` (`chenile-core/…/core/context/ChenileExchange.java`) is a **bidirectional** context: it starts as an incoming request and ends as an outgoing response, and every interceptor reads or writes it. Its fields fall into four groups:

| Group | Fields | Filled by |
|---|---|---|
| Incoming request | `headers`, `multiPartMap`, `locale`, `body` | the transport adapter (e.g. `HttpEntryPoint`) |
| Routing & contract | `serviceDefinition`, `operationDefinition`, `bodyType` | entry point; type selection |
| Invocation | `serviceReference`, `method`, `apiInvocation` | service resolution; argument binding |
| Outgoing | `response`, `exception`, `httpResponseStatusCode`, `responseMessages` | invocation and the unwinding chain |

### Transport adapters

Exchanges are created by **transport adapters**. Each one turns its transport's message into a `ChenileExchange` and calls `ChenileEntryPoint.execute`; nothing reaches a service bean any other way.

| Adapter | Module | What it serves |
|---|---|---|
| `ControllerSupport` | chenile-http | Spring `@RestController` classes, which stay in the request path and call `process(...)` |
| `HttpEntryPoint` | chenile-http | routes declared in JSON service definitions (`HttpModuleBuilder`); path variables go into `headers`. A `@RestController` + `@ChenileController` is served by Spring MVC and enters through `ControllerSupport` instead; a `@ChenileController` without `@RestController` is only the definition, adds no HTTP route and is never invoked on a request |
| `LocalProxyInvoker` | chenile-proxy | a [proxy](/concepts/09-registry-and-proxies/) call to a service in the same deployable (to a remote service the proxy becomes an HTTP client, so the call arrives through that service's HTTP entry point) |
| `ChenileToolCallback` (ChenileMCP) | chenile-mcp | MCP tool calls: the body as JSON, header parameters as headers, the caller's `x-` and `Authorization` headers {% include available-since.html version="2.1.36" %} |
| `EventProcessor` | chenile-core | [Chenile events](/concepts/17-events/) from Kafka, Azure Event Hubs, MQTT and JVM pub-sub topics, schedules, file watch and triggers; one exchange per subscriber |
| `PubSubEntryPoint` | chenile-pub-sub | `@ChenilePubSub` invocations, where the topic names one service operation |

`ChenileExchangeBuilder` is not an adapter: it is a utility that looks up a service and operation by name and builds an empty exchange (optionally copying headers through a `HeaderCopier`). `ControllerSupport` and `LocalProxyInvoker` use it.

## The chain is XML — `chenile-highway`

The pipeline skeleton lives in `chenile-core/src/main/resources/org/chenile/core/chenile-core.xml` and is loaded by `ChenileCoreConfiguration` (property `chenile.interceptors.path`):

```xml
<flow id='chenile-highway' defaultFlow="true">
  <chenile-highway first="true">
    <chenile-interceptor-chain>
      <log-output/>
      <generic-response-builder/>
      <exception-handler-interpolation/>
      <validate-copy-headers/>
      <pre-processors-interpolation/>
      <transformation-class-selector/>
      <transformers-interpolation/>
      <construct-service-reference/>
      <post-processors-interpolation/>
      <operation-specific-processors-interpolation/>
      <service-specific-processors-interpolation/>
      <service-invoker/>
    </chenile-interceptor-chain>
  </chenile-highway>
</flow>
```

[Owiz](/concepts/10-owiz/) turns tags into commands: kebab-case becomes camelCase, which is looked up as a Spring bean (`<service-invoker/>` → `serviceInvoker`), falling back to instantiating a class of that name. Nesting means attachment, and inside a `Chain` attachment order is execution order.

### Fixed commands and interpolations

Most entries do work themselves. Six are **interpolation commands** — placeholders that expand, per exchange, into a list of commands (`Chain` detects `InterpolationCommand`):

| Interpolation | Expands to | Configured by |
|---|---|---|
| `exceptionHandlerInterpolation` | the configured exception handler | `chenile.exception.handler` |
| `preProcessorsInterpolation` | deployable-wide pre-processors | `chenile.pre.processors` |
| `transformersInterpolation` | the payload transformers, in order (default `jsonTransformer`) | `chenile.transformers` |
| `postProcessorsInterpolation` | deployable-wide post-processors | `chenile.post.processors` |
| `operationSpecificProcessorsInterpolation` | interceptors on the operation | `interceptorComponentNames` / `@InterceptedBy` |
| `serviceSpecificProcessorsInterpolation` | interceptors on the service | service-level `interceptorComponentNames` |

That is how one fixed skeleton carries per-deployable, per-service and per-operation [policies](/concepts/03-service-policies/). You can add your own interpolation to choose interceptors per request, for example by tenant; see [polymorphism by configuration](/concepts/16-polymorphism/#choosing-the-interceptors).

## One request, forward and back

| # | Command | What it does |
|---|---|---|
| 1 | `logOutput` | enters and delegates; logs the final state on the way back |
| 2 | `genericResponseBuilder` | wraps almost everything so it can normalize success or failure |
| 3 | exception handler | catches downstream failures |
| 4 | `validateCopyHeaders` | ensures a request id; copies external `x-…` headers into `ContextContainer`; **rejects incoming `x-p-…` headers** (protected, framework-internal) |
| 5 | pre-processors | deployable-wide policies |
| 6 | `transformationClassSelector` | decides the Java body type (`exchange.bodyType`) |
| 7 | transformers | convert the raw payload into that type with the transformers in `chenile.transformers` — JSON by default (bad request on failure) |
| 8 | `constructServiceReference` | picks the target bean and method — **mock** mode first, then a [trajectory](/concepts/14-trajectories/) override, then the service's optional [`ServiceSelector`](#choosing-the-implementation-per-request), then the default bean |
| 9 | post-processors | deployable-wide policies |
| 10 | operation-specific interceptors | e.g. a security or logging policy on one operation |
| 11 | service-specific interceptors | policies on the whole service |
| 12 | `serviceInvoker` | binds arguments and invokes your method reflectively |

Most interceptors extend `BaseChenileInterceptor` (`doPreProcessing` → continue → capture exceptions → `doPostProcessing` in `finally`), so the XML is a **nested call stack**, not a one-way filter list. On the way back, the response builder turns the result or exception into a `GenericResponse`, sets the HTTP status and copies warnings; the transport then writes `response`, `exception`, `httpResponseStatusCode` and `responseMessages` out.

## Typing the body

Type selection and deserialization are separate steps because the target type isn't always fixed:

- **Default:** the operation's `input` class becomes `bodyType`.
- **Body-type selectors:** declared as `bodyTypeSelectorComponentNames` in JSON or `@BodyTypeSelector("…")` on a controller method — both produce the same `OperationDefinition.bodyTypeSelector` command, which computes `bodyType` from headers or the exchange. Workflow services use this to give every event its own payload type.
- **Subclasses:** `SubclassBodyTypeSelector` + `SubclassRegistry` read a top-level `"type"` discriminator so a `Vehicle` contract can arrive as a `Car` or `Truck`.

### Any payload, JSON by default

Type selection says *what* the body becomes; transformers say *how*, for a given payload format. The transformation step is the `transformersInterpolation`, which runs the beans named in `chenile.transformers`, in order:

```properties
chenile.transformers=jsonTransformer                  # the default
chenile.transformers=xmlTransformer,jsonTransformer   # XML in front of JSON
chenile.transformers=protobufTransformer              # Protobuf only
```

- **`JsonTransformer`** (bean `jsonTransformer`) is the default. It converts `String`, `Map`, `Collection` and `JsonNode` bodies into `bodyType` with Jackson, leaves bodies that are already of a compatible type alone, and clears `apiInvocation` so arguments are recomputed. A parse failure is a bad request (`TYPE_MISMATCH`).
- **A custom transformer** is a `BaseChenileInterceptor` bean that checks the `Content-Type` (or the body), converts only its own format into `exchange.getBodyType()`, sets the body, clears `apiInvocation`, and otherwise leaves the exchange for the next transformer.
- **Order matters:** `JsonTransformer` tries every `String` body, so a transformer for another text format goes *before* `jsonTransformer` or replaces it. Binary bodies are never touched by the JSON transformer.
- Names are resolved **at startup**, all or nothing; an unknown bean fails the application with a `ConfigurationException`.

Because every transport runs the same highway, the same transformer list applies to HTTP, MCP, events, MQTT, Kafka, proxies and the scheduler, and body-type selectors work unchanged for every format.

## Binding arguments — keeping services domain-shaped

`ServiceInvoker` builds the Java argument list from the operation's `ParamDefinition`s, so your methods can stay domain-shaped (`Order approve(String orderId, ApprovalCommand cmd)`) instead of taking the exchange:

| Binding type | Argument value |
|---|---|
| `BODY` | the typed `exchange.body` |
| `HEADER` | one named header (path variables land here) |
| `HEADERS` | the whole header map |
| `MULTI_PART` | one named uploaded file |

`paramType` is the public, possibly generic type (`java.util.List<java.lang.String>`), read by tools such as MCP schema generation; `paramClass` is a legacy raw class used for method matching. If both are omitted, body parameters default to the operation `input` and others to `String`.

## Defining services in JSON

Besides [annotations](/developer/annotation-based-services/), services can be declared in JSON files found by `chenile.service.json.package` (e.g. `classpath*:org/acme/service/*.json`). `ChenileServiceInitializer` parses each into a `ChenileServiceDefinition`, resolves interceptor and body-type-selector bean names, looks up the service, mock and health-checker beans, **validates every operation against a real Java method**, and registers it:

```json
{
  "name": "jsonService", "id": "jsonService",
  "serviceSelector": "customerServiceSelector",
  "mockName": "jsonServiceMock", "healthCheckerName": "jsonHealthChecker",
  "interceptorComponentNames": ["serviceInterceptor"],
  "operations": [{
    "name": "getOne", "url": "/system/property/{key}", "httpMethod": "GET",
    "produces": "JSON", "consumes": "JSON",
    "interceptorComponentNames": ["jsonInterceptor"],
    "eventSubscribedTo": ["propertyRequested"],
    "params": [{ "name": "key", "type": "HEADER" }]
  }]
}
```

`name` is the implementation bean; `id` is the logical service id used by the registry and trajectories; `serviceSelector` optionally names a bean that can pick a different implementation per request (below). Operation fields: `name`, `url` and/or `urls` (several paths for one operation, since 2.1.33), `httpMethod`, `produces`/`consumes` (`JSON`, `TEXT`, `HTML`, `PDF`), `input`, `output`, `interceptorComponentNames`, `bodyTypeSelectorComponentNames`, `eventSubscribedTo` and `params`.

## Choosing the implementation per request

{% include available-since.html version="2.1.35" %} A service can name a **`ServiceSelector`** — `@ChenileController(serviceSelector = "...")` or `"serviceSelector"` in its JSON definition. The selector is a Spring bean that looks at each exchange and returns the bean name of the implementation to call, or `null` to use the service's normal `serviceName` bean:

```java
@ChenileController(value = "processWork", serviceName = "_processWorkService_",
                   serviceSelector = "processWorkServiceSelector")
public class ProcessWorkListener { ... }

@Component("processWorkServiceSelector")
public class ProcessWorkServiceSelector implements ServiceSelector {
    public String selectServiceReferenceName(ChenileExchange exchange, ChenileServiceDefinition sd) {
        String processType = (String) exchange.getHeader("processType");  // e.g. "item"
        String workerType  = (String) exchange.getHeader("workerType");   // EXECUTOR | SPLITTER | AGGREGATOR
        return processType + capitalize(workerType);                       // e.g. "itemExecutor"; null = default
    }
}
```

`constructServiceReference` resolves the implementation in a fixed order: **mock** mode, then a **trajectory** override, then the **selector**, then the default bean. So a trajectory still wins over a selector, and mocks win over both. One service registration, one set of interceptors and one URL can then front several implementations chosen at runtime — by a header, a tenant, a payload attribute, anything on the exchange.

Two things to know. The selector bean itself is checked at startup (a bean that isn't a `ServiceSelector` fails with error 525). The bean it *returns* is looked up — and its method matched by operation name and parameters — **on each request**, so a misnamed or mismatched bean fails that request rather than startup. When the candidate implementations take different body types, pair the selector with a `@BodyTypeSelector`, as [process management's typed work listeners](/developer/process-management/) do. For how selectors, trajectories, body-type selectors and the workflow resolvers fit together — and how to catch a wrong choice before a request does — see [polymorphism by configuration](/concepts/16-polymorphism/).

## Events reuse the same chain

Events are named ids (`foo`, `ProcessCreate`, …), optionally declared in JSON found by `chenile.event.json.package` (`{"id":"foo","topic":"/foo","type":"org.acme.Foo"}`). An operation subscribes with `eventSubscribedTo` in JSON or `@EventsSubscribedTo({"event1"})` in code. At `ApplicationReadyEvent`, `ChenileEventSubscribersInitializer` registers every subscriber and **fails startup on a payload-type mismatch**; an undeclared event id gets a minimal definition from the operation's input type.

`EventProcessor.handleEvent(eventId, payload, headers)` creates a fresh exchange **per subscriber** and runs it through `ChenileEntryPoint` — the same interceptors, trajectories, mocks and response normalization as HTTP. That is why [messaging](/concepts/07-messaging-abstraction/), the [scheduler, file-watch](/developer/entry-points/) and [process triggers](/developer/trigger-framework/) all inherit your policies for free.

<div class="callout"><div class="t">Where to look</div>
<code>chenile-core.xml</code>, <code>ChenileCoreConfiguration</code>, <code>ChenileEntryPoint</code>, <code>BaseChenileInterceptor</code>, <code>ValidateCopyHeaders</code>, <code>TransformationClassSelector</code>, <code>TransformersInterpolation</code>, <code>JsonTransformer</code>, <code>ConstructServiceReference</code>, <code>ServiceInvoker</code>, <code>GenericResponseBuilder</code>, the <code>interceptors/interpolations</code> package, <code>EventProcessor</code> and <code>ChenileEventSubscribersInitializer</code> in <code>ajapros/chenile-core</code>. Long-form source guides live in <code>chenile-core/docs</code> (exchange lifecycle, interceptor chain, transformation, service invoker, service-definition JSON, events).</div>
