---
layout: doc
docs_section: release-notes
title: Release notes
description: Per-version notes across recent Chenile releases. The 11 repositories move together under chenile-parent on one version.
permalink: /release-notes/
---

# Release notes

Chenile's repositories are versioned together under `chenile-parent`. The latest published release is **v{{ site.stable_version }}**; use it for applications that resolve dependencies from Maven Central. The working development version is **v{{ site.development_version }}**, which is unreleased.

## By version

- [**2.1.38**]({{ '/release-notes/2.1.38/' | relative_url }}) — *(in development)* next working version; no release tag or deployment.
- [**2.1.37**]({{ '/release-notes/2.1.37/' | relative_url }}) — *(prepared; publication staged)* shared polymorphic contracts across runtime, MCP, OpenAPI and registry; query security fixes, tenant enforcement, cconfig precedence, stable audit fields and successful-only process chaining.
- [**2.1.36**]({{ '/release-notes/2.1.36/' | relative_url }}) — *(published to Maven Central)* one event model: everything but HTTP is a Chenile event, with the new chenile-trigger, rebuilt schedules (chenile-scheduler, chenile-scheduler-db) and file watch firing events, and MQTT topics bound to events; MCP tool calls go through `ChenileEntryPoint` with the caller's headers; process management moves to schedules and polls every tenant's outbox; JGen and stm-cli move to their own release cadence (JGen 2.5.1, stm-cli 1.0.0).
- [**2.1.35**]({{ '/release-notes/2.1.35/' | relative_url }}) — *(tagged October 27; JGen released October 31)* per-request service selection (`serviceSelector`), typed process work listeners, interceptor names checked at startup, a Quartz cron builder in the process console, and for JGen one validator for blueprint inputs, generation records and `jgen -r`, blueprints from GitHub, and Homebrew/JBang installs.
- [**2.1.29–2.1.34 complete history**]({{ '/release-notes/2.1.29-to-2.1.34/' | relative_url }}) — consolidated feature and upgrade notes across the release train.
- [**2.1.34**]({{ '/release-notes/2.1.34/' | relative_url }}) — *(tagged; parent published; dependent bundles validated)* the `chenile-process-worker-set` blueprint, a shared concrete worker service, Kafka retry and dead-lettering for worker failures, and header-scoped queue publication.
- [**2.1.33**]({{ '/release-notes/2.1.33/' | relative_url }}) — *(built and tested; publication pending)* shared outbox and split crontab dependency management, server/worker process blueprints, composable generation and declarative input validation.

- [**2.1.31**]({{ '/release-notes/2.1.31/' | relative_url }}) — *(release prepared; parent published, dependent artifacts pending)* transport-neutral services, service-registry controls, durable process commands, trigger history, the React management dashboard, and multi-level JGen process blueprints.
- [**2.1.30**]({{ '/release-notes/2.1.30/' | relative_url }}) — numeric JPA id support; release-train alignment.
- [**2.1.29**]({{ '/release-notes/2.1.29/' | relative_url }}) — release alignment across the 11 repositories and documentation refresh.

For the complete, authoritative history — every tag and its diff, including 2.1.17–2.1.28 — see the GitHub releases:

- [chenile-core releases](https://github.com/ajapros/chenile-core/releases)
- [all Chenile repositories](https://github.com/ajapros)

<div class="callout"><div class="t">How the version is maintained</div>
Installation guidance and the latest-release badge use <code>stable_version</code> in <code>_config.yml</code>. A scheduled job refreshes only that value from Maven Central and can correct an erroneously higher value. <code>development_version</code> is maintained separately for unreleased work. CI verifies that the parent and all ten framework repository root POMs are published; a development bump never changes the advertised stable release.</div>
