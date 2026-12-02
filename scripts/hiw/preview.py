"""Step through every scenario of one How it works schematic in headless Chrome and report errors.

usage: python3 scripts/hiw/preview.py <name> <prefix> <toggle>
  e.g. python3 scripts/hiw/preview.py outbox ob run
Reads _includes/<name>-schematic.html; writes screenshots to /tmp/hiw-preview/.
Needs: pip install playwright, a Chrome/Chromium (CHROME env var, default /usr/bin/google-chrome), node for the syntax check.
"""
import os, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
name, P, toggle = sys.argv[1], sys.argv[2], sys.argv[3]
out = '/tmp/hiw-preview'; os.makedirs(out, exist_ok=True)
s = open(os.path.join(HERE, '..', '..', '_includes', f'{name}-schematic.html')).read().split('{% endcomment %}', 1)[1]
page = os.path.join(out, f'{name}.html')
open(page, 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>:root{--font:sans-serif;--display:sans-serif;--mono:monospace}body{background:#0d0d0d;color:#ececec;margin:0;padding:24px}</style></head><body>' + s + '</body></html>')
js = s[s.index('<script>') + 8:s.index('</script>')]; open(os.path.join(out, 'check.js'), 'w').write(js)
r = subprocess.run(['node', '--check', os.path.join(out, 'check.js')], capture_output=True, text=True)
print('node check:', r.returncode, r.stderr[:300])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1400, 'height': 1150}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + page); pg.wait_for_timeout(400)
    pg.click(f'#{P}-mode button[data-v=step]'); pg.wait_for_timeout(200)
    for o in pg.eval_on_selector_all(f'#{P}-{toggle} button', 'els=>els.map(e=>e.dataset.v)'):
        pg.click(f'#{P}-{toggle} button[data-v="{o}"]'); pg.wait_for_timeout(2500)
        n = len(pg.query_selector_all(f'#{P}-dots button'))
        for k in range(n):  # jump with the step dots: Next clicks can be dropped during long travel
            pg.click(f'#{P}-dots button:nth-child({k + 1})'); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(out, f'{name}-{o}.png'))
        print(o, n, 'steps | last:', pg.inner_text(f'#{P}-t'))
    print('errors', errs)
    b.close()
