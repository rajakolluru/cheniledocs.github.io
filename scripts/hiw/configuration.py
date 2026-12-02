import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'cf'
ORCH = [('json', 'JSON files', 'json-based-cconfig-retriever'), ('db', 'database rows', 'db-based-cconfig-retriever'),
        ('props', 'properties files', 'properties-based-cconfig-retriever'), ('msg', 'message bundles', 'message-bundle-config-retriever'),
        ('env', 'environment', 'env-based-cconfig-retriever')]
orch = ''
for k, (gid, t, sub) in enumerate(ORCH):
    y = 50 + k * 82
    orch += box(P, gid, 660, y, 300, 60, 'acc' if gid in ('json', 'db') else 'bx', t, sub, mono=True)
    if k < len(ORCH) - 1:
        orch += f'<line class="cn" x1="810" y1="{y + 60}" x2="810" y2="{y + 80}" marker-end="url(#{P}ar)"/>'
svg = f'''
{box(P, 'caller', 30, 50, 260, 64, 'svc', 'PricingService', 'value("pricing", "discount")', mono=True)}
{box(P, 'ctx', 30, 190, 260, 64, 'bx', 'ContextContainer', 'tenant acme · trajectory exp1', sub_id='ctx-s', mono=True)}
{box(P, 'client', 340, 50, 260, 64, 'acc', 'CconfigClient', 'merges every source', mono=True)}
{box(P, 'cache', 340, 190, 260, 64, 'bx', 'MemoryCache · 5 min', 'pricing | acme | exp1', sub_id='cache-s', mono=True)}
<text class="grp" x="660" y="40">cconfig-orch.xml: later sources win</text>
{orch}
<g id="{P}-cp"><rect class="bx" x="1000" y="50" width="260" height="136" rx="8"/>
<text class="ttl" x="1130" y="72" text-anchor="middle" dominant-baseline="central">classpath · org/chenile/config</text>
<text class="mono" x="1014" y="100" id="{P}-l1">1 pricing.json</text>
<text class="mono" x="1014" y="122" id="{P}-l2">2 acme/pricing.json</text>
<text class="mono" x="1014" y="144" id="{P}-l3">3 exp1/pricing.json</text>
<text class="mono" x="1014" y="166" id="{P}-l4">4 acme/exp1/pricing.json</text></g>
<g id="{P}-tbl"><rect class="bx" x="1000" y="206" width="260" height="96" rx="8"/>
<text class="ttl" x="1130" y="228" text-anchor="middle" dominant-baseline="central">table cconfig</text>
<text class="mono" x="1014" y="256">pricing · discount · cap = 150</text>
<text class="mono" x="1014" y="278" id="{P}-row">acme · __GLOBAL__ trajectory</text></g>
{box(P, 'envs', 1000, 378, 260, 60, 'bx', 'environment', 'acme_pricing_discount', sub_id='envs-s', mono=True)}
<line class="cn" x1="290" y1="82" x2="338" y2="82" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="160" y1="190" x2="160" y2="116" marker-end="url(#{P}ar)"/>
<line class="cn" x1="470" y1="114" x2="470" y2="188" marker-end="url(#{P}ar)"/>
<path class="cn" d="M600 222 L630 222 L630 80 L658 80" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="998" y1="100" x2="962" y2="80" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="998" y1="250" x2="962" y2="162" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="998" y1="408" x2="962" y2="408" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M660 408 L320 408 L320 300 L200 300 L200 116" marker-end="url(#{P}ar)"/>
<text class="mono" x="330" y="430">result cached by module + tenant + trajectory</text>
'''
js = r'''
function hot(id,on){$(id).classList.toggle('hot',on);}
function labels(){
  const t=S.who!=='base',x=S.who==='exp';
  $('{P}-ctx-s').textContent=t?('tenant acme'+(x?' · trajectory exp1':' · no trajectory')):'no tenant · no trajectory';
  $('{P}-cache-s').textContent='pricing | '+(t?'acme':'null')+' | '+(x?'exp1':'null');
  $('{P}-envs-s').textContent=(t?'acme':'null')+'_pricing_discount';
  ['l1','l2','l3','l4'].forEach(l=>hot('{P}-'+l,false));
}
function layers(){
  const t=S.who!=='base',x=S.who==='exp';
  hot('{P}-l1',true);hot('{P}-l2',t);hot('{P}-l4',x);
}
function build(){
  const who=S.who,t=who!=='base',x=who==='exp',hit=S.cache==='hit',s=[];
  const tenant=t?'acme':'(none)',traj=x?'exp1':'(none)';
  const rate=x?10:(t?8:5),cap=t?150:100;
  const result='{\n  "discount": { "rate": '+rate+', "cap": '+cap+' }\n}';
  s.push({t:'A service asks for a value',f:['{P}-caller','{P}-client'],seg:['M290 82 L340 82'],hh:'CconfigClient.value',h:[['module','pricing','','pricing.json, pricing.properties, …'],['key','discount'],['typed read','value(module, key, Discount.class)','','also available']],ph:'PricingService',
    p:'Map<String,Object> v =\n    cconfigClient.value("pricing", "discount");\n\n// or typed:\nDiscount d = cconfigClient.value(\n    "pricing", "discount", Discount.class);',
    d:'Configuration belongs to a module, here pricing. The code asks for a key and never says which tenant or experiment it is serving: that comes from the request.'});
  s.push({t:'The request decides which layers apply',f:['{P}-ctx','{P}-caller'],seg:['M160 190 L160 114'],hh:'From the context',h:[['custom attribute','x-chenile-tenant-id = '+tenant,t?'new':''],['trajectory','x-chenile-trajectory-id = '+traj,x?'new':''],['copied by','validate-copy-headers, at the start of the request']],ph:'CconfigClientImpl',
    p:'protected String customizationAttribute() {\n  return ContextContainer.CONTEXT_CONTAINER\n      .getHeader("chenile-tenant-id");\n}\nprotected String trajectoryId() {\n  return ContextContainer.CONTEXT_CONTAINER\n      .getHeader("chenile-trajectory-id");\n}\n// getHeader adds the x- prefix',
    d:'The client reads the tenant (the custom attribute) and the trajectory from the request context. The same call in another tenant\'s request, or in an experiment, resolves differently.'});
  s.push({t:hit?'Found in the cache':'Not cached yet: build it',f:['{P}-cache'],seg:['M470 114 L470 190'],hh:'MemoryCache',h:[['key','pricing | '+(t?'acme':'null')+' | '+(x?'exp1':'null')],['result',hit?'hit, younger than 5 minutes':'miss','new'],['TTL','chenile.config.cache-duration = PT5M']],ph:'Cache key',
    p:'new ConfigCacheKey(module,\n                   customAttribute,\n                   trajectoryId)\n\n// one entry per module, tenant and\n// trajectory: the same module can resolve\n// differently for each',
    d:hit?'This module was resolved for the same tenant and trajectory less than five minutes ago, so the merged map is returned as it is.':'Each module is resolved once per tenant and trajectory, then cached. On a miss the client runs the cconfig orchestration, a chain of five retrievers.'});
  if(hit){
    s.push({t:'Returned',f:['{P}-caller'],back:true,seg:['M470 190 L470 114 L320 114 L320 82 L290 82'],hh:'Result',h:[['discount',JSON.stringify({rate:rate,cap:cap}),'new'],['stale for at most','5 minutes','','after a database change']],ph:'What the service gets',p:result,
      d:'A row saved through POST /cconfig is not pushed to the cache: it shows up when the entry expires. Pick the TTL with that in mind.'});
    return s;
  }
  s.push({t:'Classpath JSON, layer on layer',f:['{P}-json','{P}-cp'],seg:['M600 222 L630 222 L630 80 L660 80'],ui:layers,hh:'json-based-cconfig-retriever',h:[['1 pricing.json','{"discount":{"rate":5,"cap":100}}','new'],['2 acme/pricing.json',t?'{"discount":{"rate":8}}':'skipped: no tenant',t?'new':''],['3 exp1/pricing.json',x?'not present':'skipped'],['4 acme/exp1/pricing.json',x?'{"discount":{"rate":10}}':'skipped',x?'new':''],['deep merge','rate '+rate+', cap 100','new']],ph:'Merge rules',
    p:'objects  → merged key by key\nscalars  → the higher layer replaces\narrays   → the higher layer replaces\n\nso a tenant file overrides only what\ndiffers, not the whole module',
    d:'Every layer that exists is read, lowest first, and deep-merged. A tenant file needs to hold only what differs for that tenant, and a trajectory under the tenant folder wins over everything else on the classpath.'});
  s.push({t:'Database rows override paths',f:['{P}-db','{P}-tbl'],seg:['M810 110 L810 132'],hh:'db-based-cconfig-retriever',h:[['query','module pricing, tenant in (__GLOBAL__, '+(t?'acme':'null')+'), trajectory in (__GLOBAL__, '+(x?'exp1':'null')+')'],['row discount · path cap','= 150, tenant acme',t?'new':'',t?'matches':'not this tenant'],['after','rate '+rate+', cap '+cap,'new']],ph:'A row changes one path',
    p:'POST /cconfig\n{ "moduleName": "pricing",\n  "keyName":    "discount",\n  "path":       "cap",\n  "avalue":     "150",\n  "customAttribute": "acme" }\n\n# no path → replaces the whole key\n# a JSON value → stored as an object',
    d:'The cconfig table changes values at run time without a deployment. A row can replace a whole key or set one path inside it, such as fields.field1.range[1]; a row with a tenant applies only to that tenant.'});
  s.push({t:'Properties files, also layered',f:['{P}-props','{P}-cp'],seg:['M810 192 L810 214'],hh:'properties-based-cconfig-retriever',h:[['files','pricing.properties in the same four layers'],['found','none in this example'],['format','pricing.discount.cap=150']],ph:'pricing.properties',
    p:'# <module>.<key>[.<path>]=<value>\npricing.discount.rate=7\npricing.currency=INR\n\n# chenile.config.properties.path\n# defaults to chenile.config.path',
    d:'A properties file can hold the same overrides as database rows, in the same four layers. It runs after the database, so a property in a file wins over a row for the same key.'});
  s.push({t:'Message bundles add translated values',f:['{P}-msg'],seg:['M810 274 L810 296'],hh:'message-bundle-config-retriever',h:[['bundles','messages*.properties'],['keys','pricing.<key>, per locale'],['adds','a map of locale → text','','only where missing']],ph:'messages_fr.properties',
    p:'pricing.label=Remise\n\n# value("pricing", "label") →\n# { "default": "Discount", "fr": "Remise" }',
    d:'Text that differs by language can live in the usual message bundles under the module\'s prefix. The retriever adds them as a map from locale to text, without overwriting values set earlier.'});
  s.push({t:'Environment variables have the last word',f:['{P}-env','{P}-envs'],seg:['M810 356 L810 378'],hh:'env-based-cconfig-retriever',h:[['looks up',(t?'acme':'null')+'_pricing_discount','','tenant_module_key'],['set?','no','','an operator\'s emergency switch'],['final','rate '+rate+', cap '+cap,'new']],ph:'Last resort',
    p:'# for every key already resolved:\nenvironment.getProperty(\n    "%s_%s_%s".formatted(\n        customAttribute, module, key))\n\n# a value replaces the whole key',
    d:'Finally, any key can be replaced for one tenant from the environment, which is handy in an incident. Nothing is set here, so the merged value stands.'});
  s.push({t:'Cached and returned',f:['{P}-caller','{P}-cache'],back:true,seg:['M660 408 L320 408 L320 300 L200 300 L200 114'],hh:'Result',h:[['discount',JSON.stringify({rate:rate,cap:cap}),'new'],['cached for','5 minutes, per module + tenant + trajectory'],['other tenants','resolve their own layers']],ph:'What the service gets',p:result,
    d:t?'The service gets values shaped for this tenant'+(x?' and this experiment':'')+', and never had to know either. The merged map is cached, so the next request in the same tenant and trajectory skips the chain.':'Without a tenant or trajectory only the base layers apply. The service code is the same in every case: the request decides.'});
  return s;
}
'''
html = build(P,
 "  Animated schematic: cconfig (chenile-config, cconfig-db). CconfigClientImpl reads the tenant (custom attribute) and the\n  trajectory from ContextContainer, looks up MemoryCache (module, custom attribute, trajectory; TTL chenile.config.cache-duration,\n  default PT5M) and on a miss runs cconfig-orch.xml: JSON (layered classpath, deep merge), DB rows (tenant/trajectory in\n  __GLOBAL__ or the request's, optional path), properties (layered), message bundles, environment (<tenant>_<module>_<key>).",
 'cconfig: one value, shaped by tenant and trajectory',
 'A service asks cconfig for a key of a module. The client takes the tenant and trajectory from the request context and checks a cache keyed by module, tenant and trajectory. On a miss it runs five retrievers in order: layered classpath JSON deep-merged from base, tenant, trajectory and tenant-trajectory folders; database rows that replace a key or one path inside it; layered properties files; message bundles; and environment variables. The merged result is cached and returned.',
 '0 10 1280 440', svg,
 [('who', 'request', [('exp', 'tenant acme + trajectory exp1'), ('acme', 'tenant acme'), ('base', 'no tenant')]),
  ('cache', 'cache', [('miss', 'first call'), ('hit', 'within 5 minutes')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'configuration-schematic.html'), 'w').write(html)
print(len(html))
