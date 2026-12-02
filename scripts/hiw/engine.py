"""Builds a How it works schematic include: an SVG, toggles, step-by-step panels and the animation engine
used by the polymorphism schematic, parameterised by a CSS/ID prefix."""

CSS = r"""
.{P}{--{P}-panel:#151515;--{P}-line:#2c2c2c;--{P}-text:#ececec;--{P}-muted:#9b9b9b;--accent:#f89038;--a2:#ffab52;--ok:#4fd1c5;--bad:#ff6b6b}
.{P} .{P}-stage{background:var(--{P}-panel);border:1px solid var(--{P}-line);border-radius:14px;padding:16px}
.{P} svg{display:block;width:100%;height:auto}
@media (max-width:820px){.{P} .{P}-stage{overflow-x:auto}.{P} .{P}-stage svg{min-width:900px}}
.{P} svg text{fill:var(--{P}-text)}
.{P} .ttl{font-family:var(--display);font-size:15px;font-weight:600}
.{P} .sub{font-family:var(--font);font-size:13px;fill:var(--{P}-muted)!important}
.{P} .mono{font-family:var(--mono);font-size:12px;fill:var(--{P}-muted)!important}
.{P} .hot{fill:#e9c9a4!important}
.{P} .grp{font-family:var(--display);font-size:14px;fill:var(--accent)!important}
.{P} .bx{fill:#1b1b1b;stroke:#3a3a3a;stroke-width:1}
.{P} .src{fill:#121212;stroke:#333;stroke-width:1}
.{P} .acc{fill:rgba(248,144,56,.08);stroke:var(--accent);stroke-width:1.2}
.{P} .svc{fill:rgba(255,171,82,.12);stroke:var(--a2);stroke-width:1.2}
.{P} .pub{fill:rgba(79,209,197,.07);stroke:var(--ok);stroke-width:1.2}
.{P} .alt{fill:rgba(144,202,249,.08);stroke:#90caf9;stroke-width:1.2}
.{P} .cn{stroke:#5a5a5a;stroke-width:1.2;fill:none}
.{P} .cn.dash{stroke-dasharray:5 4}
.{P} .{P}-hit rect{stroke:var(--a2)!important;stroke-width:2.4!important}
.{P} .{P}-hit text.ln{fill:#ffcc99!important}
.{P} .{P}-controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:16px 0 12px}
.{P} button{font-family:var(--font);font-size:15px;background:#1b1b1b;color:var(--{P}-text);border:1px solid #3a3a3a;border-radius:8px;padding:7px 14px;cursor:pointer}
.{P} button:hover{border-color:var(--accent)}
.{P} button:disabled{opacity:.4;cursor:default}
.{P} .{P}-seg{display:inline-flex;border:1px solid #3a3a3a;border-radius:8px;overflow:hidden}
.{P} .{P}-seg button{border:none;border-radius:0}
.{P} .{P}-seg button.on{background:var(--accent);color:#0d0d0d}
.{P} .{P}-label{font-family:var(--mono);font-size:13px;color:var(--{P}-muted)}
.{P} .{P}-dots{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px;min-height:14px}
.{P} .{P}-dots button{width:26px;height:26px;padding:0;border-radius:50%;font-family:var(--mono);font-size:11px;line-height:24px;text-align:center;color:var(--{P}-muted)}
.{P} .{P}-dots button.done{background:rgba(248,144,56,.18);color:#e9c9a4}
.{P} .{P}-dots button.cur{background:var(--accent);color:#0d0d0d;border-color:var(--accent)}
.{P} .{P}-panel{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.2fr) minmax(0,1fr);gap:14px}
@media (max-width:900px){.{P} .{P}-panel{grid-template-columns:1fr}}
.{P} .{P}-card{background:var(--{P}-panel);border:1px solid var(--{P}-line);border-radius:12px;padding:14px 16px;color:var(--{P}-text)}
.{P} .{P}-card h4{font-family:var(--display);font-size:14px;margin:0 0 8px;color:var(--a2);letter-spacing:.02em}
.{P} .{P}-card p{font-size:15px;line-height:1.55;margin:0;color:#d8d2c8}
.{P} .{P}-step-n{font-family:var(--mono);font-size:12px;color:var(--{P}-muted);margin-bottom:4px}
.{P} .{P}-step-t{font-family:var(--display);font-size:17px;margin:0 0 6px;color:#fff}
.{P} table.{P}-h{width:100%;border-collapse:collapse;font-family:var(--mono);font-size:12.5px}
.{P} table.{P}-h td{padding:3px 6px;border-bottom:1px solid #242424;vertical-align:top;word-break:break-all}
.{P} table.{P}-h td:first-child{color:#e9c9a4;white-space:nowrap;word-break:normal}
.{P} table.{P}-h tr.new td{background:rgba(248,144,56,.12)}
.{P} table.{P}-h td .tag{font-size:11px;color:var(--a2);margin-left:6px;background:none;padding:0;border:0;border-radius:0;text-transform:none;letter-spacing:0;font-weight:400;display:inline}
.{P} pre.{P}-pre{font-family:var(--mono);font-size:12.5px;line-height:1.5;background:#0f0f0f;color:#f3e9dc;border-radius:8px;padding:10px 12px;margin:0;white-space:pre-wrap;word-break:break-word}
"""

ENGINE = r"""
function rows(list){return list.map(r=>{const [k,v,c,t]=r;return '<tr class="'+(c||'')+'"><td>'+k+'</td><td>'+v+(t?'<span class="tag">'+t+'</span>':'')+'</td></tr>';}).join('');}
let steps=[],i=-1,playing=false,auto=true,busy=false,dot=null,mode='anim',visible=false,started=false,token=0;
function show(k){dots(k);const s=steps[k];$('{P}-n').textContent='Step '+(k+1)+' of '+steps.length;
  $('{P}-t').textContent=s.t;$('{P}-d').textContent=s.d;$('{P}-hh').textContent=s.hh;$('{P}-h').innerHTML=rows(s.h);$('{P}-ph').textContent=s.ph;$('{P}-p').textContent=s.p;}
function dots(cur){const box=$('{P}-dots');if(box.childElementCount!==steps.length){box.innerHTML='';steps.forEach((st,k)=>{const b=document.createElement('button');b.textContent=k+1;b.title=st.t;b.onclick=()=>{if(mode!=='step')setMode('step');jump(k);};box.appendChild(b);});}
  [...box.children].forEach((b,k)=>{b.classList.toggle('cur',k===cur);b.classList.toggle('done',k<cur);});
  if(mode==='step'){$('{P}-back').disabled=cur<=0;$('{P}-next').textContent=cur>=steps.length-1?'Start over ↺':'Next →';}}
function color(s){return s.back?(s.bad?C.bad:C.ok):(s.alt?C.alt:C.req);}
function ensureDot(){if(!dot){dot=document.createElementNS(NS,'circle');dot.setAttribute('r',7);layer.appendChild(dot);}}
function place(k){ensureDot();const segs=steps[k].seg,p=document.createElementNS(NS,'path');p.setAttribute('d',segs[segs.length-1]);layer.appendChild(p);
  const pt=p.getPointAtLength(p.getTotalLength());p.remove();dot.setAttribute('fill',color(steps[k]));dot.setAttribute('cx',pt.x);dot.setAttribute('cy',pt.y);}
function jump(k){if(busy)return;playing=false;if(k<0)return;i=k;show(k);flash(steps[k].f);place(k);}
function setMode(m){mode=m;playing=false;document.querySelectorAll('#{P}-mode button').forEach(b=>b.classList.toggle('on',b.dataset.v===m));
  $('{P}-animctl').style.display=m==='anim'?'':'none';$('{P}-stepctl').style.display=m==='step'?'':'none';
  if(m==='step'){if(i<0){busy=false;next();}else dots(i);}else{$('{P}-play').textContent='Play';}}
function flash(ids){ids.forEach(id=>{const g=$(id);if(!g)return;g.classList.add('{P}-hit');setTimeout(()=>g.classList.remove('{P}-hit'),900);});}
function travel(segs,col,cb){ensureDot();dot.setAttribute('fill',col);const run=token;
  const ps=segs.map(d=>{const p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('fill','none');layer.appendChild(p);return p;});
  const L=ps.map(p=>p.getTotalLength()),T=L.reduce((a,b)=>a+b,0),V=0.3;let st=null;
  function f(t){if(run!==token||!dot){ps.forEach(p=>p.remove());return;}if(st===null)st=t;let d=Math.min((t-st)*V,T),j=0;while(j<L.length-1&&d>L[j]){d-=L[j];j++;}
    const pt=ps[j].getPointAtLength(Math.min(d,L[j]));dot.setAttribute('cx',pt.x);dot.setAttribute('cy',pt.y);
    if((t-st)*V<T)requestAnimationFrame(f);else{ps.forEach(p=>p.remove());cb&&cb();}}
  requestAnimationFrame(f);}
function next(cb){if(busy)return;if(i>=steps.length-1){i=-1;}
  i++;busy=true;const s=steps[i];show(i);flash(s.f);travel(s.seg,color(s),()=>{busy=false;cb&&cb();});}
function play(){if(mode==='step')return;playing=true;$('{P}-play').textContent='Playing…';
  const go=()=>{if(!playing)return;next(()=>{if(i>=steps.length-1){playing=false;$('{P}-play').textContent='Play again';if(auto)setTimeout(()=>{if(auto&&!playing&&visible){reset();play();}},3500);return;}setTimeout(go,1700);});};go();}
function reset(){token++;busy=false;playing=false;i=-1;steps=build();$('{P}-dots').innerHTML='';labels();if(dot){dot.remove();dot=null;}show(0);dots(-1);$('{P}-n').textContent='Ready';$('{P}-play').textContent='Play';}
function seg(id,key){document.querySelectorAll('#'+id+' button').forEach(b=>b.onclick=()=>{document.querySelectorAll('#'+id+' button').forEach(x=>x.classList.toggle('on',x===b));S[key]=b.dataset.v;reset();if(mode==='step'){next();}else if(auto)play();});}
{SEGS}
$('{P}-play').onclick=()=>{if(playing)return;if(i>=steps.length-1)reset();play();};
$('{P}-next').onclick=()=>{if(i>=steps.length-1){reset();}next();};
$('{P}-back').onclick=()=>{if(i>0)jump(i-1);};
document.querySelectorAll('#{P}-mode button').forEach(b=>b.onclick=()=>setMode(b.dataset.v));
$('{P}s').closest('.{P}').addEventListener('keydown',e=>{if(mode!=='step')return;if(e.key==='ArrowRight'){e.preventDefault();$('{P}-next').click();}if(e.key==='ArrowLeft'){e.preventDefault();$('{P}-back').click();}});
$('{P}-auto').onclick=function(){auto=!auto;this.textContent=auto?'Pause auto-play':'Resume auto-play';if(!auto)playing=false;};
if('IntersectionObserver' in window){new IntersectionObserver(es=>{visible=es[0].isIntersecting;if(visible&&auto&&!started&&mode==='anim'){started=true;play();}},{threshold:.25}).observe($('{P}s'));}else{visible=true;}
reset();
"""

def build(P, comment, title, desc, viewbox, svg_body, toggles, js_data):
    """toggles: list of (key, label, [(value, text), ...]) with the first option the default."""
    css = CSS.replace('{P}', P)
    ctl = []
    for key, label, opts in toggles:
        btns = ''.join('<button data-v="%s"%s>%s</button>' % (v, ' class="on"' if n == 0 else '', t) for n, (v, t) in enumerate(opts))
        ctl.append('  <span class="%s-label">%s</span>\n  <div class="%s-seg" id="%s-%s">%s</div>' % (P, label, P, P, key, btns))
    defaults = ','.join("%s:'%s'" % (k, o[0][0]) for k, _, o in toggles)
    segs = ''.join("seg('%s-%s','%s');" % (P, k, k) for k, _, _ in toggles)
    html = f'''{{% comment %}}
{comment}
{{% endcomment %}}
<style>{css}</style>
<div class="{P}" tabindex="-1">
<div class="{P}-stage">
<svg id="{P}s" viewBox="{viewbox}" role="img" aria-labelledby="{P}tt {P}dd">
<title id="{P}tt">{title}</title>
<desc id="{P}dd">{desc}</desc>
<defs><marker id="{P}ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
{svg_body.replace('{P}', P).strip()}
<g id="{P}pk"></g>
</svg>
</div>

<div class="{P}-controls">
{chr(10).join(ctl)}
  <span class="{P}-label">view</span>
  <div class="{P}-seg" id="{P}-mode"><button data-v="anim" class="on">Animate</button><button data-v="step">Step by step</button></div>
  <span id="{P}-animctl"><button id="{P}-play">Play</button> <button id="{P}-auto">Pause auto-play</button></span>
  <span id="{P}-stepctl" style="display:none"><button id="{P}-back" aria-label="Previous step">← Back</button> <button id="{P}-next" aria-label="Next step">Next →</button></span>
</div>
<div class="{P}-dots" id="{P}-dots" aria-label="Steps"></div>

<div class="{P}-panel">
  <div class="{P}-card"><div class="{P}-step-n" id="{P}-n">Step 1</div><div class="{P}-step-t" id="{P}-t"></div><p id="{P}-d"></p></div>
  <div class="{P}-card"><h4 id="{P}-hh">Exchange</h4><table class="{P}-h"><tbody id="{P}-h"></tbody></table></div>
  <div class="{P}-card"><h4 id="{P}-ph">Payload</h4><pre class="{P}-pre" id="{P}-p"></pre></div>
</div>
</div>
<script>
(function(){{
const NS='http://www.w3.org/2000/svg',layer=document.getElementById('{P}pk'),$=id=>document.getElementById(id);
const C={{req:'#ffab52',ok:'#4fd1c5',bad:'#ff6b6b',alt:'#90caf9'}};
const S={{{defaults}}};
{js_data.replace('{P}', P).strip()}
{ENGINE.replace('{P}', P).replace('{SEGS}', segs).strip()}
}})();
</script>
'''
    return html

def box(P, gid, x, y, w, h, cls, title, sub=None, sub_id=None, mono=False):
    cx = x + w / 2
    sc = 'mono' if mono else 'sub'
    s = f'<g id="{P}-{gid}"><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>'
    if sub:
        s += f'<text class="ttl" x="{cx:g}" y="{y + h/2 - 9:g}" text-anchor="middle" dominant-baseline="central">{title}</text>'
        sid = f' id="{P}-{sub_id}"' if sub_id else ''
        s += f'<text class="{sc}" x="{cx:g}" y="{y + h/2 + 10:g}" text-anchor="middle" dominant-baseline="central"{sid}>{sub}</text>'
    else:
        s += f'<text class="ttl" x="{cx:g}" y="{y + h/2:g}" text-anchor="middle" dominant-baseline="central">{title}</text>'
    return s + '</g>'
