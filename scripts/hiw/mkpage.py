"""Writes pages/how-to/<name>.html for a How it works schematic. Used once per page; pages are hand-edited after."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
def page(name, topic, permalink, title, summary, kicker, h1, lead, cards, links):
    c = ''.join(f'''      <div class="card">
        <h3>{t}</h3>
        <p>{p}</p>
      </div>
''' for t, p in cards)
    l = '\n      &nbsp; '.join(f'<a class="btn btn-ghost" href="{{{{ \'{u}\' | relative_url }}}}">{t}</a>' for t, u in links)
    html = f'''---
layout: default
title: "How it works — {title}"
permalink: {permalink}
summary: "{summary}"
---
<div class="page-hero">
  <div class="narrow">
    {{% include topic-tabs.html %}}
    <div class="kicker">How it works · {kicker}</div>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
  </div>
</div>

<section class="bg-ink" style="padding-top:56px">
  <div class="wrap">
    {{% include {name}-schematic.html %}}
  </div>
</section>

<section>
  <div class="wrap">
    <div class="grid-3">
{c}    </div>
  </div>
</section>

<section class="bg-soft">
  <div class="wrap" style="text-align:center">
    <p style="margin:0">{l}
    </p>
  </div>
</section>
'''
    open(os.path.join(HERE, '..', '..', 'pages', 'how-to', f'{topic}.html'), 'w').write(html)
