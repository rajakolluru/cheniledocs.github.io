---
layout: doc
docs_section: developer
title: "Add a request policy"
description: "Attach a reusable interceptor to a Chenile operation and verify rejection and successful requests."
permalink: /tutorials/adding-a-policy/
---

# Add a request policy

<span class="version-label">Tested with Chenile 2.1.36</span> · Intermediate · Java 25 and Maven

You will require `x-request-source` on one Chenile operation. The request fails before service invocation when the header is absent or blank; accepted calls still run the sample's existing response interceptor and trajectory selection.

This is a request validation policy. A source label supplied by the client is useful metadata, but it does not establish identity or tenant membership. Keep authentication and authorization in their own policies.

## Start from the released sample

Use a fresh checkout for this tutorial. The tag keeps the source and its Maven parent on the same published release. No broker or external database is needed; tests start Spring and exercise HTTP through MockMvc.

```bash
git clone --branch 2.1.36 --depth 1 https://github.com/rajakolluru/chenile-samples.git chenile-tutorial
cd chenile-tutorial
```

Work through the changes below, or apply the [complete tutorial patch]({{ '/assets/tutorials/policy.patch' | relative_url }}) to this unmodified checkout:

```bash
curl -fsSL https://chenile.org/assets/tutorials/policy.patch -o /tmp/chenile-policy.patch
git apply --check /tmp/chenile-policy.patch
git apply /tmp/chenile-policy.patch
mvn -f foo-interceptor/pom.xml test
```

All paths below are relative to the checkout root. The patch and manual edits are two ways to make the same change; choose one.

## Inspect the operation and pipeline

The `foo-interceptor` sample already has a `GET /test` operation, a normal Java service, a `FooInterceptor` and an operation annotation. Its test application lives under `src/test/java/org/chenile/foo/test`; this lets the library's policy run in a real Chenile HTTP pipeline without packaging a separate server.

`TestController` extends `ControllerSupport` and delegates using `process("example", request)`. Keep this dispatch unchanged. The service implementation continues to know only its business contract.

## Implement the precondition

Create `foo-interceptor/src/main/java/org/chenile/foo/interceptor/RequestSourcePolicy.java`:

```java
package org.chenile.foo.interceptor;

import org.chenile.base.exception.BadRequestException;
import org.chenile.core.context.ChenileExchange;
import org.chenile.core.interceptors.BaseChenileInterceptor;

public class RequestSourcePolicy extends BaseChenileInterceptor {
    @Override
    protected void doPreProcessing(ChenileExchange exchange) {
        Object source = exchange.getHeader("x-request-source");
        if (source == null || source.toString().isBlank()) {
            throw new BadRequestException("SOURCE_REQUIRED", "x-request-source is required");
        }
    }
}

```

`BaseChenileInterceptor` calls this hook before continuing down the chain. Throwing `BadRequestException` stops the call and produces the standard error envelope with HTTP `400` and sub-error `SOURCE_REQUIRED`. Override the hook rather than `execute`, so the base class continues the pipeline for accepted requests.

## Register the policy as a bean

In `src/main/java/org/chenile/configuration/foo/FooConfiguration.java`, add the import and bean, leaving the existing `fooInterceptor` bean in place:

```java
import org.chenile.foo.interceptor.RequestSourcePolicy;
```

```java
@Bean
public RequestSourcePolicy requestSourcePolicy() {
    return new RequestSourcePolicy();
}
```

Chenile configuration uses explicit `@Configuration` and `@Bean` declarations. The bean name is the policy identifier used in the operation metadata.

## Attach it to the operation

In `src/test/java/org/chenile/foo/test/service/TestController.java`, replace the existing interceptor annotation with:

```java
@GetMapping("/test")
@InterceptedBy({"requestSourcePolicy", "fooInterceptor"})
@Foo(message = "some_message")
ResponseEntity<GenericResponse<Map<String, Object>>> example(HttpServletRequest request) {
    return process("example", request);
}
```

The request source policy runs before the existing Foo policy. Successful calls still get `payload.foo = "some_message"` from Foo's post-processing hook. The service remains free of header validation.

This attachment is operation-specific. For a deployable-wide policy, register the bean in the deployable and use the appropriate pre-processor configuration; do not assume annotating one operation protects all services or entry points.

## Test the rejection and accepted path

In `src/test/java/org/chenile/foo/test/TestFoo.java`, add `.header("x-request-source", "tutorial")` to each existing `.get("/test")` request. Keep the health-check requests unchanged: they are different operations and do not have this policy.

Append these methods inside `TestFoo`:

```java
@Test public void missingSourceIsRejected() throws Exception {
    mvc.perform(MockMvcRequestBuilders.get("/test"))
        .andExpect(status().isBadRequest())
        .andExpect(jsonPath("$.subErrorCode").value("SOURCE_REQUIRED"));
}

@Test public void blankSourceIsRejected() throws Exception {
    mvc.perform(MockMvcRequestBuilders.get("/test").header("x-request-source", " "))
        .andExpect(status().isBadRequest());
}
```

The existing tests check the accepted request, its response decoration and trajectory-specific service implementation. Together with the two rejections, they show that the new policy rejects invalid input while preserving normal dispatch.

## Run and extend

```bash
mvn -f foo-interceptor/pom.xml test
```

All eight tests should pass. If invalid requests succeed, check the bean name in `@InterceptedBy` and make sure the controller calls `process`. If accepted calls fail, inspect the header passed by the test and avoid reading it directly from a servlet object in the policy; the exchange is the transport-neutral boundary.

For a production policy, define its error code and localization convention, apply it to every required operation, and add the corresponding behavior scenarios to your application's Cucumber suite. If it performs post-processing, handle a downstream exception before assuming a successful response exists. Continue with [policy concepts]({{ '/how-it-works/policies/' | relative_url }}) and the [request pipeline]({{ '/developer/runtime-internals/' | relative_url }}).
