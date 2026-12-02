---
permalink: /concepts/14-trajectories/
title: "Trajectories: experiment with alternate behaviour without branching your code"
short: "Trajectories"
order: 14
summary: "A trajectory is a named, per-request variant of the system, carried as one header. Any criterion can choose it: the caller, a tenant, a region, a slice of traffic. Services declare their own variants, configuration is layered per trajectory, every policy can see it, and outgoing calls carry it to the next service. No if-statements, and nothing to untangle when the experiment ends."
---

## Experiments without branches

Sooner or later you need the *same* system to behave differently for a slice of traffic: an A/B experiment, a canary,
a partner-specific tweak, a migration from an old implementation to a new one, a test double. The tempting fix is an
`if`:

```java
if ("t1".equals(trajectory)) { /* special case */ } else { /* normal */ }
```

That gets ugly fast, and it is worse to remove. Variant logic is ephemeral: you want it in for the experiment and gone
cleanly afterwards, not fossilised in branches across the codebase.

A **trajectory** is Chenile's answer. It is a named variant, carried by one request header,
**`x-chenile-trajectory-id`**. A trajectory is only a name. What it changes is declared separately, by each service and
each configuration that has something to vary, so you can try a different implementation, a different value or a
different policy for a slice of traffic, compare the results, and then either promote the variant or delete it. The
default code never changes.

The [How it works tab](/how-it-works/trajectories/) follows one request down a trajectory, across two deployables.

## Any criterion can choose the trajectory

Because the trajectory is just a header, whatever decides it is up to you:

- **The caller** sets it: a test harness, a canary router, a gateway rule, an experiment-assignment service.
- **A tenant** is mapped to its own trajectory, so `acme` always runs `pricing-v2` while it evaluates the new pricing.
- **A region, a user group or a percentage of traffic** is mapped the same way.

The mapping is a pre-processor: an interceptor listed in `chenile.pre.processors`, which runs after the request's
headers are copied into its context and before the service is chosen. It looks at whatever it needs (the tenant
header, a region, the user) and sets the trajectory on the exchange and in the request context. From there on,
the request behaves exactly as if the caller had sent the header. Chenile ships one such mapper,
`RegionToTrajectoryConverter`: register it with `chenile.pre.processors=regionToTrajectoryConverter` and a request's
region (`x-chenile-region-id`) becomes its trajectory unless it already has one.

## Where a trajectory takes effect

A trajectory is not one feature in one place. It rides the request, so every part of Chenile that reads the request
context can vary by it.

### Services bring their own variants

A service that wants a variant declares it next to itself, usually in its own module, with
**`@ConditionalOnTrajectory`**:

```java
@Bean
@ConditionalOnTrajectory(id = "t1", service = "s1Service")
public S1Service s1T1Service() {
    return new S1T1ServiceImpl();   // its own logic, its own message bundle (error 1235)
}
```

Same URL, same contract, same policies. For a request on trajectory `t1`, the `ConstructServiceReference` step of the
pipeline hands the call to `s1T1Service` instead of the default bean; every other request still gets the default.
Even the message bundle can differ, so error `1234 "not valid"` becomes `1235 "is illegal"` on `t1`. A trajectory can
also replace a service's **health checker** (`@ConditionalHealthCheckOnTrajectory`), and trajectories can be written as
JSON files instead of annotations (`chenile.trajectory.json.package`).

Because each service declares its own variants, a team can ship a variant of its service without touching anyone
else's, and a module holding nothing but variants can be added for the experiment and removed after it.

The order in which the implementation is chosen is fixed: **mock** mode first, then a **trajectory** override, then
the service's own [`ServiceSelector`](/developer/runtime-internals/#choosing-the-implementation-per-request), then the
default bean. A trajectory is an external, header-driven experiment; a selector is the service's own routing rule; when
both apply, the trajectory wins. Both are instances of a wider idea, [polymorphism by
configuration](/concepts/16-polymorphism/).

```gherkin
When I construct a REST request with header "x-chenile-trajectory-id" and value "t1"
And  I POST a REST request to URL "/s1/op1" with payload "{}"
Then the REST response key "id" is "S1T1ServiceImpl"
```

### Configuration is layered by trajectory

[cconfig](/concepts/08-configuration-management/) reads the trajectory from the request context and layers it over
the base and the tenant. For a module such as `pricing`, the files are applied lowest to highest:

```text
<base>/pricing.json
<base>/<tenant>/pricing.json
<base>/<trajectory>/pricing.json
<base>/<tenant>/<trajectory>/pricing.json
```

JSON objects are deep-merged and later layers win, so a trajectory file needs to hold only the values it changes. The
database-backed store keeps a trajectory id on each value in the same way. An experiment can therefore change a limit,
a rate, a feature flag or an endpoint for its slice of traffic, with no code at all, while the shared configuration
stays clean.

### Every policy can see it

Policies are interceptors, and the trajectory is a header in the request context, so any policy can act on it:

- **Measure the experiment.** Tag logs, traces and metrics with the trajectory, so the variant can be compared with
  the main path. This is what turns a trajectory into an experiment rather than a switch.
- **Vary the policy itself.** Stricter validation, a different rate or a different audit level for the trajectory
  under test.

### Workflows can follow it

Finito's resolver finds transition actions, automatic-state computations and post-save hooks by name. Give it
`chenile-trajectory-id` as an extra prefix key and, under trajectory `t1`, it tries a `t1`-prefixed bean first: the
`approve` transition runs its normal action on the main path and a `t1` variant on the trajectory. The states XML does
not change. This is opt-in, set where the workflow's resolver is configured.

### It travels to the next service

Outgoing calls through Chenile proxies carry the request's `x-` headers, so the next deployable sees the same
trajectory and applies its own overrides, if it has any. Process-management work messages carry `x-` headers
too. A service that knows nothing about the trajectory simply takes its main path: a trajectory
can span a whole call tree without every service having to care.

## Using trajectories well

- **Check trajectory ids at the edge.** An unknown or misspelt trajectory falls through to the main path silently, so
  validate the header (or map it) in a pre-processor and reject ids that are not in use.
- **Tag what you measure.** A trajectory nobody can observe is not an experiment.
- **Keep variants in their own modules.** Promoting a variant means making it the default; ending an experiment means
  deleting a module and a configuration folder.
- **Test every trajectory you run.** A Cucumber scenario per trajectory, as above, proves each path still works.

## See it switch

Pick a trajectory, or press Play. Watch which implementation, workflow action and configuration value Chenile
resolves, and note that overrides are selective:

<div class="jsx" data-jsx="trajectory"></div>

<div class="callout"><div class="t">Where to look</div>
<code>@ConditionalOnTrajectory</code>, trajectory JSON (<code>ChenileTrajectoryInitializer</code>) and
<code>ConstructServiceReference</code> in <code>chenile-core</code>; the header in <code>HeaderUtils</code>; layered
resources in <code>cconfig</code>; context prefixes in <code>STMTransitionActionResolver</code>; header forwarding in
<code>chenile-proxies</code>. Working example: the <code>s1</code> and <code>s1-t1-service</code> modules in
<code>chenile-samples</code>. Reference: the <a href="/developer/trajectories/">trajectories guide</a>.</div>
