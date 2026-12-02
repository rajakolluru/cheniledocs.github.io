---
permalink: /concepts/15-blueprints/
title: "Blueprints: author your own generator"
short: "Writing blueprints"
order: 15
summary: "A jgen blueprint is a small plugin — a JSON contract, an optional Java hook, and a template tree. Learn its anatomy and scaffold a brand-new blueprint with the jgen-blueprint blueprint (yes, really)."
---

## Blueprints are the unit of reuse

[jgen](/concepts/12-jgen/) generates projects from **blueprints**, and the blueprints are not magic — each is a tiny, self-describing plugin you can read, copy and write yourself. Encoding a team's conventions as a blueprint means every new service, query or interceptor starts *correct*: right structure, right dependencies, tests and diagrams already in place.

This chapter is about why blueprints are worth writing and what they are made of; the reference has the details.

## Anatomy of a blueprint

Every blueprint lives in a `bp-<name>` Maven module with three parts:

<div class="jsx-flow2" style="display:flex;gap:10px;flex-wrap:wrap;align-items:stretch;margin:1.4em 0">
  <div class="card" style="flex:1 1 200px"><div class="ic">📄</div><h3>1 · <code>blueprint.json</code></h3><p>The declarative contract: name, description, the input fields to prompt for, the template folder, and an optional init hook. Lives at <code>src/main/resources/META-INF/blueprint.json</code>.</p></div>
  <div class="card" style="flex:1 1 200px"><div class="ic">🧠</div><h3>2 · Init hook <span style="color:var(--muted);font-weight:600">(optional)</span></h3><p>A Java class implementing <code>InitHook</code> that computes extra template variables — capitalized names, or data parsed from an input file.</p></div>
  <div class="card" style="flex:1 1 200px"><div class="ic">🌳</div><h3>3 · Template tree</h3><p>A real directory of Mustache templates. Placeholder names in files <em>and</em> folders get substituted; conditional folders/sections switch modules on and off.</p></div>
</div>

jgen discovers blueprints by scanning the classpath for every `META-INF/blueprint.json`, so dropping a `bp-*` jar on the classpath registers a new blueprint automatically.

## Writing one

The fastest start is the recursive **`jgen-blueprint`** blueprint: it scaffolds a complete `bp-*` module with a
contract, a hook and a starter template tree. You then declare your inputs, build the template tree, optionally
enrich the variables in the hook, and put the jar on jgen's classpath, where it appears in the menu like a built-in.
The contract fields, the hook API and the template rules are in the
[blueprint reference](/developer/jgen-blueprints/#authoring-a-blueprint).

## Why author blueprints

<div class="split" style="margin-top:1.4em">
  <div class="panel good">
    <h3>✅ Payoff</h3>
    <ul>
      <li>Encode <em>your</em> conventions once; every new module inherits them</li>
      <li>New services start with tests, diagrams and the right dependencies</li>
      <li>Onboarding shrinks — "run jgen, pick the blueprint"</li>
      <li>Blueprints are versioned and shared like any other artifact</li>
    </ul>
  </div>
  <div class="panel">
    <h3>🧰 The built-ins to learn from</h3>
    <ul>
      <li><code>bp-service</code> — the minimal pattern (capitalize a name)</li>
      <li><code>bp-mybatisQuery</code> — a query module contract</li>
      <li><code>bp-wfcustom</code> — parses an XML file in its hook</li>
      <li><code>bp-jgen-blueprint</code> — a blueprint that writes blueprints</li>
    </ul>
  </div>
</div>
