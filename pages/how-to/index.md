---
layout: doc
docs_section: developer
title: Tutorials
description: Hands-on Chenile tutorials, from a first service to workflow transitions, tenant-aware queries, policies and durable process deployments.
permalink: /tutorials/
---

# Tutorials

Start-to-finish walkthroughs you follow at the keyboard. Each ends with something running; the [topics]({{ '/topics/' | relative_url }}) explain how and why it works, and the [developer guides]({{ '/developer-docs/' | relative_url }}) are the reference.

| Tutorial | You build | Topic |
| --- | --- | --- |
| [Get started]({{ '/get-started/' | relative_url }}) | A Chenile service generated with jgen, built and called | [Definition vs. implementation]({{ '/topics/' | relative_url }}#definition) |
| [Add a workflow transition]({{ '/tutorials/workflow/' | relative_url }}) | A reopen event, a typed action, persistence checks and a rejected-transition test | [Workflows]({{ '/how-it-works/workflows/' | relative_url }}) |
| [Route a query by tenant]({{ '/tutorials/tenant-aware-query/' | relative_url }}) | Two tenant databases behind the same query, with isolation and unknown-tenant checks | [Queries]({{ '/how-it-works/query/' | relative_url }}) |
| [Add a request policy]({{ '/tutorials/adding-a-policy/' | relative_url }}) | A reusable interceptor, operation attachment and rejection tests | [Policies]({{ '/how-it-works/policies/' | relative_url }}) |
| [Process deployment, end to end (p1)]({{ '/tutorials/process-deployment/' | relative_url }}) | A durable splitter/aggregator deployment: a server and workers over Kafka, generated with JGen | [Process management]({{ '/topics/' | relative_url }}#process) |

The three intermediate tutorials are tested against **Chenile 2.1.36** with Java 25. They start from the matching samples tag and include downloadable patches. Follow Get started first if Chenile is new to you.
