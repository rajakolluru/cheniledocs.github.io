# How it works schematics

Generators for the animated schematics on the How it works pages (`pages/how-to/*.html`). Each script writes one
include, `_includes/<name>-schematic.html`, which a page embeds with `{% include <name>-schematic.html %}`.

| Script | Include | Prefix | Toggles |
|---|---|---|---|
| `definition.py` | `definition-schematic.html` | `df` | where the definition lives |
| `policies.py` | `policies-schematic.html` | `pl` | |
| `testing.py` | `testing-schematic.html` | `ts` | |
| `workflow.py` | `workflow-schematic.html` | `wf` | `run`, `tenant` |
| `process.py` | `process-schematic.html` | `pr` | `run`, `client` |
| `query.py` | `query-schematic.html` | `qy` | `run`, `tenant` |
| `trajectory.py` | `trajectory-schematic.html` | `tj` | `src` |
| `outbox.py` | `outbox-schematic.html` | `ob` | `run` |
| `pipeline.py` | `pipeline-schematic.html` | `pp` | `run`, `entry` |
| `configuration.py` | `configuration-schematic.html` | `cf` | `who`, `cache` |
| `multitenancy.py` | `multitenancy-schematic.html` | `mt` | `tenant`, `path` |
| `messaging.py` | `messaging-schematic.html` | `ms` | `route`, `run` |
| `mcp.py` | `mcp-schematic.html` | `mc` | `tool`, `run` |
| `persistence.py` | `persistence-schematic.html` | `ps` | `id`, `run` |
| `jgen.py` | `jgen-schematic.html` | `jg` | `bp`, `inp` |
| `operations.py` | `operations-schematic.html` | `op` | `show`, `health` |
| `jextensions.py` | jgen.chenile.org `_includes/extensions-schematic.html` | `jx` | `ext`, `run` |

The transports, proxies and polymorphism schematics were hand-written and have no generator.

`jextensions.py` writes into the JGen site (`../jgen-welcome-page`, or `JGEN_SITE`); to preview it, copy the include
into this repo's `_includes/` and run `preview.py extensions jx ext`.

`mkpage.py` writes a starting `pages/how-to/<topic>.html` (hero, schematic, three cards, links); edit the page after.

Two traps: a toggle key must not be `mode` (the view switch already uses `<prefix>-mode`), and a schematic that shows
`{{…}}` text (Mustache templates, for example) must wrap its body in `{% raw %}` as `jgen.py` does, or Liquid eats it.

## Regenerate one schematic

```sh
python3 scripts/hiw/query.py                    # rewrites _includes/query-schematic.html
python3 scripts/hiw/preview.py query qy run     # steps through every scenario, reports script errors
```

Regenerate only the schematic you changed: an include may have been edited by hand since its script last ran.
`preview.py` needs Playwright and a Chrome (`CHROME=/path/to/chrome`); screenshots go to `/tmp/hiw-preview/`.

## How a generator is written

`engine.py` holds the shared CSS, the controls and the animation. A generator supplies:

- `P`, a short prefix for every id and CSS class, unique per page.
- An SVG body, using `box(P, id, x, y, w, h, cls, title, sub, sub_id, mono)` for boxes (`cls` is `src`, `bx`, `acc`,
  `svc`, `pub` or `alt`) and `cn` / `cn dash` lines and paths with `marker-end="url(#{P}ar)"`.
- Toggles, `[(key, label, [(value, text), ...])]`; the current values are in `S`.
- JavaScript defining `labels()` (resets labels for the current toggles) and `build()`, which returns the steps:
  `{t, f:[ids to highlight], seg:[SVG paths the dot travels], hh, h:[[key, value, cls, note]], ph, p, d, back, bad}`.
  `hh`/`h` fill the middle panel, `ph`/`p` the code panel, `d` the explanation. A step can carry its own state
  changes (`enter`, `ui`) when the generator patches `show()` to replay them.

Keep every claim in a step checked against the code: the schematics are documentation. Before committing, check the
page in a browser with a `<!DOCTYPE html>` page (quirks mode breaks table colours), every scenario stepped through,
and no text overflowing its box.
