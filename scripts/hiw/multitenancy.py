import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'mt'
USES = [('cfg', 'configuration', 'cconfig: acme/ layers'), ('wf', 'workflow behaviour', 'acmeOrderCreate?'),
        ('jpa', 'writes', 'TenantRoutingDataSource'), ('qry', 'reads', 'QueryTenantResolver'),
        ('obx', 'background work', 'TenantAwareOutboxPoller')]
uses = ''
for k, (gid, t, sub) in enumerate(USES):
    y = 40 + k * 85
    uses += box(P, gid, 640, y, 300, 64, 'acc' if gid in ('jpa', 'qry') else 'bx', t, sub, sub_id=gid + '-s', mono=True)
    uses += f'<path class="cn" d="M590 202 L610 202 L610 {y + 32} L638 {y + 32}" marker-end="url(#{P}ar)"/>'
svg = f'''
{box(P, 'user', 30, 50, 250, 64, 'src', 'acme user', 'token issued by realm acme', sub_id='user-s', mono=True)}
{box(P, 'sec', 30, 170, 250, 64, 'svc', 'security filter', 'realm = x-chenile-tenant-id', mono=True)}
{box(P, 'vch', 30, 290, 250, 64, 'bx', 'validate-copy-headers', 'x- headers → context', mono=True)}
{box(P, 'ctx', 340, 170, 250, 64, 'acc', 'ContextContainer', 'tenant acme', sub_id='ctx-s', mono=True)}
<line class="cn" x1="155" y1="114" x2="155" y2="168" marker-end="url(#{P}ar)"/>
<line class="cn" x1="155" y1="234" x2="155" y2="288" marker-end="url(#{P}ar)"/>
<path class="cn" d="M280 322 L310 322 L310 202 L338 202" marker-end="url(#{P}ar)"/>
{uses}
<g id="{P}-dba"><rect class="pub" x="1000" y="150" width="250" height="80" rx="10"/>
<text class="ttl" x="1125" y="178" text-anchor="middle" dominant-baseline="central">acme database</text>
<text class="mono" x="1125" y="202" text-anchor="middle" dominant-baseline="central">orders · query views · outbox</text></g>
<g id="{P}-dbb"><rect class="alt" x="1000" y="262" width="250" height="80" rx="10"/>
<text class="ttl" x="1125" y="290" text-anchor="middle" dominant-baseline="central">beta database</text>
<text class="mono" x="1125" y="314" text-anchor="middle" dominant-baseline="central">orders · query views · outbox</text></g>
<path class="cn" d="M940 242 L970 242 L970 190 L998 190" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M940 242 L980 242 L980 302 L998 302" marker-end="url(#{P}ar)"/>
<path class="cn" d="M940 327 L960 327 L960 210 L998 210" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M940 412 L990 412 L990 330 L998 330" marker-end="url(#{P}ar)"/>
<text class="mono" x="1000" y="380">one routing DataSource,</text>
<text class="mono" x="1000" y="398">a pool per tenant (chenile.multids)</text>
<text class="mono" x="40" y="400">business code never mentions</text>
<text class="mono" x="40" y="418">the tenant</text>
'''
js = r'''
function labels(){
  const t=S.tenant,f=S.path==='forged',o=t==='acme'?'beta':'acme';
  document.querySelector('#{P}-user text.ttl').textContent=(f?o:t)+' user';
  $('{P}-user-s').textContent='token issued by realm '+(f?o:t);
  $('{P}-ctx-s').textContent='tenant '+t;
  $('{P}-cfg-s').textContent='cconfig: '+t+'/ layers';
  $('{P}-wf-s').textContent=t+'OrderCreate?';
}
function build(){
  const t=S.tenant,f=S.path==='forged',a=t==='acme',o=a?'beta':'acme',s=[];
  const db=a?'{P}-dba':'{P}-dbb',dy=a?190:302;
  s.push({t:'The user signs in to the tenant\'s realm',f:['{P}-user'],seg:['M155 60 L155 114'],hh:'The token',h:[['realm',(f?o:t),'new','one identity realm per tenant'],['iss','…/realms/'+(f?o:t)],['request header','x-chenile-tenant-id: '+t,f?'new':'',f?'forged':'']],ph:'The request',
    p:'POST /order\nAuthorization: Bearer eyJ…   (iss …/realms/'+(f?o:t)+')\nx-chenile-tenant-id: '+t+'\n\n{ "item": "book", "qty": 2 }',
    d:f?'A user of tenant '+o+' has a valid token from the '+o+' realm, and sends it with a header claiming to be '+t+', hoping to reach '+t+'\'s data.':'Each tenant has its own identity realm, so a user\'s token says which tenant issued it. The request also names the tenant in x-chenile-tenant-id.'});
  s.push({t:f?'The token does not belong to that realm':'The header chooses the realm that must have signed the token',f:['{P}-sec'],bad:f,seg:['M155 114 L155 170'],hh:'Security filter',h:f?[['realm from header',t],['token signed by',o,'new'],['result','401: signature does not verify','new']]:[['realm from header',t],['keys','…/realms/'+t+'/protocol/openid-connect/certs'],['token','verified','new']],ph:'ChenileSecurityConfiguration',
    p:'// the authentication manager is picked\n// per request, by the tenant header\nString tenantId = request.getHeader(\n    HeaderUtils.TENANT_ID_KEY);\nreturn getAuthenticationManager(tenantId);\n\n# jwk-set-uri: …/realms/#tenantId#/…/certs',
    d:f?'The security filter checks the token against '+t+'\'s keys because the header said '+t+'. A token from '+o+'\'s realm does not verify, so the request is rejected before Chenile sees it. A tenant header cannot be borrowed.':'The tenant in the header decides which realm\'s keys are used to verify the token. The two have to agree, so a verified request belongs to the tenant it names.'});
  if(f) return s;
  s.push({t:'The tenant goes into the request context',f:['{P}-vch','{P}-ctx'],seg:['M155 234 L155 290','M280 322 L310 322 L310 202 L340 202'],hh:'validate-copy-headers',h:[['x-chenile-tenant-id',t,'new','→ ContextContainer'],['contextContainer.getTenant()',t],['restored','when the request ends']],ph:'From here on',
    p:'// any code in this request, no parameter:\ncontextContainer.getTenant()   // "'+t+'"\n\n// it also travels:\n//  remote proxies forward x- headers\n//  messages and outbox rows keep them',
    d:'At the start of the pipeline every x- header is copied into the ContextContainer. The tenant is resolved once; everything below reads it from there, and it travels with proxy calls, messages and outbox rows.'});
  s.push({t:'Configuration for this tenant',f:['{P}-ctx','{P}-cfg'],seg:['M590 202 L610 202 L610 72 L640 72'],hh:'cconfig',h:[['custom attribute',t],['layers','pricing.json'+(a?' + acme/pricing.json':'')],['discount.rate',a?'8':'5','new',a?'acme\'s override':'the default']],ph:'org/chenile/config',
    p:'pricing.json          {"discount":{"rate":5}}\n'+(a?'acme/pricing.json     {"discount":{"rate":8}}':'beta/pricing.json     (none: defaults)'),
    d:'cconfig takes the tenant as its custom attribute and merges the tenant\'s files and rows over the defaults. A tenant can change a limit or switch on a feature without a branch in the code.'});
  s.push({t:'Behaviour for this tenant',f:['{P}-ctx','{P}-wf'],seg:['M590 202 L610 202 L610 157 L640 157'],hh:'STMTransitionActionResolver',h:[['tried first',t+'OrderCreate','new','prefix from x-chenile-tenant-id'],['found?',a?'yes: acme\'s own action':'no','new'],['runs',a?'acmeOrderCreate':'orderCreate']],ph:'Opt-in, by configuration',
    p:'// the resolver is given extra prefixes:\nnew STMTransitionActionResolver(\n    "order", defaultAction,\n    "chenile-tenant-id");  // read as x-…\n\n// bean names tried, in order:\n//  '+t+'OrderCreate\n//  orderCreate',
    d:a?'A workflow can look for a tenant\'s own bean before the shared one. acme has its own bean for the create event, so acme gets bespoke behaviour on that transition and everyone else keeps the standard one.':'beta has no bean of its own, so the shared action runs. Bespoke behaviour for one tenant is a bean with the tenant\'s prefix, not an if statement.'});
  s.push({t:'Writes land in the tenant\'s database',f:['{P}-jpa',db],seg:['M590 202 L610 202 L610 242 L640 242',a?'M940 242 L970 242 L970 190 L1000 190':'M940 242 L980 242 L980 302 L1000 302'],hh:'TenantRoutingDataSource',h:[['lookup key',t,'new','pinned tenant, else the context'],['DataSource',t+' pool','new'],['entity.tenant',t,'','stamped by BaseJpaEntity'],['unknown tenant','error','','lenient fallback is off']],ph:'application.yml',
    p:'chenile:\n  multids:\n    defaultTenantId: acme\n    datasources:\n      acme: { jdbcUrl: "jdbc:postgresql://…/acme" }\n      beta: { jdbcUrl: "jdbc:postgresql://…/beta" }',
    d:'The application has one DataSource. It is a router: on every connection it looks up the tenant and hands out that tenant\'s pool. Repositories and JPA work unchanged, and a tenant with no database configured fails rather than landing somewhere else.'});
  s.push({t:'Reads come from the tenant\'s query store',f:['{P}-qry',db],seg:['M590 202 L610 202 L610 327 L640 327',a?'M940 327 L960 327 L960 210 L1000 210':'M940 327 L980 327 L980 302 L1000 302'],hh:'Chenile Query',h:[['QueryTenantResolver',t,'new','or query.defaultTenantId, else 400'],['datasource','query.datasources.'+t],['definition',a?'acme\'s own accounts.json, if any':'the base definition']],ph:'POST /q/orders',
    p:'query:\n  defaultTenantId: acme\n  datasources:\n    acme: { url: "jdbc:…/acme" }\n    beta: { url: "jdbc:…/beta" }\n\n# a query definition may carry "tenantId"\n# to override the base one for a tenant',
    d:'The query side routes on its own: each tenant\'s searches go to its own database, often a replica, and a tenant can have its own version of a named query.'});
  s.push({t:'Background work keeps the tenant',f:['{P}-obx',db],seg:['M590 202 L610 202 L610 412 L640 412','M940 412 L990 412 L990 '+(a?'230':'330')+' L1000 '+(a?'230':'330')],hh:'TenantAwareOutboxPoller',h:[['outbox rows','in each tenant\'s database'],['drained','one tenant at a time'],['TenantScope.run('+t+', …)','pins the DataSource and the context','new'],['commands run as','tenant '+t]],ph:'TenantScope',
    p:'tenantScope.run(tenant, () -> {\n  // routing DataSource → this tenant\n  // contextContainer.getTenant() → this tenant\n  dispatcher.poll();\n});',
    d:'Work that happens later, outside any request, still runs as the tenant that caused it. The outbox poller visits each tenant\'s database in turn with the tenant pinned, so commands read and write the right data and see the right configuration.'});
  return s;
}
'''
html = build(P,
 "  Animated schematic: multi-tenancy. Legacy chenile-security chooses the authentication manager (realm) from x-chenile-tenant-id,\n  so a token from another realm fails. validate-copy-headers copies the tenant into ContextContainer; cconfig uses it as the custom\n  attribute; STMTransitionActionResolver can try a tenant-prefixed bean; multi-datasource-utils' TenantRoutingDataSource routes\n  JPA (lenient fallback off); QueryTenantResolver routes queries; TenantAwareOutboxPoller drains each tenant with TenantScope pinned.",
 'Multi-tenancy: one deployment, every tenant isolated',
 'A user signs in to their tenant\'s identity realm and calls a service with the tenant in x-chenile-tenant-id. The security filter verifies the token against that tenant\'s realm, so the header cannot be borrowed. The tenant is copied into the request context once; from there cconfig merges the tenant\'s configuration, the workflow can pick a tenant\'s own action, JPA writes go through a routing DataSource to the tenant\'s database, queries use the tenant\'s query store, and the outbox runs background work with the tenant pinned. A variant shows a forged tenant header being rejected.',
 '0 10 1280 440', svg,
 [('tenant', 'tenant', [('acme', 'acme'), ('beta', 'beta')]),
  ('path', 'request', [('ok', 'honest'), ('forged', 'forged tenant header')])], js)
open(os.path.join(HERE, '..', '..', '_includes', 'multitenancy-schematic.html'), 'w').write(html)
print(len(html))
