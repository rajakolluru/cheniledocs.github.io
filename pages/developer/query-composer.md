---
layout: doc
title: Chenile Query Composer
description: Assemble a selected, nested data tree from independent providers in parallel, driven by a JSON projection and an OWIZ tree.
permalink: /developer/query-composer/
---

# Chenile Query Composer {% include available-since.html version="2.1.38" %}

A screen, a rules engine or an agent often needs data from several independent sources at once: an order, its
customer, the customer's credit, the warehouse stock. The query composer assembles that data into one nested
response. The caller sends a **projection**, a JSON tree naming only the branches it needs. An OWIZ tree defines which
branches exist and which provider fills each one. Requested branches run in parallel; branches the caller left out do
not run at all.

The composer retrieves and assembles. It does not decide what is needed: the caller does. A rules engine selects its
context dependencies, an experience manager selects the data for a screen's widgets.

## Adding it

The module is `chenile-query-composer` in the `chenile-query-workflow-blueprints` repository. With the matching Chenile
parent, depend on it without a version:

```xml
<dependency>
    <groupId>org.chenile</groupId>
    <artifactId>chenile-query-composer</artifactId>
</dependency>
```

It replaces `query-service` in the old `chenile-graphql` repository. Packages and class names are unchanged:
`EntityQueryService` and `SearchCommand` are in `query-api`; `EntityQueryServiceImpl`, `QueryChain`,
`QueryPathCommand`, `GenericRTCommand`, `RTCommand` and `SearchContext` are in this module. Switching is a change of
artifact only.

## The tree mirrors the response

Each branch of the response is a command in an OWIZ flow. Intermediate nodes are `QueryChain` commands, which run
their children in parallel. Leaves are providers. The root element must be called `root`:

```xml
<flows>
  <flow id="query-test-flow" defaultFlow="true">
    <root first="true">
      <north-america>
        <mexico/>
        <us>
          <california/>
          <new-york>
            <nyc/>
            <syracuse/>
          </new-york>
        </us>
        <canada/>
      </north-america>
      <asia>
        <india>
          <karnataka><bangalore/></karnataka>
          <tamil-nadu><chennai/></tamil-nadu>
        </india>
        <china/>
      </asia>
    </root>
  </flow>
</flows>
```

OWIZ resolves a hyphenated tag to the camel-case bean of that name: `<north-america>` is the `northAmerica` bean,
`<tamil-nadu>` is `tamilNadu`. No `add-command-tag` declarations are needed. The bean name is also the key of that
branch in the request and the response, so JSON keys stay camel-case. A tag registered explicitly keeps its tag as the
key.

## Writing a provider

A leaf converts its part of the request to a typed request, calls a provider, and puts the result at its own path in
the response. There are two base classes:

| Base class | Request and result | Provider |
|---|---|---|
| `RTCommand<Filter>` | `SearchRequest<Filter>` in, the `SearchService` result out | A Chenile Query `SearchService<Filter>`, passed to the constructor |
| `GenericRTCommand<Request, Response>` | Any types | A `SearchCommand<Request, Response>`, passed to the constructor, or an override of `executeSearch` |

Both need `searchRequestType()`, the type the leaf's JSON is converted to:

```java
public class CreditCommand extends GenericRTCommand<CreditRequest, CreditSummary> {
    private final CreditService creditService;

    public CreditCommand(CreditService creditService) {
        this.creditService = creditService;
    }

    @Override
    protected CreditSummary executeSearch(Map<String, Object> headers, CreditRequest request) {
        return creditService.summary(headers.get("x-chenile-tenant-id"), request.customerId());
    }

    @Override
    protected TypeReference<CreditRequest> searchRequestType() {
        return new TypeReference<>() {};
    }
}
```

Override `executeSearch(headers, request)` when the provider needs the request headers; the one-argument form is
called otherwise. Override `copyToParent` to transform the result before it is placed in the response, and
`QueryChain.doTransformation` to reshape a branch after all its children have finished. Throw an `ErrorNumException`
(or use `generateException(status, subErrorCode, message)`) to report a failure with your own codes; the response
names the branch it came from.

## Wiring

The module has no controller and no auto-configuration: you register the beans. Create every bean in a
`@Configuration` class:

```java
@Configuration
public class CompositionConfiguration {
    @Bean ExecutorService compositionExecutor() {
        return Executors.newFixedThreadPool(32);
    }

    @Bean OrchExecutor<SearchContext> compositionTree(ApplicationContext context) throws Exception {
        XmlOrchConfigurator<SearchContext> configurator = new XmlOrchConfigurator<>();
        configurator.setBeanFactoryAdapter(name -> context.containsBean(name) ? context.getBean(name) : null);
        configurator.setFilename("com/acme/composition/order-view.xml");
        OrchExecutorImpl<SearchContext> executor = new OrchExecutorImpl<>();
        executor.setOrchConfigurator(configurator);
        return executor;
    }

    @Bean EntityQueryServiceImpl orderViewService(OrchExecutor<SearchContext> compositionTree) {
        return new EntityQueryServiceImpl(compositionTree);
    }

    @Bean QueryChain root(ExecutorService compositionExecutor) {
        QueryChain chain = new QueryChain();
        chain.setExecutorService(compositionExecutor);
        return chain;
    }

    // one QueryChain bean per intermediate node, one provider bean per leaf
}
```

`EntityQueryService.query(headers, request)` takes the request headers and the projection and returns the nested
response map. To publish it over HTTP, put it behind an ordinary Chenile controller, so it runs through the usual
interceptors:

```java
@RestController
@ChenileController(value = "orderViewService", serviceName = "orderViewService")
public class OrderViewController extends ControllerSupport {
    @PostMapping("/order-view")
    public ResponseEntity<GenericResponse<Map<String, Object>>> query(HttpServletRequest httpServletRequest,
            @RequestHeader Map<String, Object> headers, @RequestBody Map<String, Object> request) {
        return process("query", httpServletRequest, headers, request);
    }
}
```

The module's tests (`SpringTestConfig`, `query-orch.xml`, `QueryController`) are a complete working example.

## Requests and responses

The projection names the branches to run. An empty object selects a leaf with no parameters; a leaf's object is its
request, converted to the leaf's request type:

```json
{
  "asia": { "china": {} },
  "northAmerica": {
    "us": { "newYork": { "syracuse": { "filters": { "zone": "east" } } } },
    "canada": {}
  }
}
```

Only `china`, `syracuse` and `canada` run. The response has the same shape, with each leaf's result at its path:
`asia.china`, `northAmerica.us.newYork.syracuse`, `northAmerica.canada`.

A provider that returns null leaves its key out; that is not a failure. A projection that selects nothing, `{}` or a
branch such as `"asia": {}`, succeeds with an empty result. Chenile's HTTP layer leaves empty objects out of the JSON,
so an HTTP client sees neither a null result nor an empty branch: a missing key without a matching entry in `errors`
means there was nothing to return.

## When branches fail

A composition can partly succeed. The outcome depends on how much failed:

| What happens | Result |
|---|---|
| Every requested branch succeeds | HTTP 200, the full tree |
| Some branches fail | HTTP 206, `success: true`. The tree holds the branches that succeeded; each failure is a warning with code 206, the provider's sub-error code and description, and `field` set to the branch's path, for example `root.northAmerica.us.newYork.syracuse` |
| Every requested top-level branch fails | `success: false`, no tree, and one error per failed leaf, carrying the leaves' own codes and paths |
| The projection has a key the tree does not define, at the top level | HTTP 400, sub-error code `101`, naming the key and the level |
| The same, inside a branch | Only that branch fails: a 206 warning with sub-error code `101` |
| A leaf's request cannot be converted to its request type | Sub-error code `102` for that branch |
| A provider is still running when its chain's timeout expires | It is cancelled and that branch fails with sub-error code `905` at its own path |

A client therefore checks `success`, then reads `errors` for the branches that are missing, by `field`.

## Threads

Each `QueryChain` runs its children on the `ExecutorService` you give it, and waits for them. Nested chains on one
bounded pool can therefore wait on each other: with a pool of size *n* and more than *n* chains waiting at once, the
pool can starve. Size the pool for the depth and breadth of the tree and the expected concurrency, or give the levels
separate pools. A chain waits at most 20 seconds for its children; `setTimeoutInMillis` changes it per chain. A child
still running then is cancelled (interrupted) and reported as a `905` failure at its own path, and the rest of the tree
is returned. Give a nested chain a shorter timeout than its parent, so the failure names the slow leaf rather than the
whole branch, and make providers stop when interrupted.

## Where to go next

- [The Chenile Query concept](/concepts/11-chenile-query/): the named queries a leaf can call through `RTCommand`.
- [OWIZ](/concepts/10-owiz/): the orchestration library the tree is built on.
- The module's README in `chenile-query-workflow-blueprints/chenile-query-composer`.
