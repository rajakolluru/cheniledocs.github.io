---
layout: doc
docs_section: developer
title: "Add a workflow transition"
description: "Extend a persisted Vehicle workflow with a reopen event, a typed action, and HTTP regression tests."
permalink: /tutorials/workflow/
---

# Add a workflow transition

<span class="version-label">Tested with Chenile 2.1.36</span> · Intermediate · Java 25 and Maven

You will extend the Vehicle workflow with a `reopen` event. The finished flow is `OPENED → ASSIGNED → RESOLVED → CLOSED → OPENED`. You will verify the new state survives a GET and that an event in the wrong state fails.

Before starting, be comfortable with the [first service tutorial]({{ '/get-started/' | relative_url }}) and the [workflow overview]({{ '/how-it-works/workflows/' | relative_url }}).

## Start from the released sample

Use a fresh checkout for this tutorial. The tag keeps the source and its Maven parent on the same published release. No broker or external database is needed; tests start Spring and exercise HTTP through MockMvc.

```bash
git clone --branch 2.1.36 --depth 1 https://github.com/rajakolluru/chenile-samples.git chenile-tutorial
cd chenile-tutorial
```

Work through the changes below, or apply the [complete tutorial patch]({{ '/assets/tutorials/workflow.patch' | relative_url }}) to this unmodified checkout:

```bash
curl -fsSL https://chenile.org/assets/tutorials/workflow.patch -o /tmp/chenile-workflow.patch
git apply --check /tmp/chenile-workflow.patch
git apply /tmp/chenile-workflow.patch
mvn -f how_to_extend_chenile_service/pom.xml -pl vehicle-service -am test
```

All paths below are relative to the checkout root. The patch and manual edits are two ways to make the same change; choose one.

## Trace the existing workflow

The base sample separates the entity and payloads in `vehicle-api` from actions, persistence and HTTP bindings in `vehicle-service`. Open these files before editing:

| File beneath `how_to_extend_chenile_service/` | Role |
| --- | --- |
| `vehicle-api/src/main/java/com/mycompany/myorg/vehicle/model/Vehicle.java` | JPA state entity, including assignee and comments |
| `vehicle-service/src/main/resources/com/mycompany/myorg/vehicle/vehicle-states.xml` | States and eligible events |
| `vehicle-service/src/main/java/com/mycompany/myorg/vehicle/configuration/VehicleConfiguration.java` | STM, entity store, payload resolver and action beans |
| `vehicle-service/src/test/resources/features/service.feature` | Create, assign, resolve, close, and rejected transition checks |

The XML defines a small DSL: `<status>` means a manual state and `<on-action>` names a transition. Its default transition action delegates to the resolver with prefix `vehicle`. Thus event `assign` finds Spring bean `vehicleAssign` and infers the body type from `AssignVehicleAction`'s generic payload parameter.

## Make reopen eligible from CLOSED

In `vehicle-states.xml`, replace the self-closing CLOSED state with:

```xml
<status id='CLOSED'>
    <on-action id='reopen' move-to='OPENED'/>
</status>
```

This changes eligibility only. A request to reopen an OPENED vehicle still has no matching transition. You do not need another controller route: the existing `PATCH /vehicle/{id}/{eventID}` binding dispatches the event through Chenile.

## Implement and register the action

Create `ReopenVehicleAction.java` alongside `AssignVehicleAction.java`:

```java
package com.mycompany.myorg.vehicle.service.cmds;

import com.mycompany.myorg.vehicle.model.Vehicle;
import org.chenile.stm.STMInternalTransitionInvoker;
import org.chenile.stm.State;
import org.chenile.stm.model.Transition;
import org.chenile.workflow.param.MinimalPayload;
import org.chenile.workflow.service.stmcmds.AbstractSTMTransitionAction;

public class ReopenVehicleAction extends AbstractSTMTransitionAction<Vehicle, MinimalPayload> {
    @Override
    public void transitionTo(Vehicle vehicle, MinimalPayload payload, State startState,
            String eventId, State endState, STMInternalTransitionInvoker<?> stm,
            Transition transition) throws Exception {
        vehicle.closeComment = null;
    }
}

```

The action clears the previous closing comment; STM performs the state change. `MinimalPayload` supplies the standard comment body. This example does not retain the reopen reason on the entity; add an application audit record if your domain requires it.

Import the action in `VehicleConfiguration` and register the conventionally named bean:

```java
import com.mycompany.myorg.vehicle.service.cmds.ReopenVehicleAction;
```

```java
@Bean
ReopenVehicleAction vehicleReopen() {
    return new ReopenVehicleAction();
}
```

The bean name, event id and resolver prefix must agree. The existing generic entry action handles persistence through the entity store. Keep repository writes out of the controller and do not set `currentState` inside your action.

## Exercise the transition through HTTP

Append these scenarios to the existing `service.feature`, after the scenario that rejects assigning a closed vehicle. The sample deliberately carries the created `${id}` across its scenarios, so run this feature as a whole.

```gherkin
Scenario: Reopen the closed vehicle
    When I PATCH a REST request to URL "/vehicle/${id}/reopen" with payload
    """
    {"comment": "Customer supplied more information"}
    """
    Then the http status code is 200
    And the REST response key "mutatedEntity.currentState.stateId" is "OPENED"

Scenario: Retrieve the reopened vehicle
    When I GET a REST request to URL "/vehicle/${id}"
    Then the http status code is 200
    And the REST response key "mutatedEntity.currentState.stateId" is "OPENED"

Scenario: Reopening an open vehicle is rejected
    When I PATCH a REST request to URL "/vehicle/${id}/reopen" with payload
    """
    {}
    """
    Then the http status code is 500
```

**Released-runtime detail:** Chenile 2.1.36 returns `500` with sub-error `WF-6002` for an ineligible workflow event. The tagged sample expects `422` for its earlier assign-after-close check; change that assertion to `500` too. The downloadable patch includes this correction. Treat this as a version-specific response contract when designing clients.

## Build and inspect the result

From the checkout root:

```bash
mvn -f how_to_extend_chenile_service/pom.xml -pl vehicle-service -am test
```

All nine scenarios should pass, including the original persistence assertion and three new checks. The `-am` option builds `vehicle-api` before the service; the extension modules are outside this tutorial. If the bean is not selected, check `vehicleReopen` and the resolver prefix. If the body is not typed, check the action's generic payload parameter.

## Continue the design

Add `reopen` permissions before exposing this event to real users. Consider whether reopening should clear an assignee, reset an SLA, or create a task; those are domain choices for actions and entry hooks. The [workflow internals]({{ '/developer/workflow-internals/' | relative_url }}) explain the invocation sequence, and the [STM extension guide]({{ '/developer/stm-workflow-extension/' | relative_url }}) covers new payloads and extension points.
