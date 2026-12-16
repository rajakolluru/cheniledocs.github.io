---
permalink: /concepts/11-chenile-query/
title: "Chenile Query: CQRS with MyBatis, named queries and security built in"
short: "Chenile Query"
order: 11
summary: "Chenile separates reading from writing. Commands use JPA through Spring repositories; queries use MyBatis over views shaped for reading. A named query is a JSON definition and a select, served by one endpoint with filters, sorting, paging, per-query acls, relationship-based filters, per-tenant databases, workflow actions per row and an MCP tool, with JSON maps or DTOs as you prefer."
---

## Commands and queries want different tools

Chenile wants applications to follow CQRS, command query responsibility segregation, without effort. The two sides
use different frameworks because they have different needs.

**Commands use an ORM.** Changing state means loading an aggregate, enforcing its rules and saving it, with
optimistic locking, cascades, auditing and every kind of persistence mapping. JPA and Hibernate do this well, and
Spring Data repositories put a simple API on top. Chenile's services and workflows store their entities this way.

**Queries do not.** An ORM is the wrong tool for reading, for three reasons:

- **Queries should not read the entity tables.** CQRS recommends reading from views, ordinary or materialised,
  rather than from the tables the commands write. The joins are done up front, calculations and aggregations can be
  computed beforehand, and a materialised view acts as a cache. An entity model maps tables, not views shaped for
  one screen.
- **Consumers need DTOs, not entities.** A screen listing accounts does not want an `Account` entity. It wants the
  account with the customer's first and last name, the branch and the balance: fields from several entities in one
  row.
- **Filters cross entities.** "All accounts that belong to someone whose last name is Smith" filters on one entity
  and returns another. In an ORM that becomes a join query written by hand anyway.

So the query side uses [MyBatis](https://mybatis.org/mybatis-3/). MyBatis is a mapper, not an ORM: you write the
SQL, against a view if you like, and it maps the result set to maps or to classes. That is exactly what the read
side needs, and nothing more.

The [How it works tab](/how-it-works/query/) follows one query from request to rows.

## A query is configuration

Chenile Query, in `chenile-query-workflow-blueprints`, is a generic query framework on top of MyBatis. A *named
query* is two pieces of configuration and no Java:

- **A MyBatis select**, in a mapper file. It reads whatever view or tables you choose and uses `${orderby}` and
  `${pagination}` where sorting and paging go.
- **A definition**, in JSON: the query's external name, the select it runs, its acls, whether it is sortable and
  paginated, and metadata for each column.

```json
{ "id": "Account.search", "name": "accounts",
  "acls": ["QUERY_READ"], "paginated": true, "sortable": true,
  "workflowName": "account",
  "columnMetadata": {
    "lastName": { "filterable": true, "likeQuery": true },
    "status":   { "filterable": true, "containsQuery": true },
    "openedOn": { "filterable": true, "betweenQuery": true, "columnType": "Date" },
    "balance":  { "sortable": true, "columnType": "Number" } } }
```

Every named query is served by one operation, `POST /q/{name}`, with the same request and response shapes. The
client sends plain values; the column metadata says how each one applies. A `likeQuery` column gets `%…%`, a
`containsQuery` column becomes an `IN` list, a `betweenQuery` column takes a from–to pair, and a filter on a column
that is not filterable is dropped.

Around that the framework provides what every query needs:

- **Sorting and paging.** For a sortable, paginated query it fills `${orderby}` and `${pagination}`. A client can
  sort only on columns marked `sortable`; any other sort name is rejected with a 400 before SQL runs, because sort
  names become part of the SQL. Totals come
  from a companion `-count` select, or, where counting is too expensive, from fetching one row more than the page
  to learn whether there is a next page. `countOnly` returns just the count.
- **Columns for the client.** The response carries the column metadata, so a grid can build its columns, filters and
  sort controls from it. A column can name a `dropDownQuery` whose values come back with it.
- **Workflow awareness.** A query that names its workflow returns, with each row, the actions allowed in that row's
  state. A `toDoList` request narrows the rows to the states the caller can act on, ordered by the query's lateness
  columns when it has them.

The [`mybatisQuery` blueprint](/concepts/12-jgen/) generates a query module, mapper, definition and Cucumber tests
included. The sample query services in chenile-samples have almost no Java at all.

## Security in the query itself

Read access is where most data leaks happen, so security is part of the query framework, not an afterthought.

**Each query has its own acls.** One operation serves every query, but each named query is published as a variant
of it with its own authorities, read from the tenant's definition of that query. With security on, a caller without
`QUERY_READ` for `accounts` gets a 403 before any SQL runs.

**Relationship- and attribute-based rules join the domain data.** ReBAC (relationship-based access, such as "I can
see my reportees' accounts") and ABAC (attribute-based access, such as region or classification) are hard to bolt
onto query results afterwards. Chenile keeps the security tables in the same consolidated database as the domain
tables, so a select can simply join them. A server-side interceptor puts the caller's context into the request's
system filters. The user filter that ships with Chenile Query, registered as a post-processor
(`chenile.post.processors=queryUserFilterInterceptor`), adds `authIds`: the caller plus everyone who reports to them,
found by a query of its own. The select joins its access table on that list. System filters are set only on the server: they are never read
from a client's JSON, and neither the client's filters nor its custom variables can replace them. The rule is written once, in SQL, next to the
data it protects, and paging and counting stay correct because the filtering happens in the database.

## DTOs are optional

Many consumers of queries never touch Java. A data grid reads JSON, and so does an AI agent. For them a Java DTO
for the filters and another for the rows would only be ceremony. So the request is a JSON map of filters, and each
row comes back as a map shaped by the select.

When a Java caller does want types, nothing is lost: point the select's `resultType` or a `resultMap` at a DTO, and
MyBatis maps the rows to it.

## Every query is also a tool for agents

The optional `query-mcp` module serves the same queries at `/mcp/q/{name}` and publishes each named query as its own
MCP tool, `mcpQuerySearch_accounts` and so on. Its input schema is built from the definition: the filters the query
accepts, whether it pages and sorts, and its description. The agent is guarded by the same per-query acls, and the
same relationship filters, as any other caller.

## Built for many tenants

The query side is multi-tenant out of the box:

- **A database per tenant.** Queries run through a routing datasource that picks the database from the request's
  `x-chenile-tenant-id`. A request without a tenant is refused, unless a default tenant is configured.
- **A definition per tenant, when needed.** A tenant can have its own definition of a query, with other columns or
  acls, under the same name. Every other tenant keeps the base definition.
- **Definitions in a database.** Besides classpath files, definitions and mappers can be loaded from a JDBC catalog,
  with a base scope and tenant scopes, so they can be managed in a database instead of shipped in the jar.

That is the thread picked up in [part 13](/concepts/13-multi-tenant-saas/).

## Try it

The query builder in miniature. Toggle the filters and sort; watch the `SearchRequest` a client would send, and the
rows it returns:

<div class="jsx" data-jsx="query"></div>

## Where to go next

- [How it works: a named query](/how-it-works/query/), animated.
- [The query guide](/developer/query-catalog/): definition files, the JDBC catalog, tenants and configuration.
- [The mybatisQuery blueprint](/developer/jgen-blueprints/).
- [The query composer](/developer/query-composer/): one request that runs several queries and other providers in
  parallel and returns them as one nested tree.
