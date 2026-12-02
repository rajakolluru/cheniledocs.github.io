---
layout: doc
docs_section: developer
title: "Route a query by tenant"
description: "Use two H2 databases to prove tenant-aware query routing and fail-closed behavior for an unknown tenant."
permalink: /tutorials/tenant-aware-query/
---

# Route a query by tenant

<span class="version-label">Tested with Chenile 2.1.36</span> · Intermediate · Java 25 and Maven

You will run the same `/q/students` query against two databases in one Spring application. The `default` tenant retains the sample's students; `south` contains one distinct student. HTTP checks prove the databases are separate and an unknown tenant cannot fall back to the default.

This walkthrough uses MyBatis datasource routing already available in the published 2.1.36 release. It does not depend on the unreleased 2.1.37 server-side filter additions.

## Start from the released sample

Use a fresh checkout for this tutorial. The tag keeps the source and its Maven parent on the same published release. No broker or external database is needed; tests start Spring and exercise HTTP through MockMvc.

```bash
git clone --branch 2.1.36 --depth 1 https://github.com/rajakolluru/chenile-samples.git chenile-tutorial
cd chenile-tutorial
```

Work through the changes below, or apply the [complete tutorial patch]({{ '/assets/tutorials/tenant-query.patch' | relative_url }}) to this unmodified checkout:

```bash
curl -fsSL https://chenile.org/assets/tutorials/tenant-query.patch -o /tmp/chenile-tenant-query.patch
git apply --check /tmp/chenile-tenant-query.patch
git apply /tmp/chenile-tenant-query.patch
mvn -f student-query-service/pom.xml test
```

All paths below are relative to the checkout root. The patch and manual edits are two ways to make the same change; choose one.

## Follow the query from HTTP to SQL

In `student-query-service`, inspect:

| File | Role |
| --- | --- |
| `src/main/resources/org/chenile/samples/query/service/mapper/student.json` | Public name `students`, mapper id `Student.getAll`, filter and sort metadata |
| `src/main/resources/org/chenile/samples/query/service/mapper/student.xml` | MyBatis result mapping, SQL and matching count query |
| `src/test/resources/application.yml` | Query datasource map and fallback tenant |
| `src/test/resources/schema.sql` | Original 30-row H2 fixture |

Chenile reads `x-chenile-tenant-id` into request context. `QueryTenantResolver` chooses the explicit tenant or, when it is absent or blank, `query.defaultTenantId`. The routing datasource then chooses a configured connection pool. Tenant names must match the keys in `query.datasources`.

The base query definition has no tenant override, so both tenants share the same metadata and SQL. Database selection provides the isolation in this example; a filter in the request body does not select the tenant.

## Add a second connection pool

Keep the existing `query.defaultTenantId: default` and `query.datasources.default` entries in `src/test/resources/application.yml`. Add `south` beside `default`, under `datasources`:

```yaml
query:
  defaultTenantId: default
  datasources:
    # Keep the existing default pool here.
    south:
      maximumPoolSize: '2'
      minimumIdle: '1'
      username: demo
      password: password
      jdbcUrl: "jdbc:h2:mem:south;DB_CLOSE_DELAY=-1;DB_CLOSE_ON_EXIT=FALSE;INIT=RUNSCRIPT FROM 'classpath:south.sql'"
  # Keep the existing mapperFiles and definitionFiles entries here.
```

Merge this fragment into the existing `query` block; do not add a second `query` key or remove the mapper locations. The original pool points to H2 database `demo`; the new pool points to `south`. Each application instance owns its pools, so account for tenant count when sizing production connections.

## Give south a distinguishable fixture

Create `student-query-service/src/test/resources/south.sql`:

```sql
CREATE TABLE IF NOT EXISTS student (
  ID INT PRIMARY KEY, name VARCHAR(25), branch VARCHAR(25),
  percentage INT, phone VARCHAR(25), email VARCHAR(25)
);
MERGE INTO student (ID, name, branch, percentage, phone, email) KEY(ID)
VALUES (101, 'South Student', 'Chennai', 90, '5550101', 'south@example.test');
```

H2's connection initializer runs this script for each new south connection. The statements are repeatable. This is a test fixture; production schemas need controlled migrations and credentials from your deployment configuration.

## Prove routing at the HTTP boundary

Create `student-query-service/src/test/resources/rest/features/tenant-query.feature`:

```gherkin
Feature: A query routes to the requested tenant database

Scenario: South reads only its own rows
    When I construct a REST request with header "x-chenile-tenant-id" and value "south"
    When I POST a REST request to URL "/q/students" with payload
    """
    {}
    """
    Then the http status code is 200
    And the REST response key "maxRows" is "1"
    And the REST response key "list[0].row.id" is "101"
    And the REST response key "list[0].row.name" is "South Student"

Scenario: Default reads the original database
    When I construct a REST request with header "x-chenile-tenant-id" and value "default"
    When I POST a REST request to URL "/q/students" with payload
    """
    {}
    """
    Then the http status code is 200
    And the REST response key "maxRows" is "30"
    And the REST response key "list[0].row.id" is "1"

Scenario: Unknown tenant fails instead of using default
    When I construct a REST request with header "x-chenile-tenant-id" and value "missing"
    When I POST a REST request to URL "/q/students" with payload
    """
    {}
    """
    Then the http status code is 500
    And success is false

```

The first two scenarios use the same endpoint and mapper but see different rows. The last checks fail-closed routing. In 2.1.36 an unconfigured tenant produces `500`; it must never return the default tenant's data.

The existing query feature also exercises requests with no tenant header, which continue to use the configured default. To require a tenant on every request, remove `query.defaultTenantId` and test the missing-header failure as well. Do that as a separate change, since the original feature depends on the fallback.

## Run the checks

```bash
mvn -f student-query-service/pom.xml test
```

Eight scenarios should pass: five original query checks and three routing checks. The HTTP service is started inside the test; these URLs are MockMvc requests, so a separately running server is unnecessary.

If south returns the original 30 students, inspect its `jdbcUrl` and the request header. If startup fails, check YAML indentation and that the default tenant names an existing pool. If the SQL fails, verify `south.sql` reached `target/test-classes` and both databases have the same schema.

## Connect authenticated tenancy

A caller-supplied header alone is not authorization. Before using this pattern in production, bind the tenant to the authenticated identity and reject unauthorized tenant selections in a policy. Decide explicitly whether missing tenancy should be rejected or use a fallback; a public multi-tenant API usually needs the former.

For a shared-table model you also need a mandatory server-controlled tenant predicate in both the row and count queries. Do not rely on an optional client filter for isolation. See [query runtime and catalog]({{ '/developer/query-catalog/' | relative_url }}) and [multi-tenancy]({{ '/concepts/13-multi-tenant-saas/' | relative_url }}) for the broader choices.
