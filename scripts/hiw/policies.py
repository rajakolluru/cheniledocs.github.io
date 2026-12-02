import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='pl'
svg=f'''
<rect x="200" y="70" width="240" height="420" rx="12" fill="none" stroke="#f89038" stroke-opacity=".5" stroke-dasharray="7 5"/>
<text class="grp" x="216" y="94">The edge · API gateway</text>
<rect x="460" y="70" width="800" height="420" rx="12" fill="none" stroke="#f89038" stroke-opacity=".5" stroke-dasharray="7 5"/>
<text class="grp" x="476" y="94">The last mile · inside order-service</text>
{box(P,'client',30,250,140,60,'src','Client','POST …/approve',sub_id='url',mono=True)}
<g id="{P}-gw"><rect class="acc" x="220" y="110" width="200" height="300" rx="8"/>
<text class="ttl" x="320" y="132" text-anchor="middle" dominant-baseline="central">chenile-security-gateway</text>
<text class="sub" x="320" y="152" text-anchor="middle" dominant-baseline="central">Spring Cloud Gateway</text></g>
{box(P,'jwt',240,175,160,52,'bx','validate JWT','401 if missing or bad')}
{box(P,'ten',240,250,160,52,'bx','resolve tenant','from the issuer')}
{box(P,'rel',240,325,160,52,'bx','relay claims','as x- headers')}
{box(P,'hep',480,250,140,60,'bx','HttpEntryPoint','an exchange')}
{box(P,'copy',650,250,150,60,'acc','copy headers','validate-copy-headers')}
{box(P,'sec',830,250,150,60,'acc','security','@SecurityConfig')}
{box(P,'oth',1010,250,230,60,'acc','other policies','tenancy · i18n · logging')}
{box(P,'svc',1010,380,230,60,'svc','OrderServiceImpl','approve(id)',mono=True)}
<text class="mono hot" x="905" y="336" text-anchor="middle" id="{P}-needs">needs: order.approve</text>
<text class="mono" x="905" y="354" text-anchor="middle" id="{P}-has">caller has: …</text>
<text class="mono" x="300" y="530">response, or the error where the request stopped</text>
<path class="cn" d="M170 280 L205 280 L205 201 L238 201" marker-end="url(#{P}ar)"/>
<line class="cn" x1="320" y1="227" x2="320" y2="248" marker-end="url(#{P}ar)"/>
<line class="cn" x1="320" y1="302" x2="320" y2="323" marker-end="url(#{P}ar)"/>
<path class="cn" d="M400 351 L450 351 L450 280 L478 280" marker-end="url(#{P}ar)"/>
<line class="cn" x1="620" y1="280" x2="648" y2="280" marker-end="url(#{P}ar)"/>
<line class="cn" x1="800" y1="280" x2="828" y2="280" marker-end="url(#{P}ar)"/>
<line class="cn" x1="980" y1="280" x2="1008" y2="280" marker-end="url(#{P}ar)"/>
<line class="cn" x1="1125" y1="310" x2="1125" y2="378" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1125 440 L1125 510 L100 510 L100 312" marker-end="url(#{P}ar)"/>
'''
js=r'''
const CASE={
  none:{tok:false,has:[],label:'no token'},
  lacks:{tok:true,has:['order.view'],label:'order.view'},
  ok:{tok:true,has:['order.view','order.approve'],label:'order.view, order.approve'}
};
function labels(){const c=CASE[S.who];$('{P}-has').textContent='caller has: '+(c.tok?c.label:'(no token)');}
function build(){
  const c=CASE[S.who],s=[];
  const req=[['Authorization',c.tok?'Bearer eyJhbGciOi…':'(none)']];
  const relayed=[['Authorization','Bearer eyJhbGciOi…','','forwarded'],['x-tenant-id','acme','new','claim tenant'],['x-user-id','u-42','new','claim user_id'],['x-acls',c.has.join(','),'new','claim acls']];
  s.push({t:'A client calls the API',f:['{P}-client'],seg:['M170 280 L205 280 L205 201 L240 201'],hh:'Request',h:req,ph:'HTTP request',
    p:'POST /order/O-17/approve\nHost: api.example.com\nAuthorization: '+(c.tok?'Bearer eyJhbGciOi…':'(none)'),
    d:'Every external call enters through the API gateway, the one place in front of all services.'});
  if(!c.tok){
    s.push({t:'The gateway checks the token',f:['{P}-jwt'],seg:['M240 201 L320 201'],hh:'Gateway',h:req.concat([['decision','no bearer token','new','401']]),ph:'Decision',
      p:'Authorization header: missing\n→ 401 Unauthorized',
      d:'chenile-security-gateway validates the JWT (signature, issuer, expiry) as a Spring Security resource server. Without a valid token the request goes no further.'});
    s.push({t:'401 at the edge',f:['{P}-client'],back:true,bad:true,seg:['M240 201 L205 201 L205 280 L170 280'],hh:'Response',h:[['status','401 Unauthorized']],ph:'Response',
      p:'HTTP/1.1 401 Unauthorized\nWWW-Authenticate: Bearer',
      d:'Anonymous traffic is rejected once, cheaply, before it costs any service anything. order-service never sees this request.'});
    return s;
  }
  s.push({t:'The gateway validates the JWT',f:['{P}-jwt'],seg:['M240 201 L320 201'],hh:'Gateway',h:req.concat([['token','valid','new','signature, issuer, expiry']]),ph:'Token claims',
    p:'iss: https://auth.example.com/realms/acme\nuser_id: u-42\nacls: ['+c.has.map(a=>'"'+a+'"').join(', ')+']',
    d:'chenile-security-gateway validates the token as a Spring Security resource server. This is the coarse, high-leverage check: one configuration protects every service behind it.'});
  s.push({t:'The tenant comes from the issuer',f:['{P}-ten'],seg:['M320 227 L320 250'],hh:'Gateway',h:req.concat([['tenant','acme','new','from iss']]),ph:'Tenant',
    p:'issuer …/realms/acme → tenant acme',
    d:'Each tenant has its own issuer (a realm per tenant), so the gateway derives the tenant from the token itself, not from anything the client claims.'});
  s.push({t:'Trusted claims are relayed as headers',f:['{P}-rel'],seg:['M320 302 L320 325'],hh:'Relayed headers',h:relayed,ph:'Gateway configuration',
    p:'relay:\n  forward-authorization: true\n  headers:\n    - x-tenant-id  ← tenant\n    - x-user-id    ← user_id\n    - x-acls       ← acls',
    d:'The gateway removes any copies the client sent and sets the relay headers from the validated claims. The header names and the claims behind them are configuration; these are the defaults.'});
  s.push({t:'The request reaches order-service',f:['{P}-hep'],seg:['M400 351 L450 351 L450 280 L480 280'],hh:'Exchange',h:relayed,ph:'Exchange',
    p:'service: orderService\noperation: approve\nheaders: x-tenant-id, x-user-id, x-acls, …',
    d:'The HTTP entry point turns the request into a ChenileExchange and runs the chenile-highway, the same pipeline every transport uses.'});
  s.push({t:'Headers are checked and copied',f:['{P}-copy'],seg:['M620 280 L650 280'],hh:'Context',h:relayed.concat([['x-request-id','r-81f3','new','added if missing']]),ph:'What this interceptor does',
    p:'- ensures a request id\n- copies every x- header into the ContextContainer\n- rejects incoming x-p- (protected) headers',
    d:'From here on the tenant and user are in the context, available to every later interceptor, to proxies (which copy them onward) and to the service itself.'});
  const denied=c.has.indexOf('order.approve')<0;
  s.push({t:'Security checks the operation\'s authorities',f:['{P}-sec'],seg:['M800 280 L830 280'],hh:'Decision',h:[['guarding authorities','order.approve','','@SecurityConfig'],['caller authorities',c.has.join(', '),'new','from the token'],['result',denied?'403 Forbidden':'allowed','new']],ph:'The operation',
    p:'@PostMapping("/order/{id}/approve")\n@SecurityConfig(authorities = {"order.approve"})\npublic ResponseEntity<…> approve(…)',
    d:'This is the fine-grained check that needs the operation, which only the service has. The security interceptor compares the authorities on @SecurityConfig with the caller\'s; one match is enough. It is an ordinary Chenile interceptor in the pipeline.'});
  if(denied){
    s.push({t:'403 at the last mile',f:['{P}-client'],back:true,bad:true,seg:['M905 310 L905 510 L100 510 L100 310'],hh:'Response',h:[['status','403 Forbidden']],ph:'Response body',
      p:'{"success":false,"code":"403",\n "description":"Forbidden"}',
      d:'The gateway let the caller in, because the token was valid. Only the service knows that approving needs order.approve, so the last mile stops it. Defence in depth: each check sits where its information lives.'});
    return s;
  }
  s.push({t:'The other last-mile policies run',f:['{P}-oth'],seg:['M980 280 L1010 280'],hh:'Context',h:[['tenant','acme','','routes data and config'],['locale','en-IN','','i18n'],['user','u-42','','audit and logs']],ph:'Interceptors',
    p:'pre-processors (deployable-wide)\n→ operation interceptors\n→ service interceptors\n→ ServiceInvoker',
    d:'Tenancy, i18n, logging and any other interceptor named for the service or operation run here, each doing one thing, all configured rather than coded into the service.'});
  s.push({t:'The business logic runs',f:['{P}-svc'],seg:['M1125 310 L1125 380'],hh:'Invocation',h:[['bean','_orderService_'],['method','approve("O-17")']],ph:'The service',
    p:'public Order approve(String id) {\n  // business logic only:\n  // no auth, no tenancy, no logging here\n}',
    d:'OrderServiceImpl holds nothing but business logic. Every policy ran around it, at the edge or at the last mile.'});
  s.push({t:'The response',f:['{P}-client'],back:true,seg:['M1125 440 L1125 510 L100 510 L100 310'],hh:'Response',h:[['status','200 OK']],ph:'Response body',
    p:'{"success":true,"payload":{"id":"O-17",\n  "status":"APPROVED"}}',
    d:'The response returns through the same pipeline, so response policies (logging, the response builder) run on the way out too.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: one service policy model at two places. A request crosses the API gateway (chenile-security\n  auth-framework gateway: JWT validation, tenant from the issuer, trusted claims relayed as headers) and then the\n  last mile inside order-service (the chenile-highway: validate-copy-headers, the security interceptor enforcing\n  @SecurityConfig authorities, the other interceptors, then the service).\n  Source of truth: chenile-security (auth-framework/gateway TenantRelayFilter, GatewayProperties; legacy-security\n  SecurityInterceptor), chenile-core (chenile-core.xml, validate-copy-headers).",
 'One service policy model at the gateway and the last mile',
 'A client calls an API. The API gateway validates the JWT, derives the tenant from the issuer and relays trusted claims as headers, or rejects the call with 401. Inside order-service the chenile-highway copies the headers into the context, the security interceptor checks the operation\'s @SecurityConfig authorities against the caller\'s and rejects with 403 if none match, the other policies run, and the business logic runs.',
 '0 50 1280 500', svg,
 [('who','caller',[('ok','token with order.approve'),('lacks','token without it'),('none','no token')])], js)
open(os.path.join(HERE, '..', '..', '_includes', 'policies-schematic.html'), 'w').write(html)
print(len(html))
