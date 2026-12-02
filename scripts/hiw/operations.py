import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'op'
svg = f'''
{box(P, 'ui', 30, 50, 250, 64, 'src', 'Admin UI', '/chenile/admin · same JVM', mono=True)}
{box(P, 'partner', 30, 200, 250, 64, 'src', 'partner system', 'calls an @ExternalApi operation', mono=True)}
<text class="grp" x="330" y="30">one Chenile deployable</text>
<g id="{P}-info"><rect class="acc" x="330" y="40" width="310" height="160" rx="10"/>
<text class="ttl" x="485" y="62" text-anchor="middle" dominant-baseline="central">infoService (built in)</text>
<text class="mono" x="346" y="94" id="{P}-e1">GET /info</text>
<text class="mono" x="346" y="118" id="{P}-e2">GET /service-info/{{service}}</text>
<text class="mono" x="346" y="142" id="{P}-e3">GET /health-check/{{service}}</text>
<text class="mono" x="346" y="166" id="{P}-e4">GET /{{svc}}/info/state-diagram</text>
<text class="mono" x="346" y="190" id="{P}-e5">GET /serviceregistry</text></g>
{box(P, 'log', 330, 230, 310, 64, 'acc', 'log-output', 'outermost interceptor · LogRecord', mono=True)}
{box(P, 'svc', 330, 340, 310, 64, 'svc', 'partnerService', 'business code', mono=True)}
{box(P, 'cfg', 700, 40, 260, 64, 'bx', 'ChenileConfiguration', 'services · operations', mono=True)}
{box(P, 'hc', 700, 140, 260, 64, 'bx', 'OrderHealthChecker', 'healthCheck()', sub_id='hc-s', mono=True)}
{box(P, 'pubr', 700, 250, 260, 64, 'bx', 'ExternalApiPublisher', 'masks headers · caps payloads', mono=True)}
{box(P, 'client', 700, 360, 260, 64, 'bx', 'ChenileExternalClient', 'outbound third-party calls', mono=True)}
<g id="{P}-topics"><rect class="pub" x="1010" y="230" width="240" height="110" rx="10"/>
<text class="ttl" x="1130" y="254" text-anchor="middle" dominant-baseline="central">topics</text>
<text class="mono" x="1024" y="284" id="{P}-t1">external.api.inbound</text>
<text class="mono" x="1024" y="308" id="{P}-t2">external.api.outbound</text></g>
{box(P, 'third', 1010, 380, 240, 56, 'src', 'third-party API', 'https://partner.example', mono=True)}
<path class="cn" d="M280 82 L305 82 L305 120 L328 120" marker-end="url(#{P}ar)"/>
<line class="cn" x1="640" y1="72" x2="698" y2="72" marker-end="url(#{P}ar)"/>
<path class="cn" d="M640 140 L670 140 L670 172 L698 172" marker-end="url(#{P}ar)"/>
<path class="cn" d="M280 232 L305 232 L305 262 L328 262" marker-end="url(#{P}ar)"/>
<line class="cn" x1="485" y1="294" x2="485" y2="338" marker-end="url(#{P}ar)"/>
<line class="cn" x1="640" y1="282" x2="698" y2="282" marker-end="url(#{P}ar)"/>
<path class="cn" d="M960 282 L985 282 L985 285 L1008 285" marker-end="url(#{P}ar)"/>
<path class="cn" d="M640 380 L670 380 L670 392 L698 392" marker-end="url(#{P}ar)"/>
<line class="cn" x1="960" y1="408" x2="1008" y2="408" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M830 360 L830 330 L985 330 L985 310 L1008 310" marker-end="url(#{P}ar)"/>
'''
js = r'''
function hot(id,on){$(id).classList.toggle('hot',on);}
function labels(){['e1','e2','e3','e4','e5','t1','t2'].forEach(k=>hot('{P}-'+k,false));$('{P}-hc-s').textContent='healthCheck()';}
function build(){
  const audit=S.show==='audit',down=S.health==='down',s=[];
  if(!audit){
    s.push({t:'The console comes with the jar',f:['{P}-ui'],seg:['M155 40 L155 114'],hh:'chenile-admin-ui',h:[['served at','/chenile/admin','new'],['deployment','none: it is a dependency'],['reads','Chenile\'s own info endpoints']],ph:'pom.xml',
      p:'<dependency>\n  <groupId>org.chenile</groupId>\n  <artifactId>chenile-admin-ui</artifactId>\n</dependency>',
      d:'Add one dependency and the deployable serves a React console from the same JVM. It needs no configuration because it only reads endpoints every Chenile deployable already has.'});
    s.push({t:'What is deployed here?',f:['{P}-info','{P}-cfg'],seg:['M280 82 L305 82 L305 120 L330 120','M640 72 L700 72'],ui:()=>hot('{P}-e1',true),hh:'GET /info',h:[['monolithName','orders-app'],['versions','Chenile modules and their versions'],['services','orderService, issueService, …','new'],['per operation','name, url, method']],ph:'Info',
      p:'{ "monolithName": "orders-app",\n  "version": "1.4.0",\n  "services": [\n    { "name": "orderService",\n      "operations": [\n        { "name": "save", "url": "/order",\n          "method": "POST" }, … ] }, … ] }',
      d:'/info lists every service in the deployable with its operations, URLs and methods, plus the versions of the modules it was built with. It is the answer to "what is actually running here?"'});
    s.push({t:'How is a service wired?',f:['{P}-info','{P}-cfg'],seg:['M640 72 L700 72'],ui:()=>hot('{P}-e2',true),hh:'GET /service-info/orderService',h:[['returns','ChenileServiceDefinition','new'],['includes','operations, params, interceptors'],['and','serviceSelector, trajectories, mock']],ph:'Why it matters',
      p:'Everything the pipeline will do for a call\nis in the definition: which interceptors\nrun, which body type selector, which\nservice selector and trajectory overrides.\n\nDebugging starts here, not in the code.',
      d:'/service-info returns the full definition Chenile built at startup: each operation\'s parameters and interceptors, the selectors and the trajectory overrides. It shows exactly what the pipeline will do for a call.'});
    s.push({t:down?'Is it healthy? No':'Is it healthy?',f:['{P}-info','{P}-hc'],bad:down,seg:['M640 140 L670 140 L670 172 L700 172'],ui:()=>{hot('{P}-e3',true);$('{P}-hc-s').textContent=down?'healthy: false':'healthy: true';},hh:'GET /health-check/orderService',h:[['checker','orderHealthChecker','','healthCheckerName'],['healthy',down?'false':'true','new'],['statusCode',down?'503':'200'],['message',down?'database unreachable':'OK','new'],['no checker','404: not configured']],ph:'OrderHealthChecker',
      p:'public class OrderHealthChecker\n        implements HealthChecker {\n  public HealthCheckInfo healthCheck() {\n    HealthCheckInfo info = new HealthCheckInfo();\n    info.healthy = repository.ping();\n    info.statusCode = info.healthy ? 200 : 503;\n    info.message = info.healthy ? "OK"\n        : "database unreachable";\n    return info;\n  }\n}',
      d:down?'The service\'s own checker reports what it knows: here its database is unreachable. Each service answers for itself, so the console shows which service is unwell rather than just that the process is up.':'Each service can name a health checker bean. It checks what that service depends on and reports healthy, a status code and a message.'});
    s.push({t:'Workflows and the registry',f:['{P}-info'],seg:['M640 140 L670 140'],ui:()=>{hot('{P}-e4',true);hot('{P}-e5',true);},hh:'More endpoints',h:[['/issue/info/state-diagram','PNG of the flow','new'],['/issue/info/allowed-actions','for a state'],['/issue/info/test-cases','generated test paths'],['/serviceregistry','every service in the ecosystem','','when the registry is hosted']],ph:'Seen, not described',
      p:'The console renders workflow diagrams,\ntest-case diagrams and the ecosystem\'s\nservice catalog from these endpoints, so\nwhat you look at is what is deployed.',
      d:'For workflow services the console draws the state diagram and test-case diagrams from the service\'s own info endpoints, and when the deployable hosts the service registry it shows every service in the ecosystem.'});
  } else {
    s.push({t:'A partner calls an external-facing operation',f:['{P}-partner','{P}-log'],seg:['M155 190 L155 264','M280 232 L305 232 L305 262 L330 262'],hh:'Inbound',h:[['caller','a third party'],['operation','partnerService.order'],['marked','@ExternalApi','new','every operation of the controller'],['log-output','notes the start time','new']],ph:'PartnerController',
      p:'@RestController\n@ChenileController(value = "partnerService",\n    serviceName = "_partnerService_")\n@ExternalApi\npublic class PartnerController\n        extends ControllerSupport { … }',
      d:'Traffic across a third-party boundary needs a durable record. The operation is marked @ExternalApi; nothing else changes in the code.'});
    s.push({t:'The call runs; the outermost interceptor records it',f:['{P}-svc','{P}-log'],seg:['M485 294 L485 340','M485 340 L485 294'],hh:'LogRecord',h:[['service · operation','partnerService · order'],['protocol','HTTP','','x-chenile-entry-point'],['success, response','true, the payload','new'],['duration','from the start time'],['direction','INBOUND']],ph:'LogOutput',
      p:'protected void doPostProcessing(ChenileExchange e) {\n  LogRecord record = makeLogRecord(e);\n  if (e.getLogWriter() != null)\n    e.getLogWriter().write(record);\n  publishExternalApiRecord(e, record);\n}',
      d:'log-output is the first interceptor in the chain, so its post-processing runs last and sees the finished response, success or failure, and how long it took.'});
    s.push({t:'Sensitive parts are masked, then published',f:['{P}-pubr','{P}-topics'],seg:['M640 282 L700 282','M960 282 L985 282 L985 285 L1010 285'],ui:()=>hot('{P}-t1',true),hh:'ExternalApiPublisher',h:[['Authorization','****','new','masked-headers'],['payloads','cut at 64 KB','','max-payload-bytes'],['publisher','pubsub','','or none: just a log line'],['topic','external.api.inbound','new']],ph:'chenile.properties',
      p:'chenile.external-api.logging.enabled=true\nchenile.external-api.logging.publisher=pubsub\nchenile.external-api.logging.inbound-topic=external.api.inbound\nchenile.external-api.logging.outbound-topic=external.api.outbound\nchenile.external-api.logging.max-payload-bytes=65536\nchenile.external-api.logging.masked-headers=Authorization',
      d:'Before the record leaves, configured headers are masked and large bodies are truncated. It is published as a structured message, so audit and analytics consume it separately from application logs.'});
    s.push({t:'Outbound calls are recorded the same way',f:['{P}-client','{P}-third','{P}-topics'],seg:['M640 380 L670 380 L670 392 L700 392','M960 408 L1010 408','M830 360 L830 330 L985 330 L985 310 L1010 310'],ui:()=>hot('{P}-t2',true),hh:'ChenileExternalClient',h:[['call','POST https://partner.example/orders'],['direction','OUTBOUND','new'],['topic','external.api.outbound','new'],['Chenile to Chenile','not this: use proxies']],ph:'In the service',
      p:'Ack ack = externalClient.exchange(\n    ExternalApiRequest.of("partner", "placeOrder",\n        "https://partner.example/orders",\n        HttpMethod.POST, order, Ack.class));\n\n// request, response, status and timing\n// go to external.api.outbound',
      d:'When the service itself calls a third party, it goes through ChenileExternalClient, which records the request and response the same way and publishes them to the outbound topic. Calls between Chenile services use proxies instead.'});
  }
  return s;
}
'''
html = build(P,
 "  Animated schematic: operations. chenile-admin-ui (served at /chenile/admin) reads infoService (info-service.json):\n  GET /info (Info), /service-info/{service} (ChenileServiceDefinition), /health-check/{service} (HealthChecker bean,\n  HealthCheckInfo; 404 HEALTH_CHECKER_NOT_CONFIGURED), workflow /{svc}/info/*, /serviceregistry. External API logging:\n  LogOutput builds a LogRecord in post-processing and publishes it for @ExternalApi operations (masked headers, max payload);\n  ChenileExternalClient records outbound calls.",
 'Operations: inspect a running system, audit what crosses the boundary',
 'Every Chenile deployable has built-in info endpoints. The admin console, served from the same JVM, lists the services and operations, shows how each service is wired, runs each service\'s own health checker, and draws workflow diagrams and the service registry. A second view shows external API logging: calls to @ExternalApi operations and calls made through ChenileExternalClient are recorded by the outermost interceptor, masked and published to audit topics.',
 '0 10 1280 450', svg,
 [('show', 'show', [('console', 'admin console'), ('audit', 'external API audit')]),
  ('health', 'health', [('ok', 'healthy'), ('down', 'unhealthy')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'operations-schematic.html'), 'w').write(html)
print(len(html))
