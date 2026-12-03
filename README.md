# Chenile website (redesign)

A modern, GitHub Pages–ready Jekyll site for the Chenile framework. It reframes the
project around one narrative arc that the website and the YouTube series share:

1. **Why microservices** — and the hidden tax of duplicated plumbing.
2. **Separate service definition from implementation** — `api` vs `service` modules (DIP).
3. **Service policies** — horizontal concerns as single-responsibility interceptors.
4. **Where policies live** — the API gateway *and* the last mile.
5. **How Chenile helps** — one interceptor abstraction for both, placement by config.

## Structure

```
chenile-site/
├── _config.yml            # Jekyll + GitHub Pages config
├── Gemfile                # github-pages gem
├── index.html             # redesigned landing page (hero, stats, story, repos, reviews, CTA)
├── _layouts/              # default, home, page, concept, episode
├── _includes/             # head, nav, footer
├── _data/
│   ├── stats.yml          # PLACEHOLDER stat figures
│   ├── reviews.yml        # PLACEHOLDER testimonials
│   ├── repos.yml          # the 11 framework repositories
│   ├── ecosystem_repos.yml  # every other public repo (tools, plugin, samples, sites)
│   └── nav.yml            # top navigation
├── _episodes/             # 8 YouTube episode scripts (collection → /video-series/...)
├── pages/
│   ├── concepts/          # concept chapters + index (published at /concepts/...)
│   ├── how-to/            # walkthroughs, quickstart + tutorials (explicit public URLs)
│   ├── developer/         # developer guides, index + topic indexes
│   ├── release-notes/     # versioned release notes
│   └── ...                # architecture, repositories and other site pages
└── assets/                # css, js, images (Chenile logo reused)
```

## Branding

- **Logo:** the woven amber mark is extracted to `assets/img/chenile-mark.png` (transparent, works on light and dark). The full logo-on-black is `chenile-logo-full.png` (used as the social/OG image).
- **Wordmark:** the nav/footer "CHENILE" lettering is lifted directly from the logo (font **Days**, turbologo.com) as `chenile-wordmark-dark.png` (light backgrounds) and `chenile-wordmark-white.png` (dark). This keeps the exact Days lettering without shipping the font. If you'd rather use live text, install the Days webfont into `assets/fonts/`, uncomment the `@font-face` in `main.css`, and remove `[hidden]` from the fallback `.brand-word` span in `_includes/nav.html`.
- **Colors:** amber `#f89038` / ember `#e0801e` on true black `#0d0d0d`, all driven by CSS variables in `main.css`.
- **Favicons:** full set generated from the mark — `favicon.ico` (16/32/48), `favicon-16x16.png`, `favicon-32x32.png`, `favicon-48x48.png`, `apple-touch-icon.png` (180), `android-chrome-192x192.png`, `android-chrome-512x512.png`, `maskable-512x512.png`, plus `site.webmanifest`. All wired in `_includes/head.html`.

## Placeholders to replace before publishing

- `_data/stats.yml` — sample figures marked `# PLACEHOLDER`.
- `_data/reviews.yml` — sample testimonials; swap in real, attributable quotes.
- Any `Placeholder <Company>` values in reviews.

The footer and the reviews/stats sections already carry a visible note that these are illustrative.

## Run locally

```bash
cd chenile-site
bundle install
bundle exec jekyll serve
# open http://127.0.0.1:4000
```

## Deploy on GitHub Pages

- **Project site** (`https://<user>.github.io/chenile-site`): set `baseurl: "/chenile-site"` in `_config.yml`.
- **User/org site or custom domain**: leave `baseurl: ""` and add a `CNAME` file.

Content is derived from the existing `cheniledocs.github.io` documentation and the
Chenile modules overview. The full docs remain linked from the nav and footer.

## Release versions

`_config.yml` separates published installation guidance (`stable_version`) from
unreleased framework work (`development_version`). Keep feature-introduction
versions fixed in historical notes. Update development explicitly after a release;
it must never drive a latest-release badge.

```sh
bash scripts/update-version.sh          # refresh stable from Maven Central
bash scripts/update-version.sh 2.1.36   # select a published stable version explicitly
bash scripts/update-version.sh --check  # verify all framework root POMs are published
python3 -m unittest discover -s scripts -p 'test_*.py'
```

The updater validates the release before changing the config, can correct a
mistakenly higher stable version downward, and preserves development_version.
CI checks publication on pushes and pull requests. Publication requires the parent
and all ten framework repository root POMs; a parent-only deployment cannot advance
installation guidance. The daily updater commits only
`_config.yml` and explicitly requests a classic GitHub Pages rebuild after its bot
push. Network or metadata failures fail the job and leave the config unchanged.

## Topic navigation

`_data/topics.yml` maps each topic to its walkthrough, concept chapters and developer
guides. The shared topic tabs appear on all mapped pages and highlight the current
section. A single developer guide is linked directly; topics with several guides
use `/developer/topics/<id>/`. Each index is a small page under
`pages/developer/topics/` with `layout: topic-docs` and `topic_id`; the shared layout
reads guide titles and descriptions from the existing pages. Add an index page when
a topic gains its second guide. Guide pages also list the other guides in their topic.

## Page source organization

Keep concept chapters under `pages/concepts`, walkthroughs and tutorials under
`pages/how-to`, and reference guides under `pages/developer`. Each section's
landing page is `index.md` or `index.html` inside its folder. Every moved page
keeps its existing explicit `permalink`, so published links and redirects are stable.
Concept chapters use the `concept` layout through a path default in `_config.yml`;
`_includes/story.html` selects those pages from `site.pages` for the story, its
table of contents and previous/next navigation. Video episodes remain a collection
in `_episodes`.


## Reading tools and tutorial maintenance

Search is generated from titled pages and episodes into `/search.json` (source
`zzz-search.json`: the name must sort after every page, because Jekyll renders pages by
file name and an index rendered earlier would read raw Liquid from later pages). It runs
locally in the browser, uses no search service, and supports shareable `/search/?q=`
links. Add a title and a useful summary or description to make a page discoverable.
`assets/js/docs.js` adds page contents, heading permalinks and code copy buttons to
shared content layouts. Preserve existing heading IDs when changing titles;
version-only hidden spans retain old anchors where labels used to be in headings.

Use `{% include available-since.html version="2.1.36" %}` for a feature's introduction.
The include says **Available since** for published versions and **Requires … ·
unreleased** for versions above `stable_version`. Keep the introduction version
fixed; do not replace it with the moving stable release. A tutorial's **Tested with**
label describes its validated baseline, rather than when every API was introduced.

Intermediate tutorials live under `pages/how-to`, with explicit `/tutorials/`
permalinks. Their patches in `assets/tutorials` apply to a clean `chenile-samples`
`2.1.36` checkout. When updating a tutorial, reapply its patch to the documented
baseline and run its Maven command. Link it from the tutorial index, developer
index and relevant how-it-works page. Keep expected HTTP failures aligned with
the documented runtime version, including version-specific limitations.
