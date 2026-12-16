---
title: "Chenile Service Registry And Proxies Guide"
description: "This guide documents how chenile-service-registry and chenile-proxies work together, and how to replace direct RestClient usage with a Chenile proxy."
permalink: /developer/registry-and-proxies/
source_path: "docs/chenile-service-registry-and-proxies-guide.md"
copied: 2026-12-01
---

# Chenile Service Registry And Proxies Guide

<p class="doc-source">Copied from `chenile-ppt/docs/chenile-service-registry-and-proxies-guide.md` (framework docs) on 1 December 2026.</p>

{% raw %}
This guide documents how `chenile-service-registry` and `chenile-proxies` work together, and how to replace direct `RestClient` usage with a Chenile proxy.

## Why these two repositories matter together

`chenile-service-registry` answers:

- what remote Chenile services exist
- what operations they expose
- what URLs and return types they advertise

`chenile-proxies` answers:

- how a caller invokes one of those services through a Java interface
- whether the call should be routed locally or remotely
- how request and response conversion should happen

Together, they let an application depend on a service interface instead of hand-writing HTTP client code.

## Module roles

### `chenile-service-registry`

Modules:

- `service-registry-api`
- `service-registry-service`
- `service-registry-delegate`

Responsibilities:

- `service-registry-api`
  contains `ChenileRemoteServiceDefinition`, `ChenileRemoteOperationDefinition`, `ServiceRegistryService`, and the local near-cache.
- `service-registry-service`
  hosts the registry, persists definitions, and publishes local Chenile services into the registry at startup.
- `service-registry-delegate`
  is the client-side delegate that talks to a remote registry endpoint and maintains a local cache of remote definitions.

### `chenile-proxies`

Modules:

- `chenile-proxy`

Responsibilities:

- `ProxyBuilder`
  creates a Java proxy for a Chenile service interface.
- `ProxyUtils`
  looks up remote service definitions and operation definitions from the registry.
- `RemoteProxyInvoker`
  performs the actual remote invocation.
- `ResponseBodyTypeSelector`
  reconstructs the correct `GenericResponse<T>` type for remote calls using service-registry metadata.

## End-to-end flow

### Server side

1. The server hosts `service-registry-service`.
2. On startup, `ServiceRegistryInitializer` walks the local Chenile configuration and saves each service definition.
3. Those definitions include:
   - service id
   - version
   - base URL
   - operation URLs
   - output type metadata

### Client side

1. The client includes `service-registry-delegate`.
2. `RemoteServiceRegistryInitializer` can publish local client services to a remote registry if needed.
3. `ServiceRegistryClientImpl` reads remote definitions from the server-side registry and caches them locally.
4. `ProxyBuilder` uses those definitions to create an interface-based proxy.
5. Business code calls the Java interface, not HTTP.

## Configuration needed

### Server package

The server must include the hosted registry service:

```xml
<dependency>
  <groupId>org.chenile</groupId>
  <artifactId>service-registry-service</artifactId>
</dependency>
```

And the Spring application must scan:

- `org.chenile.service.registry.configuration`

### Client package

The client must include:

```xml
<dependency>
  <groupId>org.chenile</groupId>
  <artifactId>service-registry-delegate</artifactId>
</dependency>
<dependency>
  <groupId>org.chenile</groupId>
  <artifactId>chenile-proxy</artifactId>
</dependency>
```

The client must also know where the remote registry is hosted:

```yaml
chenile:
  remote:
    service:
      registry: http://localhost:8000
```

### Read-only packages

Set this property in a package that must consume registry metadata without
publishing any of its locally declared services:

```yaml
chenile:
  service:
    registry:
      read-only: true
```

Read-only mode defaults to `false`. When enabled, both registry startup
initializers continue to load and cache existing definitions but do not publish
the package's Chenile services. The delegate also rejects a direct
`ServiceRegistryService.save(...)` call before it sends an HTTP request.

This is a package-level policy. It complements, rather than replaces,
`@ChenileController(registerInServiceRegistry = false)`, which suppresses one
specific service while publication remains enabled for the package.

## Replacing `RestClient` with Chenile proxy

## Before

The direct HTTP approach hard-codes URL structure and response parsing in application code.

Example pattern:

```java
restClient.post()
    .uri("/case-history")
    .body(entry)
    .retrieve()
    .toBodilessEntity();
```

And:

```java
restClient.get()
    .uri("/case-history/{caseId}", caseId)
    .retrieve()
    .body(CASE_HISTORY_LIST_RESPONSE);
```

Problems with this style:

- URL knowledge is duplicated in the client
- response typing is manual
- transport details leak into business code
- moving a service between local and remote invocation requires client rewrites

## After

Define and depend on the service interface:

- CaseHistoryService.java

Create a proxy bean:

```java
@Bean
CaseHistoryService caseHistoryService(ProxyBuilder proxyBuilder) {
    return proxyBuilder.buildProxy(CaseHistoryService.class, "caseHistoryService", null);
}
```

Then business code becomes:

```java
caseHistoryService.save(entry);
List<CaseHistoryEntry> entries = caseHistoryService.retrieve(caseId);
```

This is exactly the pattern now used by:

- AiModelConfiguration.java
- CaseMemoryService.java

## What the proxy needs

For `ProxyBuilder` to work, the service must be present in the registry with a Chenile service id.

In the `casehistory` example:

- the interface is `CaseHistoryService`
- the Chenile controller is registered as service id `caseHistoryService`

See:

- CaseHistoryController.java

Specifically:

```java
@ChenileController(value = "caseHistoryService", serviceName = "_caseHistoryService_")
```

The proxy bean must use the same service id:

```java
proxyBuilder.buildProxy(CaseHistoryService.class, "caseHistoryService", null)
```

## How response typing works

Remote Chenile calls return `GenericResponse<T>`.
The proxy layer reconstructs `T` from service-registry metadata.

That is handled in:

- [ChenileRemoteOperationDefinition.java](https://github.com/ajapros/chenile-service-registry/blob/main/service-registry-api/src/main/java/org/chenile/service/registry/model/ChenileRemoteOperationDefinition.java)
- [ResponseBodyTypeSelector.java](https://github.com/ajapros/chenile-proxies/blob/main/chenile-proxy/src/main/java/org/chenile/proxy/interceptors/ResponseBodyTypeSelector.java)

This is why the client can call:

```java
List<CaseHistoryEntry> entries = caseHistoryService.retrieve(caseId);
```

without hand-writing a `ParameterizedTypeReference`.

## When to keep `RestClient`

Use a Chenile proxy when:

- the target is a Chenile service
- the target is registered in the service registry
- you want interface-based invocation
- you want to hide transport details from business code

Use `RestClient` when:

- the remote system is not a Chenile service
- you need a one-off external API client
- the service contract is not represented as a shared Java interface

## Migration checklist

1. Move the target contract into a shared API module.
2. Host the target service through a normal Chenile controller and service id.
3. Include `service-registry-service` on the server.
4. Include `service-registry-delegate` and `chenile-proxy` on the client.
5. Point `chenile.remote.service.registry` to the server.
6. Set `chenile.service.registry.read-only=true` if the client must only read
   registry metadata.
7. Create a proxy bean with `ProxyBuilder`.
8. Replace `RestClient` code with the shared interface.
9. Remove manual URL and response-type handling from business services.

## Start here

- [chenile-service-registry](https://github.com/ajapros/chenile-service-registry)
- [chenile-proxies](https://github.com/ajapros/chenile-proxies)
- The [service registry modules](/developer/service-registry/) guide
{% endraw %}

## Client-side interceptors and proxy modes

*Added on chenile.org; not in the repo copy of this guide.*

- **Building a proxy.** `proxyBuilder.buildProxy(TargetService.class, "targetService", headerCopier[, ProxyMode])`
  returns an object that implements the target interface. The `HeaderCopier` decides which headers of the current
  request travel with the call; the usual one copies every `x-` header from the `ContextContainer`.
- **Proxy modes.** `ProxyMode.LOCAL`, `REMOTE` or `COMPUTE_DYNAMICALLY` (the default). `ProxyTypeRouter` makes the
  dynamic choice: local (`LocalProxyInvoker`, in process) when the target's monolith name equals this deployable's
  `chenile.monolith.name`, otherwise remote (`RemoteProxyInvoker`, over HTTP with `HttpInvoker`, or as an event
  through `ChenilePub`). `LOCAL` is not only for tests: a batch deployable can package its own headless copy of a
  service, unregistered, and call it in process while every other consumer reaches the registered deployment over
  HTTP. The service definition is still read from the registry, so some deployment must register the service.
  `buildProxy` also takes a `baseUrl` for remote calls; when it is null, the registry's URL is used.
- **Client processors.** A remote call runs a client-side chain against a `RemoteChenileExchange`: an exception
  handler, then the processors named for the service and the operation
  (`ServiceSpecificClientProcessorsInterpolation`, `OperationSpecificClientProcessorsInterpolation`), then response
  typing (`ResponseBodyTypeSelector`) and `ChenileResponseHandler`, which turns an error body back into an
  `ErrorNumException` with the same code and description.

<div class="callout">
  <div class="t">Where the classes live</div>
  Proxy: <code>org.chenile.proxy.builder.ProxyBuilder</code>, <code>invoker.ProxyTypeRouter</code>, <code>LocalProxyInvoker</code> / <code>RemoteProxyInvoker</code>, <code>interceptors.HttpInvoker</code>, <code>ChenileResponseHandler</code>, and the client-processor interpolations. Registry: <code>ChenileRemoteServiceDefinition</code>, <code>ServiceRegistryService</code>, <code>ServiceRegistryClientImpl</code>. Ships in <code>chenile-proxies</code> and <code>chenile-service-registry</code>.
</div>
