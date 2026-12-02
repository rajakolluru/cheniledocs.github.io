import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'pp'
ROWS = [
    ('log', 'log-output', 'a LogRecord; @ExternalApi calls are published'),
    ('grb', 'generic-response-builder', 'wraps the result in a GenericResponse, on the way back'),
    ('exh', 'exception-handler', 'chenile.exception.handler · translates message codes'),
    ('vch', 'validate-copy-headers', 'request id · x- headers → context · x-p- → 403'),
    ('pre', 'pre-processors', 'chenile.pre.processors · every service in the deployable'),
    ('tcs', 'transformation-class-selector', 'body type: the input class, or a body type selector'),
    ('trf', 'transformers', 'chenile.transformers · JSON by default'),
    ('csr', 'construct-service-reference', 'mock › trajectory › service selector › default bean'),
    ('pst', 'post-processors', 'chenile.post.processors'),
    ('ops', 'operation interceptors', '@InterceptedBy on the operation'),
    ('svs', 'service interceptors', '@InterceptedBy on the service'),
    ('inv', 'service-invoker', 'binds BODY, HEADER, HEADERS, MULTI_PART'),
]
Y0, DY, H = 40, 38, 30
def ry(k): return Y0 + k * DY
def rc(k): return ry(k) + H // 2
rows = ''
for k, (gid, title, note) in enumerate(ROWS):
    cls = 'acc' if gid in ('vch', 'trf', 'csr', 'inv') else 'bx'
    rows += box(P, gid, 330, ry(k), 380, H, cls, title)
    rows += f'<text class="mono" x="728" y="{rc(k)}" dominant-baseline="central">{note}</text>'
    if k < len(ROWS) - 1:
        rows += f'<line class="cn" x1="520" y1="{ry(k) + H}" x2="520" y2="{ry(k + 1) - 1}" marker-end="url(#{P}ar)"/>'
svg = f'''
<text class="grp" x="330" y="30">chenile-highway (chenile-core.xml)</text>
{box(P, 'caller', 30, 50, 250, 64, 'src', 'POST /order', 'HTTP · JSON body', sub_id='caller-s', mono=True)}
{box(P, 'entry', 30, 190, 250, 64, 'svc', 'ChenileEntryPoint', 'built by HttpEntryPoint', sub_id='entry-s', mono=True)}
<line class="cn" x1="155" y1="114" x2="155" y2="188" marker-end="url(#{P}ar)"/>
<path class="cn" d="M280 222 L295 222 L295 {rc(0)} L328 {rc(0)}" marker-end="url(#{P}ar)"/>
{rows}
{box(P, 'svc', 900, 520, 340, 64, 'pub', 'OrderServiceImpl', 'save(Order order)', mono=True)}
<path class="cn" d="M520 {ry(11) + H} L520 552 L898 552" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M330 {rc(11)} L310 {rc(11)} L310 {rc(0)} L328 {rc(0)}" marker-end="url(#{P}ar)"/>
<text class="mono" x="40" y="300">the way back (dashed): each</text>
<text class="mono" x="40" y="318">interceptor's post-processing,</text>
<text class="mono" x="40" y="336">innermost first</text>
<path class="cn dash" d="M310 {rc(0)} L300 {rc(0)} L300 150 L220 150 L220 116" marker-end="url(#{P}ar)"/>
<text class="mono" x="900" y="508">a plain class: no HTTP, no headers, no policies</text>
'''
# dot paths
DOWN = lambda a, b: f'M520 {rc(a)} L520 {rc(b)}'
UP = lambda a, b: f'M310 {rc(a)} L310 {rc(b)}'
segs = {
    'call': 'M155 114 L155 190',
    'in': f'M280 222 L295 222 L295 {rc(0)} L330 {rc(0)} L520 {rc(0)}',
    'svc': f'M520 {rc(11)} L520 552 L900 552',
    'home': f'M310 {rc(0)} L300 {rc(0)} L300 150 L220 150 L220 114',
}
js = r'''
const R=%ROWS%;
function rc(k){return %Y0%+k*%DY%+%H2%;}
function down(a,b){return 'M520 '+rc(a)+' L520 '+rc(b);}
function up(a,b){return 'M330 '+rc(a)+' L310 '+rc(a)+' L310 '+rc(b);}
const SEG=%SEGS%;
function ids(a){return a.map(x=>'{P}-'+x);}
function labels(){
  const ev=S.entry==='event';
  $('{P}-caller-s').textContent=ev?'from a Kafka topic':'HTTP · JSON body';
  document.querySelector('#{P}-caller text.ttl').textContent=ev?'orderPlaced event':'POST /order';
  $('{P}-entry-s').textContent=ev?'EventProcessor.handleEvent':'built by HttpEntryPoint';
}
function build(){
  const run=S.run,ev=S.entry==='event',s=[];
  const hdrs=ev?'x-chenile-tenant-id: acme\nx-chenile-event-source: EXTERNAL':'x-chenile-tenant-id: acme\nAuthorization: Bearer …';
  s.push({t:'The call becomes an exchange',f:ids(['caller','entry']),seg:[SEG.call],hh:'ChenileExchange',h:[['service','orderService'],['operation','save'],['headers',ev?'x-chenile-tenant-id, x-chenile-event-source':'x-chenile-tenant-id, Authorization'+(run==='hdr'?', x-p-user':'')],['body',run==='bad'?'{"qty":"two"} (a string)':'{"item":"book","qty":2} (a string)','new']],ph:ev?'EventProcessor.handleEvent':'The request',
    p:ev?'// for every operation subscribed to the event\nChenileExchange exchange = new ChenileExchange();\nexchange.setServiceDefinition(subscriber.serviceDefinition);\nexchange.setOperationDefinition(subscriber.operationDefinition);\nexchange.getHeaders().putAll(headers);\nexchange.setBody(eventPayload);\nchenileEntryPoint.execute(exchange);':'POST /order\n'+hdrs+(run==='hdr'?'\nx-p-user: admin':'')+'\n\n'+(run==='bad'?'{ "item": "book", "qty": "two" }':'{ "item": "book", "qty": 2 }'),
    d:ev?'An event arrives from a topic. EventProcessor finds every operation subscribed to it and builds one exchange for each. From here on, an event and an HTTP call take exactly the same path.':'Spring MVC routes the request to Chenile. The HTTP layer copies the headers and path variables into a ChenileExchange, the one object every interceptor reads and writes. The body is still a string.'});
  s.push({t:'Into the chain: the outer interceptors wait',f:ids(['log','grb','exh']),seg:[SEG.in,down(0,2)],hh:'How the chain nests',h:[['log-output','pre: nothing'],['generic-response-builder','pre: nothing'],['exception-handler','pre: nothing'],['their work','in post-processing, on the way back','new']],ph:'BaseChenileInterceptor.execute',
    p:'doPreProcessing(exchange);\ntry {\n    doContinue(exchange);     // the rest of the chain\n} catch (Throwable e) {\n    exchange.setException(e); // stop going deeper\n} finally {\n    doPostProcessing(exchange);\n}',
    d:'Each interceptor calls the rest of the chain from inside its own execute, so the XML is a nested call stack. The first three do nothing on the way in: they are there to act on the way out, and to catch any exception thrown deeper down.'});
  s.push({t:'Headers are checked and copied',f:ids(['vch']),seg:[down(2,3)],bad:run==='hdr',hh:'validate-copy-headers',h:run==='hdr'?[['x-request-id','generated','new'],['x-p-user','protected header from outside','new'],['result','ErrorNumException 403 · 507','new']]:[['x-request-id','generated if missing','new'],['x-chenile-tenant-id','→ ContextContainer','new'],['x-p-…','none: allowed'],['context','snapshot, restored after the call']],ph:'ValidateCopyHeaders',
    p:'for (String name : exchange.getHeaders().keySet()) {\n  if (name.toLowerCase().startsWith("x-p-"))\n    throw new ErrorNumException(403,\n        ILLEGAL_HEADER.getSubError(), …);  // 507\n  else if (name.toLowerCase().startsWith("x-"))\n    contextContainer.put(name, …);\n}',
    d:run==='hdr'?'x-p- headers are protected: only the server may set them, for example after it has verified who the caller is. One arriving from outside is rejected with 403 before any business code is reached.':'Every request gets a request id. Every x- header (tenant, trajectory, user) is copied into the ContextContainer, so any code in this request can read it without passing it around. x-p- headers are reserved for the server.'});
  if(run==='hdr') return back(s,3,'403','507','Illegal header x-p-user');
  s.push({t:'Deployable-wide pre-processors',f:ids(['pre']),seg:[down(3,4)],hh:'pre-processors-interpolation',h:[['configured in','chenile.pre.processors'],['runs for','every operation of every service here'],['before','the body is typed and the bean chosen'],['example','regionToTrajectoryConverter','','sets the trajectory from the region']],ph:'chenile.properties',
    p:'chenile.pre.processors=regionToTrajectoryConverter\nchenile.post.processors=\n\n# Interpolations expand at run time into the\n# beans listed here. An empty list adds nothing.',
    d:'An interpolation is a placeholder in the chain that expands into the beans named in configuration. Pre-processors run before anything is known about the body or the implementation, so they can still change both: a trajectory set here chooses the implementation two steps later.'});
  s.push({t:'The body gets its type',f:ids(['tcs','trf']),seg:[down(4,6)],bad:run==='bad',hh:'transformation-class-selector · transformers',h:run==='bad'?[['body type','Order','','the operation\'s input'],['jsonTransformer','"two" is not an int','new'],['result','BadRequestException 400 · 516','new']]:[['body type','Order','new','the operation\'s input class'],['selector','none','','or @BodyTypeSelector picks a subclass'],['jsonTransformer','string → Order','new'],['body','Order{item=book, qty=2}','new']],ph:'Picking the type',
    p:'// the operation\'s input class by default;\n// a body type selector can pick another, e.g.\n//  SubclassBodyTypeSelector   "type" field\n//  StmBodyTypeSelector        workflow event\n\nchenile.transformers=jsonTransformer   # default',
    d:run==='bad'?'The JSON transformer cannot turn "two" into a number, so it throws a BadRequestException. The enclosing interceptor catches it and stores it on the exchange; nothing deeper runs.':'The type is chosen first, then the string is turned into that type. A selector can choose per request, which is how one URL accepts different payloads for different workflow events or subclasses.'});
  if(run==='bad') return back(s,6,'400','516','Type of payload passed does not match the operation for orderService.save. Error = …');
  s.push({t:'The implementation is chosen',f:ids(['csr']),seg:[down(6,7)],hh:'construct-service-reference',h:[['x-chenile-mock-mode','not set','','1 · mock bean'],['x-chenile-trajectory-id','not set','','2 · trajectory override'],['serviceSelector','none','','3 · picks a bean per request'],['bean','_orderService_','new','4 · the default']],ph:'Precedence',
    p:'mock mode        → the service\'s mock bean\ntrajectory       → @ConditionalOnTrajectory bean\nservice selector → bean it names (or null)\notherwise        → the configured service bean',
    d:'Only now is the implementation picked, from data in the request. The same operation can run a mock, an experimental variant for one trajectory, or a bean chosen by a selector, with no change to the caller.'});
  s.push({t:'Post, operation and service interceptors',f:ids(['pst','ops','svs']),seg:[down(7,10)],hh:'Policies close to the service',h:[['post-processors','chenile.post.processors'],['operation','@InterceptedBy("orderValidator")','new','this operation only'],['service','security, if configured','','all operations of the service'],['they see','typed body, chosen bean, context']],ph:'OrderController',
    p:'@ChenileController(value = "orderService",\n    serviceName = "_orderService_")\npublic class OrderController\n        extends ControllerSupport {\n  @PostMapping("/order")\n  @InterceptedBy("orderValidator")\n  public ResponseEntity<GenericResponse<Order>>\n      save(HttpServletRequest r,\n           @ChenileParamType(Order.class)\n           @RequestBody String order) {\n    return process("save", r, order);\n  }\n}',
    d:'The last interceptors are the ones attached to this deployable, this operation and this service. By now they see a typed body and the chosen bean, so a validator or an authorization check can look at real fields.'});
  s.push({t:'The pure method runs',f:ids(['inv','svc']),seg:[down(10,11),SEG.svc],bad:run==='err',hh:'service-invoker',h:run==='err'?[['method','save(Order)'],['throws','NotFoundException(1001, "SKU-9")','new'],['result','stored on the exchange','new']]:[['parameters','BODY → Order','','HEADER, HEADERS, MULTI_PART too'],['method','OrderServiceImpl.save(Order)','new'],['returns','Order{id=ORD-1, …}','new']],ph:'OrderServiceImpl',
    p:run==='err'?'public Order save(Order order) {\n  if (!catalog.exists(order.item))\n    throw new NotFoundException(1001,\n        new Object[]{ order.item });\n  …\n}':'public Order save(Order order) {\n  order.id = idGenerator.next();\n  return repository.save(order);\n}\n\n// no HttpServletRequest, no headers,\n// no tenant checks, no try/catch',
    d:run==='err'?'The business code throws an ErrorNumException subclass with its own code. It is caught on the way back and stored on the exchange like any other error.':'The service invoker matches the operation\'s parameters to the method and calls it. The method is plain Java: everything around it happened in the interceptors.'});
  if(run==='err') return back(s,11,'404','1001','Item SKU-9 not found');
  return back(s,11);
}
function back(s,from,code,sub,msg){
  const bad=!!code;
  s.push({t:bad?'On the way back: the message is translated':'On the way back: post-processing',f:ids(['exh']),back:true,bad:bad,seg:[up(from,2)],hh:'exception-handler',h:bad?[['exception','ErrorNumException '+code+' · '+sub],['message key','E'+sub],['locale','Accept-Language'],['description',msg,'new']]:[['exception','none'],['warnings','none to translate'],['interceptors passed','each ran its post-processing']],ph:'messages.properties',
    p:bad?(sub==='1001'?'# the service\'s own bundle\nE1001=Item {0} not found':sub==='507'?'# chenile-core\nE507=Illegal header {0}':'# chenile-core\nE516=Type of payload passed does not match\n     the operation for {0}.{1}. Error = {2}'):'# Errors and warnings carry a code, not text.\n# ChenileExceptionHandler looks up "E" + code\n# in the MessageSource for the caller\'s locale.',
    d:bad?'Errors and warnings carry a number, not text. On the way back the exception handler looks the number up in the message bundles for the caller\'s locale, so every service reports errors the same way, in the caller\'s language.':'Control unwinds through the same interceptors in reverse. Each one\'s post-processing runs, so cross-cutting work on results needs no code in the service.'});
  s.push({t:'The result is wrapped',f:ids(['grb']),back:true,bad:bad,seg:[up(2,1)],hh:'generic-response-builder',h:bad?[['success','false','new'],['code',code,'new','HTTP status too'],['subErrorCode',sub],['errors[0].description',msg]]:[['success','true','new'],['code','200','new','the operation\'s success status'],['warnings','none','','would use the warning status'],['ResponseHeadersAware','headers copied, if the result has any']],ph:'GenericResponse',
    p:bad?'{\n  "success": false,\n  "code": '+code+',\n  "subErrorCode": "'+sub+'",\n  "description": "'+msg+'",\n  "severity": "ERROR",\n  "errors": [ { "code": "'+code+'", "subErrorCode": "'+sub+'", … } ]\n}':'{\n  "success": true,\n  "code": 200,\n  "payload": { "id": "ORD-1", "item": "book", "qty": 2 }\n}',
    d:bad?'The response builder turns the exception into the standard envelope with success false, and sets the HTTP status from the error. A UI or another service reads every Chenile failure the same way.':'The response builder wraps whatever the method returned in a GenericResponse with success true and the operation\'s success status. The method never builds a response itself.'});
  const ev=S.entry==='event';
  s.push({t:ev?'Logged; the exchange returns to EventProcessor':'Logged and returned',f:ids(['log','caller']),back:true,bad:bad,seg:[up(1,0),SEG.home],hh:'log-output',h:[['LogWriter','if the exchange has one'],[ev?'returned to':'HTTP status',ev?'EventProcessor.handleEvent (list of exchanges)':(bad?code:'200'),'new'],['context','restored to the caller\'s','','by validate-copy-headers']],ph:'Same path, every entry point',
    p:'HTTP, events, schedules, file watch,\nproxies and MCP tools all build an exchange\nand run this chain. A policy written once\nas an interceptor applies to all of them.',
    d:ev?'The outermost interceptor runs last. For an event nobody waits for a body: the finished exchange, with its response or error, goes back to EventProcessor.':'The outermost interceptor runs last and the response goes back to the caller as JSON with the status set on the exchange.'});
  return s;
}
'''
js = (js.replace('%ROWS%', repr([r[0] for r in ROWS])).replace('%Y0%', str(Y0)).replace('%DY%', str(DY))
        .replace('%H2%', str(H // 2)).replace('%SEGS%', '{' + ','.join(f"{k}:'{v}'" for k, v in segs.items()) + '}'))
html = build(P,
 "  Animated schematic: the chenile-highway interceptor chain (chenile-core/src/main/resources/org/chenile/core/chenile-core.xml).\n  Every entry point builds a ChenileExchange and runs ChenileEntryPoint. Interceptors extend BaseChenileInterceptor:\n  pre-processing, then the rest of the chain inside try/catch, then post-processing in finally, so the XML is a nested\n  call stack. Variants: a protected x-p- header (403, E507), a body the JSON transformer cannot read (400, E516), and a\n  service that throws its own ErrorNumException.",
 'The Chenile pipeline: one exchange through the interceptor chain',
 'A request or an event becomes a ChenileExchange and goes down the chenile-highway chain: headers are checked and copied to the context, deployable-wide pre-processors run, the body gets its type, the implementation is chosen, operation and service interceptors run, and the service invoker calls a plain Java method. On the way back the exception handler translates messages and the response builder wraps the result in a GenericResponse. Variants show a protected header, an unreadable body and a service error.',
 '0 10 1280 590', svg,
 [('run', 'scenario', [('ok', 'succeeds'), ('bad', 'unreadable body'), ('hdr', 'protected header'), ('err', 'service error')]),
  ('entry', 'entry', [('http', 'HTTP'), ('event', 'event')])], js)
open(os.path.join(HERE, '..', '..', '_includes', 'pipeline-schematic.html'), 'w').write(html)
print(len(html))
