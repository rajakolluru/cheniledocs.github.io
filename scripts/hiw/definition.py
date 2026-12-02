import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='df'
api_lines=['public interface OrderService {','  Order save(Order order);','}','public class Order { … }']
api_txt=''.join(f'<text class="mono" x="266" y="{122+i*20}" xml:space="preserve">{t}</text>' for i,t in enumerate(api_lines))
svg=f'''
<g id="{P}-api"><rect class="acc" x="250" y="60" width="330" height="190" rx="8"/>
<text class="ttl" x="266" y="84">order-api</text>
<text class="sub" x="266" y="102">what consumers depend on</text>
{api_txt}
<text class="mono hot" x="266" y="232">contract only: no Spring, no transport</text></g>
<rect x="630" y="40" width="630" height="420" rx="12" fill="none" stroke="#f89038" stroke-opacity=".5" stroke-dasharray="7 5"/>
<text class="grp" x="646" y="64">order-service · what nobody depends on</text>
{box(P,'consumer',30,250,170,70,'src','invoice-service','a consumer')}
<g id="{P}-ctl"><rect class="bx" x="660" y="90" width="260" height="62" rx="6"/><text class="ttl" x="790" y="112" text-anchor="middle" dominant-baseline="central" id="{P}-ctlt">OrderController</text><text class="mono" x="790" y="131" text-anchor="middle" dominant-baseline="central" id="{P}-ctls">@RestController + @ChenileController</text></g>
<text class="mono" x="790" y="170" text-anchor="middle" id="{P}-ctln"></text>
{box(P,'hwy',660,190,260,62,'acc','chenile-highway','via ControllerSupport',sub_id='hwys',mono=True)}
{box(P,'csr',660,290,260,62,'acc','which bean serves it?','mock › trajectory › selector › default')}
{box(P,'impl',970,190,260,62,'svc','OrderServiceImpl','bean _orderService_',mono=True)}
{box(P,'alt',970,300,260,62,'alt','T1OrderService','@ConditionalOnTrajectory t1',mono=True)}
<text class="mono" x="1100" y="390" text-anchor="middle">both implement OrderService</text>
<path class="cn dash" d="M200 270 L225 270 L225 155 L248 155" marker-end="url(#{P}ar)"/>
<text class="mono" x="40" y="236">compiles against</text>
<path class="cn" id="{P}-cin" d="M200 300 L610 300 L610 121 L658 121" marker-end="url(#{P}ar)"/>
<path class="cn dash" id="{P}-cdirect" d="M610 221 L658 221" marker-end="url(#{P}ar)"/>
<text class="mono" x="300" y="292" id="{P}-calllbl">calls the operation</text>
<line class="cn" id="{P}-cdown" x1="790" y1="152" x2="790" y2="188" marker-end="url(#{P}ar)"/>
<line class="cn" x1="790" y1="252" x2="790" y2="288" marker-end="url(#{P}ar)"/>
<path class="cn" d="M920 315 L945 315 L945 221 L968 221" marker-end="url(#{P}ar)"/>
<path class="cn" d="M920 331 L968 331" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1230 221 L1248 221 L1248 440 L115 440 L115 322" marker-end="url(#{P}ar)"/>
'''
js=r'''
const DEF={
  rest:{t:'OrderController',s:'@RestController + @ChenileController',n:'',h:'via ControllerSupport',call:'calls the operation'},
  pure:{t:'OrderController',s:'@ChenileController only',n:'read at startup · not in the request path',h:'ChenileEntryPoint, directly',call:'proxy or event only'},
  json:{t:'order-service.json',s:'JSON service definition · no class',n:'read at startup · not in the request path',h:'HttpEntryPoint, directly',call:'calls the operation'}
};
function labels(){const d=DEF[S.def],rest=S.def==='rest';
  $('{P}-ctlt').textContent=d.t;$('{P}-ctls').textContent=d.s;$('{P}-ctln').textContent=d.n;$('{P}-hwys').textContent=d.h;$('{P}-calllbl').textContent=d.call;
  $('{P}-ctl').style.opacity=rest?1:.38;['{P}-cin','{P}-cdown'].forEach(id=>$(id).style.opacity=rest?1:.2);$('{P}-cdirect').style.opacity=rest?.25:1;}
function build(){
  const t1=S.traj==='t1',s=[];
  const bean=t1?'t1OrderService':'_orderService_',cls=t1?'T1OrderService':'OrderServiceImpl',box=t1?'{P}-alt':'{P}-impl';
  s.push({t:'The contract is its own module',f:['{P}-api'],seg:['M200 270 L225 270 L225 155 L250 155'],hh:'Modules',h:[['order-api','interface + model','','published'],['order-service','implementation','','deployed'],['invoice-service depends on','order-api only','new']],ph:'invoice-service pom.xml',
    p:'<dependency>\n  <groupId>com.acme</groupId>\n  <artifactId>order-api</artifactId>\n</dependency>\n<!-- never order-service -->',
    d:'Consumers compile against the definition: the service interface and its model. It holds no implementation, no Spring and no transport, so it changes only when the contract does.'});
  s.push({t:'The implementation is a plain class',f:['{P}-impl','{P}-alt'],seg:['M580 155 L605 155 L605 221 L630 221 L970 221'],hh:'Beans',h:[['_orderService_','OrderServiceImpl','','default'],['t1OrderService','T1OrderService','','trajectory t1']],ph:'OrderConfiguration',
    p:'@Bean OrderService _orderService_() {\n  return new OrderServiceImpl();\n}\n@Bean @ConditionalOnTrajectory(id = "t1",\n                               service = "orderService")\nOrderService t1OrderService() {\n  return new T1OrderService();\n}',
    d:'OrderServiceImpl is a POJO that implements OrderService and holds only business logic. A second implementation can sit beside it; @ConditionalOnTrajectory registers it as the bean for trajectory t1 of the logical service orderService.'});
  const rest=S.def==='rest',pure=S.def==='pure';
  s.push({t:'A consumer calls the operation',f:['{P}-consumer'].concat(rest?['{P}-ctl']:['{P}-hwy']),seg:[rest?'M200 300 L610 300 L610 121 L660 121':'M200 300 L610 300 L610 221 L660 221'],hh:'Request',h:[['x-chenile-tenant-id','acme']].concat(t1?[['x-chenile-trajectory-id','t1','new','picks the trajectory']]:[]),ph:'How invoice-service calls it',
    p:pure?'OrderService orders = proxyBuilder.buildProxy(\n    OrderService.class, "orderService", headerCopier);\norders.save(order);   // in process\n\n(or an event the operation subscribes to;\n no HTTP route exists for this service)'
          :'OrderService orders = proxyBuilder.buildProxy(\n    OrderService.class, "orderService", headerCopier);\norders.save(order);\n\n(or plain HTTP: POST /order)',
    d:pure?'A service defined by a @ChenileController alone has no HTTP route, so callers reach it through a proxy in the same deployable, an event or a message. invoice-service holds only the OrderService interface and never sees the implementation.'
          :'invoice-service holds only the OrderService interface. A Chenile proxy implements it and carries the call, in process or over HTTP; invoice-service cannot tell which, and never sees the implementation.'});
  if(rest){
  s.push({t:'The controller receives, then hands over',f:['{P}-ctl','{P}-hwy'],seg:['M790 152 L790 190'],hh:'Service definition',h:[['id','orderService'],['serviceName','_orderService_'],['operation','save']],ph:'OrderController',
    p:'@RestController\n@ChenileController(value = "orderService",\n    serviceName = "_orderService_",\n    healthCheckerName = "orderHealthChecker")\npublic class OrderController extends ControllerSupport {\n  @PostMapping("/order")\n  public ResponseEntity<…> save(HttpServletRequest r,\n      @RequestBody Order order) {\n    return process(r, order);\n  }\n}',
    d:'This is the @RestController form: the class defines the service and is also the entry point for HTTP calls, so a request over HTTP enters this method, which hands it to Chenile with process(...). It holds no logic. A call through an in-process proxy, an event or a message skips it and enters Chenile directly. Without @RestController, the class would only declare the service and never run.'});
  } else {
    s.push({t:pure?'Straight into Chenile':'HttpEntryPoint takes the call',f:['{P}-hwy'],seg:['M640 221 L664 221'],hh:'Service definition',h:[['id','orderService'],['serviceName','_orderService_'],['operation','save'],['defined by',pure?'@ChenileController (never runs)':'order-service.json','new']],ph:pure?'OrderController':'order-service.json',
      p:pure?'@ChenileController(value = "orderService",\n    serviceName = "_orderService_")\npublic class OrderController {\n  @ChenileOperation\n  public Order save(@ChenileBody Order order) {\n    return order;  // placeholder: never called\n  }\n}'
            :'{\n  "id": "orderService",\n  "name": "_orderService_",\n  "operations": [{\n    "name": "save", "url": "/order",\n    "httpMethod": "POST",\n    "input": "com.acme.order.model.Order"\n  }]\n}',
      d:pure?'The call goes to ChenileEntryPoint directly (an in-process proxy uses LocalProxyInvoker). The @ChenileController was read once, at startup, to learn the operations; nothing in it runs now. The definition and the request flow are fully separate.'
            :'The JSON definition registered POST /order at startup, and Chenile\'s own HttpEntryPoint serves it: it builds the exchange from the request with no controller class in between. Nothing you wrote stands between the caller and the policies.'});
  }
  s.push({t:'Policies run around the call',f:['{P}-hwy'],seg:['M670 221 L910 221'],hh:'Exchange',h:[['interceptors','security, tenancy, logging, …'],['service','orderService'],['operation','save']],ph:'Why it matters',
    p:'Horizontal concerns are interceptors,\nnot code in OrderServiceImpl.\n\nSwapping the implementation keeps\nevery policy as it is.',
    d:'The same chenile-highway runs whichever implementation is chosen, so every implementation is governed the same way.'});
  s.push({t:'Which bean serves this call?',f:['{P}-csr'],seg:['M790 252 L790 290'],hh:'constructServiceReference',h:[['mock mode?','no'],['trajectory?',t1?'t1 → t1OrderService':'none','new'],['service selector?',t1?'(not reached)':'none configured'],['chosen bean',bean,'new']],ph:'Precedence',
    p:'1. mock mode\n2. trajectory override (x-chenile-trajectory-id)\n3. the service\'s ServiceSelector, if any\n4. the default serviceName bean',
    d:'The implementation is resolved per request, after the policies. '+(t1?'The request carries trajectory t1, and t1 has an override for orderService, so T1OrderService serves it.':'With no trajectory, mock mode or selector, the default bean _orderService_ serves it.')});
  s.push({t:cls+' runs',f:[box],seg:t1?['M920 331 L970 331']:['M920 315 L945 315 L945 221 L970 221'],hh:'Invocation',h:[['bean',bean],['method','save(order)']],ph:cls,
    p:t1?'public class T1OrderService implements OrderService {\n  public Order save(Order order) {\n    // the trajectory\'s behaviour\n  }\n}':'public class OrderServiceImpl implements OrderService {\n  public Order save(Order order) {\n    // business logic only\n  }\n}',
    d:t1?'Alternate behaviour without a branch in the code: the trajectory picked a different implementation of the same contract.':'Plain Java, implementing the interface from order-api.'});
  s.push({t:'The consumer gets an Order back',f:['{P}-consumer'],back:true,seg:t1?['M1230 331 L1248 331 L1248 440 L115 440 L115 320']:['M1230 221 L1248 221 L1248 440 L115 440 L115 320'],hh:'Response',h:[['status','200 OK'],['served by',bean]],ph:'Response body',
    p:'{"success":true,"payload":{"id":"O-17", …}}',
    d:'invoice-service sees the same contract either way. Changing, moving or replacing the implementation is invisible to every consumer.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: a Chenile service split into an -api module (interface + model, what consumers depend on)\n  and a -service module (controller, plain implementation, optional trajectory override). A consumer calls the\n  operation, the controller hands over to the chenile-highway, constructServiceReference picks the bean\n  (mock > trajectory > selector > default) and the chosen implementation runs.\n  Source of truth: chenile-core (ControllerSupport, ChenileController, ConstructServiceReference,\n  ConditionalOnTrajectory), chenile-http (TrajectoryPostprocessor), chenile-proxies (ProxyBuilder), bp-service.",
 'One contract in order-api, implementations in order-service',
 'invoice-service compiles against order-api, which holds only the OrderService interface and its model. It calls the save operation; OrderController in order-service hands the request to the chenile-highway, where the policies run; constructServiceReference picks the implementation bean, the default OrderServiceImpl or, for trajectory t1, T1OrderService; the implementation runs and the Order goes back to the consumer.',
 '0 20 1280 460', svg,
 [('def','defined by',[('rest','@RestController + @ChenileController'),('pure','@ChenileController only'),('json','JSON definition')]),('traj','trajectory',[('none','none'),('t1','x-chenile-trajectory-id: t1')])], js)
open(os.path.join(HERE, '..', '..', '_includes', 'definition-schematic.html'), 'w').write(html)
print(len(html))
