---
layout: doc
title: JGen blueprint reference
description: Every built-in JGen blueprint, its prompts and defaults, plus the engine features — composable and aggregated blueprints, conditional templates and declarative input validation — added in 2.1.32.
permalink: /developer/jgen-blueprints/
---

# JGen blueprint reference

JGen has its own release line. **JGen 2.5.3** builds with and generates projects for
published **Chenile 2.1.37** by default. The framework's next development version is
2.1.38; it is not the generator default. Blueprint changes that use the new trigger
and schedule APIs require Chenile 2.1.36 or later. See the
[2.1.36 release notes](/release-notes/2.1.36/) and
[JGen releases](https://jgen.chenile.org/releases/). Version labels below identify
when a feature was introduced or its minimum runtime.

The released versions of `chenile-service`, `wfservice` and `wfcustom` require
**Chenile 2.1.37** for the polymorphic contract APIs. Their `sinceVersion` gate rejects
older targets before writing files; JGen 2.5.3 targets 2.1.37 by default.

[JGen](/concepts/12-jgen/) is Chenile's Java code generator (repository `rajakolluru/chenile-gen`). A **blueprint** is a template tree plus a `META-INF/blueprint.json` that declares its prompts; the engine copies the tree, renders Mustache templates, renames placeholder paths (`__service__`, `__Service__`, `__application__`, …), applies conditional folders (`%%jpa=true%%`), invokes other blueprints through aggregation markers (`{% raw %}%{{minimonolith role=server}}{% endraw %}`), and runs the blueprint's init hook. Every blueprint also accepts an optional parent POM and extra dependencies. See [engine features](#engine-features) below and [writing blueprints](/concepts/15-blueprints/).

```sh
git clone https://github.com/rajakolluru/chenile-gen.git && cd chenile-gen
make clean all && source setpath.sh
jgen                                   # interactive: pick a config, then a blueprint
jgen -g <blueprint> -o <folder>        # write <folder>/input-file.json, a sample input contract
jgen -f <folder>/input-file.json       # generate non-interactively
```

Defaults such as package (`com.mycompany.myorg`), version and output folder come from the JGen configuration. `jgen -e default` writes `~/.jgen/configs/default.json`, which every run without `-c` then uses; `jgen -e acme` writes a named one for `-c acme`. See [configuration](https://jgen.chenile.org/configuration/).

## Blueprint catalogue

| Blueprint | Generates | Since |
|---|---|---|
| [`chenile-service`](#chenile-service) | An HTTP Chenile service (`-api` + `-service`) | — |
| [`chenile-headless-service`](#headless) | A non-HTTP Chenile service | **2.1.31** |
| [`chenile-ecosystem`](#ecosystem) | A complete ecosystem composed from the other blueprints | **2.1.31** |
| [`wfservice`](#wfservice) | A workflow (state-machine) service | — |
| [`wfcustom`](#wfcustom) | A workflow service from your own states XML | — |
| [`mybatisQuery`](#mybatisquery) | A metadata-driven MyBatis query module | — |
| [`minimonolith`](#minimonolith) | A deployable Spring Boot mini-monolith | — |
| [`chenile-process-workers`](#process-workers) | API + service JARs for one process definition | **2.1.32** |
| [`chenile-process-worker-set`](#process-worker-set) | Expands a whole process spec into per-definition worker modules | **2.1.34** |
| [`chenile-process-management`](#process-management) | A process **server + worker deployment** (server, one shared worker-listener, per-definition worker JARs, optional registry) | **2.1.32** |
| [`batch`](#batch) | A batch process from a hierarchy JSON | — |
| [`chenile-interceptor`](#interceptor) | A Chenile interceptor (service policy) | — |
| [`it`](#it) | An integration-test project | — |
| [`jgen-blueprint`](#jgen-blueprint) | A new JGen blueprint | — |
| [`jgen-extension`](#jgen-extension) | A new JGen extension jar (path tag, language pack, template engine) | — |

**Version gating.** A blueprint may declare `sinceVersion`; JGen validates it against your configured `chenileVersion` through its OWIZ processor chain **before** any hook runs or file is written — so you can't generate code your runtime doesn't support.

## Services

### <a id="chenile-service"></a>`chenile-service`
Prompts: `service`, `serviceVersion`, `destFolder`, `security` (n), `jpa` (y), `cloudSwitchEnabled` (n), `enableMCP` (n). Produces `<svc>-api` (model + interface) and `<svc>-service` (controller, implementation, configuration, health checker, error codes, BDD tests, `scripts/curl-scripts.sh`). Endpoints: `POST /<svc>`, `GET /<svc>/{id}`, `POST /<svc>/op1`.

### <a id="headless"></a>`chenile-headless-service` <span class="version-anchor" aria-hidden="true">2.1.31</span>

{% include available-since.html version="2.1.31" %}
Prompts: `service`, `serviceVersion`, `destFolder`, `registerInServiceRegistry` (y). Generates a [transport-neutral](/developer/annotation-based-services/) service — a plain Spring bean with `@ChenileController`, `@ChenileOperation` and `@ChenileBody`, no HTTP routes — reachable in-process, from events or from serverless hosts.

### <a id="wfservice"></a>`wfservice`
Prompts: `service`, `serviceVersion`, `destFolder`, `activity` (mandatory/optional activities), `enablement` (config-based enable/disable of states and transitions), `jpa`, `cloudSwitchEnabled`, `security`, `enableMCP`. Generates an `OPENED → ASSIGNED → RESOLVED → CLOSED` workflow, its STM XML, actions, entity store, `POST /<svc>`, `GET /<svc>/{id}`, `PATCH /<svc>/{id}/{eventID}` and the `/<svc>/info/*` introspection endpoints (state diagram, allowed actions, JSON, test cases).

### <a id="wfcustom"></a>`wfcustom`
As `wfservice`, but driven by your own states XML file (`xmlFile`).

### <a id="mybatisquery"></a>`mybatisQuery`
Prompts: `namespace`, `namespaceVersion`, `destFolder`, `security`. Generates a MyBatis mapper (`<ns>.xml`, including the `-count` query for pagination) and query metadata (`<ns>.json`), served at `POST /q/<name>` by the query controller. See [Chenile Query](/concepts/11-chenile-query/).

## Deployables

### <a id="minimonolith"></a>`minimonolith`
Prompts: `monolith`, `monolithVersion`, `destFolder`, `jpa`, `cloudSwitchEnabled`, `security`, `enableMCP` (+ `mcpServerName`, `mcpInstructions`), `enableServiceRegistry` (host the registry), `enableServiceRegistryDelegate` (+ `serviceRegistryUrl`), `dependencies` (the services to host), `enableQueryController`, `enableH2Console`. A Spring Boot deployable hosting one or more services; MCP is served at `/mcp` when enabled.

### <a id="ecosystem"></a>`chenile-ecosystem` <span class="version-anchor" aria-hidden="true">2.1.31</span>

{% include available-since.html version="2.1.31" %}
Composes the blueprints above into a working system in one folder:

| Prompt | Default | Adds |
|---|---|---|
| `ecosystem`, `ecosystemVersion`, `destFolder` | — | names the enclosing folder and versions |
| `service`, `monolith` | `${ecosystem}Service`, `${ecosystem}Monolith` | the HTTP service and its primary mini-monolith |
| `security`, `jpa` | n, y | applied to generated mini-monoliths |
| `includeServiceRegistry` (+ `serviceRegistryMonolith`, `serviceRegistryUrl`) | n | a separate registry host; the primary monolith becomes its delegate |
| `includeCconfig` | n | [cconfig](/concepts/08-configuration-management/) in the primary monolith |
| `includeHeadlessService` (+ `headlessService`, `headlessMonolith`) | n | a headless service with its own monolith |
| `includeQueryService` (+ `queryNamespace`, `queryMonolith`) | n | a MyBatis query service with a query-controller monolith |

Each composed project is generated in isolation before being placed together, so filename processing can't interfere. An **enclosing Maven reactor parent POM** builds every selected project; their root POMs inherit from it.

## Process management and batch

### <a id="process-workers"></a>`chenile-process-workers` <span class="version-anchor" aria-hidden="true">2.1.32</span>

{% include available-since.html version="2.1.32" %}
Generates the **API + service JARs for one [process](/developer/process-management/) definition**: a **leaf** type gets an **executor**; a **non-leaf** type gets a **splitter + aggregator**. Prompts: `workerModule`, `application`, `packageName`, `processType`, `name`, `inputType`, `leaf` (y), `children` (array of `name`/`inputType`), version, and the usual `destFolder` / `super_pom` / `dependencies`. The generated `doStart` hooks throw until you implement them — they are application code — and the payload model comes from the application's API JAR. Normally you don't invoke this directly: `chenile-process-worker-set` calls it once per definition.

### <a id="process-worker-set"></a>`chenile-process-worker-set` <span class="version-anchor" aria-hidden="true">2.1.34</span>

{% include available-since.html version="2.1.34" %}
Takes a complete, prepared process definition set and **expands it into per-definition worker modules**, invoking `chenile-process-workers` once per process type. It owns the iteration (and the process-definition validation) so the process-management aggregate stays simple. You rarely run it standalone — `chenile-process-management` invokes it once with `%{{chenile-process-worker-set}}`.

### <a id="process-management"></a>`chenile-process-management` <span class="version-anchor" aria-hidden="true">2.1.32</span>

{% include available-since.html version="2.1.32" %}
Generates the whole **[server + worker deployment](/developer/process-management/)** — not a single app — by **composing** `minimonolith` and `chenile-process-worker-set`. From native `processMap` definitions it emits a process **server**, a headless **worker**, **per-definition worker JARs** and an **optional service registry**, decoupled over **Kafka**.

Prompts: `application`, `applicationVersion`, `destFolder`, `processSpec` (native `processMap` file), `scheduleSpec` (optional, **separate** schedules), `definitionSource` (`json` | `database`), `registryMode` (`create` | `existing` + `existingRegistryUrl`), `registryPlacement` (`server` recommended | `separate`), `serverDeploymentUrl` / `workerDeploymentUrl` / `registryDeploymentUrl` (`:8000/:8001/:8002`), `transport` (`kafka`), `workTopic` (`<application>-work`, fills any definition lacking `config.queue`), `topicPerClient` (`n`; `y` publishes to `<workTopic>-<tenant id>` and runs one worker deployment per client), plus `super_pom` / `dependencies`.

The process spec keeps the runtime's **native shape** (not the old `processes[]` array):

```json
{
  "processMap": {
    "Import":    { "leaf": false, "config": {"partitionSize": "100"} },
    "Partition": { "parentProcessType": "Import", "leaf": false },
    "Record":    { "parentProcessType": "Partition", "leaf": true }
  },
  "inputFields": { "Import": {"batchId": "string"}, "Record": {"recordId": "string"} }
}
```

Schedules are a **separate** JSON array (`scheduleSpec`), checked by the generator, packaged only by the server as `schedules.json` and seeded **disabled** into chenile-scheduler-db (generated projects need Chenile 2.1.36). `inputFields` map to typed DTOs; a definition with no children is a leaf; `predecessorProcessType`/`predecessorArgs` chain processes. Names, hierarchy, deployment URLs and the Kafka topic are validated before any file is written.

**Generated modules:**

- `<app>-api` — shared typed payloads and process-start contracts.
- `<app>-server-config` — native definitions + cron seeds (server only).
- `<app>-server-service` — typed Chenile HTTP services, process bootstrap, runtime services and acknowledged Kafka publication (trigger `202`/`Location`). Ships **no** business workers.
- `<app>-<processType>-workers` — one API + service JAR per definition (via `chenile-process-worker-set` → `chenile-process-workers`).
- `<app>-worker-listener` — **one** headless `ProcessWorkListener` plus Chenile Kafka's generic consumer. Its `@ChenileController(serviceSelector = "processWorkServiceSelector")` routes each message, by its `processType` / `workerType` headers, to the worker bean named `<processType>Executor|Splitter|Aggregator`, and `@BodyTypeSelector("processWorkBodyTypeSelector")` binds the payload to that worker's typed input (2.1.35; see [service selection](/developer/runtime-internals/#choosing-the-implementation-per-request)). Configured topics map to the `process-work` event; it restores the tenant and calls back through the registry-backed delegate. A worker's own exception is reported to the server as a `…WithErrors` event; callback or malformed-delivery failures get **bounded retries, then a dead-letter topic** (default suffix `.DLT`). No process datasource, process service or JDBC starter. (The server has no separate Kafka publisher — publication is the queue-based starter's job.)
- `<app>Server`, `<app>Worker` — composed `minimonolith` hosts (the server uses one queue-based Kafka starter; the worker has no process DB); `<app>Registry` only when the registry is placed separately.

```sh
jgen-cli/bin/jgen.sh -f bp-process-management/examples/file-upload-input.json
cd output/uploads && mvn install
```

Generated server/worker tests run over Kafka with `KafkaBaseTest` (Testcontainers) — **Docker must be running** for `mvn install`. Examples in `bp-process-management/examples` include a FileUpload pair and a three-level hierarchy. The stock [`process-admin-server`](/developer/process-admin/) is in-VM and ships no workers; use this blueprint for a real deployment.

### <a id="batch"></a>`batch`
Prompts: `batch`, `batchVersion`, `destFolder`, `batchJson` (the hierarchy). Uses the unified `config` and predecessor fields as of 2.1.31; prefer `chenile-process-management` for new typed multi-level work.

## Building blocks

### <a id="interceptor"></a>`chenile-interceptor`
Prompts: `interceptorName`, `interceptorVersion`, `destFolder`. Scaffolds a [service policy](/concepts/03-service-policies/) extending `BaseChenileInterceptor`.

### <a id="it"></a>`it`
Prompts: `app`, `appVersion`, `entity`, `destFolder`, `security`. An integration-test project using `it-cucumber-utils` from `chenile-bdd` — the same Gherkin [run over REST Assured](/concepts/06-bdd-testing/).

### <a id="jgen-blueprint"></a>`jgen-blueprint`
Prompts: `blueprintName`, `destFolder`, `buildInJgen` (n), then `standaloneRepo`, `groupId` (`<com>.<company>.<org>`), `blueprintVersion` and `githubRepository` for a self-contained project, plus `security`, `jpa`, `cloudSwitchEnabled`. Generates a new blueprint — JGen generating JGen — as a self-contained project (or, with `buildInJgen`, a module of chenile-gen/jgen), with its Java package built from the configuration. See [Authoring a blueprint](#authoring-a-blueprint).

### <a id="jgen-extension"></a>`jgen-extension`
Prompts: `extensionName`, `destFolder`, the same layout questions, then `pathTag` (y), `languagePack`, `templateEngine`. Generates `jgen-ext-<name>`, a jar of [JGen extensions](https://jgen.chenile.org/extensions/) that exposes no blueprint; its tests use a sample blueprint kept in `src/test`.

## <a id="authoring-a-blueprint"></a>Authoring a blueprint

A blueprint is a `bp-<name>` Maven module with a JSON contract (`META-INF/blueprint.json`), an optional Java init
hook and a template tree; jgen finds every `META-INF/blueprint.json` on its classpath. Why you would write one is in
[Writing blueprints](/concepts/15-blueprints/).

{% raw %}
### 1 · The JSON contract

```json
{
  "name": "chenile-service",
  "description": "Generates a Chenile Service",
  "templateFolder": "service-template",
  "initHook": "org.chenile.jgen.blueprint.service.InitServiceBlueprint",
  "inputFields": [
    { "name": "service", "type": "STRING",  "description": "Name of Service", "defaultValue": "${defaultServiceName}" },
    { "name": "jpa",     "type": "BOOLEAN", "description": "Enable JPA",       "defaultValue": "y" },
    { "name": "security","type": "BOOLEAN", "description": "Enable Security",  "defaultValue": "n" }
  ]
}
```

- **`inputFields`** drive the interactive prompts and the sample file that `jgen -g <name>` emits. Types are `STRING`, `BOOLEAN` (entered as `y`/`n`, normalized to `"true"` when enabled), and `FILE` (must point to an existing file).
- **`defaultValue`** may reference config placeholders like `${defaultServiceName}` or `${defaultVersion}`, resolved from the chosen config before prompting.
- **`templateFolder`** names the template directory under `src/main/resources`.
- **`initHook`** is the fully-qualified class name of an optional hook.

### 2 · The init hook

The JSON is declarative; the hook is imperative. It implements `InitHook` and configures a `BlueprintConfig` — most commonly by setting a **`postInputCaptureHook`** that derives extra variables after the user's answers are captured:

```java
public class InitServiceBlueprint implements InitHook {
  @Override
  public void init(BlueprintConfig cfg) {
    cfg.postInputCaptureHook = (Map<String,Object> map) -> {
      String service = (String) map.get("service");
      map.put("Service", CapUtils.capitalizeFirst(service));  // now templates can use {{Service}}
    };
  }
}
```

`BlueprintConfig` also exposes a `postProcessHook` (run after files are generated) and the blueprint's `name`, `description`, `templateFolder` and `inputFields`. Simple blueprints just capitalize a name; advanced ones do real work — **`bp-wfcustom`** parses a workflow STM XML file and injects state/transition and test-case data into the map; **`bp-batch`** reads a batch-definition JSON and computes parent/child process metadata — all before a single template is rendered.

### 3 · The template tree

The template folder is an ordinary directory that jgen copies and renders:

```text
service-template/
└── __service__/                     ← folder name is a placeholder
    ├── Makefile.mustache            ← ".mustache" files are rendered
    ├── pom.xml.mustache
    ├── __service__-api/ …           ← nested placeholders
    └── __service__-service/ …
```

Three rules cover almost everything:

- **Placeholder paths** — `__service__`, `__com__`, `__company__`, `__org__` in file and folder names are replaced with the resolved values, so packages and module names come out right.
- **`.mustache` contents** — any `{{variable}}` inside a `.mustache` file is substituted; the `.mustache` suffix is dropped on output.
- **Conditionals** — `{{#security}}…{{/security}}` / `{{#jpa}}…{{/jpa}}` toggle blocks of content, and marker folders such as `%%gitInit=true%%` toggle whole subtrees and post-actions (like initializing a git repo).

### Scaffold one with `jgen-blueprint`

The fastest way to author one is the recursive **`jgen-blueprint`** blueprint, which scaffolds a complete `bp-*` project for you:

```bash
jgen
# choose:  jgen-blueprint
# blueprintName:  awesomething
```

That generates `bp-awesomething/` with a ready `blueprint.json`, an `InitAwesomethingBlueprint` hook, and a starter template folder. From there:

<div class="callout key">
  <div class="t">Four steps to a working blueprint</div>
  <strong>1.</strong> Edit <code>blueprint.json</code> — declare your <code>inputFields</code> and description.
  <strong>2.</strong> Build your template tree — add files, use <code>__placeholders__</code> in paths and <code>{{vars}}</code> / <code>{{#flags}}</code> inside <code>.mustache</code> files.
  <strong>3.</strong> (Optional) enrich the map in your <code>InitHook</code> — derive names or parse an input <code>FILE</code>.
  <strong>4.</strong> Build the module and put its jar on jgen's classpath — it now appears in the menu and via <code>jgen -g awesomething</code>.
</div>
{% endraw %}

<div class="callout"><div class="t">Where the engine lives</div>
Engine &amp; model: <code>jgen-base</code> (<code>BlueprintConfig</code>, <code>InitHook</code>, the classpath registry and file pipeline). CLI: <code>jgen-cli</code> (<code>GenMain</code>, <code>InputCapture</code>). Blueprints: the <code>bp-*</code> modules in <code>chenile-gen/jgen</code>. Emit a sample input for any blueprint with <code>jgen -g &lt;name&gt; -o input.json</code>.</div>

## <a id="engine-features"></a>Engine features <span class="version-anchor" aria-hidden="true">2.1.32</span>

{% include available-since.html version="2.1.32" %}

Blueprints are not just template trees — the JGen engine gives every blueprint composition, conditional generation and validation for free.

### Composable blueprints — a shared parent and extra dependencies
Every built-in blueprint accepts an optional `super_pom` (a `SuperPOM` with `groupId`, `artifactId`, `version` and `relativePath`, defaulting to `../pom.xml`) and an optional `dependencies` array (`POM_Dependencies`). The parent changes only in the **outermost** generated POM; child modules keep their generated parent. Omit them to keep defaults. Coordinate values support JGen `${…}` substitutions.

```json
{
  "blueprint": "chenile-service", "service": "orders", "serviceVersion": "1.0.0",
  "super_pom": { "groupId": "com.example", "artifactId": "application-parent", "version": "1.0.0" },
  "dependencies": [ { "groupId": "com.example", "artifactId": "shared-contracts", "version": "1.0.0" } ]
}
```

### Aggregated blueprints — one blueprint invokes others
An **aggregated** blueprint includes other registered blueprints through **empty marker folders** in its template tree (an empty `.gitkeep` is allowed; other contents are rejected):

{% raw %}
```text
%{{minimonolith role=server}}/
%{{minimonolith role=worker label="Background workers"}}/
%{{chenile-process-worker-set}}/              # expands per-definition worker modules
```
{% endraw %}

The first token is the exact registered blueprint name; the remaining `key=value` attributes (quote values with spaces or `=`) are handed to the enclosing blueprint's **`childBlueprintInputs`** callback (registered by its init hook), which computes the child's input map from the aggregate's current inputs. The child then runs its own defaults, validation, hooks and generation under the same JGen config. Repeated and nested invocations are supported. `chenile-ecosystem` and `chenile-process-management` are the built-in aggregates.

### Conditional templates and placeholders
- **Conditional folders** `%%key=value%%` include a subtree only when an input matches — e.g. `%%jpa=true%%`, `%%separateRegistry=true%%`. Everything inside is emitted (unwrapped) when the condition holds and skipped otherwise.
- **Path placeholders** in folder and file names are substituted: `__service__`, `__Service__`, `__application__`, `__workerModule__`, and the package segments `__com__` / `__company__` / `__org__`.
- **Dots in names:** every `_DoT_` in a file or folder name becomes a dot, so a template can carry dotfiles that Maven would leave out of the jar: `_DoT_gitignore` becomes `.gitignore`, `_DoT_github/workflows` becomes `.github/workflows`.
- **Mustache** renders file bodies against the (possibly hook-augmented) input map.

### Declarative input validation
Input fields declare a `type` (`STRING`, `BOOLEAN`, `FILE`, `DROPDOWN` + `validValues`, `RECORD_ARRAY` + `childFields`, `SuperPOM`, `POM_Dependencies`) and an optional `validation` rule — `JAVA_IDENTIFIER`, `JAVA_TYPE`, `JAVA_PACKAGE`, `PROJECT_NAME`, `VERSION`, `HTTP_URL`, `KAFKA_TOPIC`, `GITHUB_REPOSITORY`, or `PATTERN` with your own `pattern` and `patternMessage`. A `visibleWhen` map (e.g. `{"registryMode": "create"}`) gates a prompt's visibility in the CLI and portal **and** its server-side validation. JGen applies all of this uniformly across interactive, file and composed/child inputs **before** any hook runs. **Version gating** is part of the same pass: a blueprint's `sinceVersion` is checked against your configured `chenileVersion` before anything is generated.

Built-in blueprint fields that become Java package segments use `JAVA_IDENTIFIER`,
including service, batch, interceptor, query, monolith and generated-blueprint names.
Ecosystem child names follow the same rule. Workflow names retain their existing
transformations and `PROJECT_NAME` rule. Nested record fields are validated too;
unknown rule names are configuration errors.

<div class="callout"><div class="t">Also</div>
<code>jgen-portal</code> is a web UI for running blueprints with per-session workspaces. Each blueprint module (<code>bp-*</code>) holds its <code>blueprint.json</code>, an optional <code>Init…Blueprint</code> hook and its template folder.</div>
