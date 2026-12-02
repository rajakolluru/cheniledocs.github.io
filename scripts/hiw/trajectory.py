import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='tj'
svg=f'''
{box(P,'client',30,60,150,64,'src','Client','POST /quote',mono=True)}
{box(P,'hwy',220,60,190,64,'acc','chenile-highway','copy x- headers')}
{box(P,'map',450,60,200,64,'bx','trajectory mapper','tenant acme → pricing-v2',sub_id='map-s',mono=True)}
{box(P,'pol',690,60,200,64,'acc','policies','every interceptor sees it')}
{box(P,'csr',930,60,320,64,'acc','constructServiceReference','mock › trajectory › selector › default')}
{box(P,'def',930,190,150,64,'bx','PricingServiceImpl','pricingService',mono=True)}
{box(P,'v2',1100,190,150,64,'bx','PricingServiceV2','pricing-v2 only',mono=True)}
<rect x="430" y="300" width="440" height="190" rx="12" fill="none" stroke="#f89038" stroke-opacity=".45" stroke-dasharray="7 5"/>
<text class="grp" x="446" y="292">cconfig · module "pricing" · later layers win</text>
{box(P,'c1',450,320,195,44,'bx','pricing.json','discount 5%',mono=True)}
{box(P,'c2',660,320,195,44,'bx','acme/pricing.json','currency INR',mono=True)}
{box(P,'c3',450,380,195,44,'bx','pricing-v2/pricing.json','discount 8%',mono=True)}
{box(P,'c4',660,380,195,44,'bx','acme/pricing-v2/…','(none)',mono=True)}
<text class="mono" x="650" y="462" text-anchor="middle" id="{P}-cres">effective: discount 5%</text>
{box(P,'proxy',930,330,320,64,'bx','inventory proxy','x-chenile-trajectory-id travels')}
<rect x="920" y="430" width="340" height="110" rx="12" fill="none" stroke="#4fd1c5" stroke-opacity=".55" stroke-dasharray="7 5"/>
<text class="grp" x="936" y="422">inventory · another deployable</text>
{box(P,'inv',932,452,158,64,'bx','InventoryServiceImpl','default',mono=True)}
{box(P,'inv2',1100,452,150,64,'bx','ReserveV2','its own override',mono=True)}
<line class="cn" x1="180" y1="92" x2="218" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="410" y1="92" x2="448" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="650" y1="92" x2="688" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="890" y1="92" x2="928" y2="92" marker-end="url(#{P}ar)"/>
<path class="cn" d="M1005 124 L1005 188" marker-end="url(#{P}ar)"/>
<path class="cn" d="M1175 124 L1175 188" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M930 222 L880 222 L880 342 L857 342" marker-end="url(#{P}ar)"/>
<path class="cn" d="M1090 254 L1090 328" marker-end="url(#{P}ar)"/>
<path class="cn" d="M1010 394 L1010 450" marker-end="url(#{P}ar)"/>
<path class="cn" d="M1175 394 L1175 450" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M920 500 L380 500 L380 560 L20 560 L20 92 L28 92" marker-end="url(#{P}ar)"/>
<text class="mono" x="200" y="552" text-anchor="middle">the quote, built by the chosen beans and values</text>
<text class="mono" x="310" y="146" text-anchor="middle" id="{P}-hdr">no trajectory</text>
'''
js=r'''
function tr(){return S.src==='none'?null:'pricing-v2';}
function labels(){const t=tr();
  $('{P}-hdr').textContent=S.src==='none'?'no trajectory':S.src==='header'?'x-chenile-trajectory-id: pricing-v2':'x-chenile-tenant-id: acme';
  $('{P}-map-s').textContent=S.src==='tenant'?'tenant acme → pricing-v2':'(not needed)';
  $('{P}-cres').textContent='effective: discount '+(t?'8%':'5%')+(S.src==='tenant'?' · currency INR':'');}
function build(){
  const src=S.src,t=tr(),s=[];
  const reqHdrs=src==='header'?[['x-chenile-trajectory-id','pricing-v2','new']]:src==='tenant'?[['x-chenile-tenant-id','acme','new']]:[['(no trajectory header)','']];
  s.push({t:'A request arrives',f:['{P}-client'],seg:['M180 92 L220 92'],hh:'Request headers',h:reqHdrs,ph:'Where a trajectory comes from',
    p:src==='header'?'POST /quote\nx-chenile-trajectory-id: pricing-v2\n\nA test harness, a canary router or an\nexperiment assigner set the header.':src==='tenant'?'POST /quote\nx-chenile-tenant-id: acme\n\nNo trajectory in the request: it will\nbe derived from the tenant.':'POST /quote\n\nNo trajectory: everything takes the\nmain path.',
    d:src==='none'?'A plain request with no trajectory. Watch which beans and values it gets, then switch the source above to see the same request take another path.':src==='header'?'The caller names a trajectory in a header. A trajectory is just a name; what it changes is declared elsewhere, by each service and each configuration that cares.':'The caller only says who it is. Acme has been mapped to its own trajectory, so the trajectory will be worked out from the tenant.'});
  s.push({t:'x- headers become the request context',f:['{P}-hwy'],seg:['M180 92 L220 92','M220 92 L410 92'],hh:'ContextContainer',h:src==='none'?[['x-chenile-trajectory-id','(empty)']]:src==='header'?[['x-chenile-trajectory-id','pricing-v2','new']]:[['x-chenile-tenant-id','acme','new']],ph:'validateCopyHeaders',
    p:'every x- header of the request\n  → the exchange\n  → the request context (ContextContainer)\n\nx-p- headers are refused: they are\nreserved for the server.',
    d:'The trajectory is an ordinary x- header, so it is copied into the request context with the others. From here any part of the request can read it: interceptors, the service, configuration lookups and outgoing calls.'});
  if(src==='tenant'){
    s.push({t:'A pre-processor maps the tenant to a trajectory',f:['{P}-map'],seg:['M410 92 L450 92'],hh:'Headers after mapping',h:[['x-chenile-tenant-id','acme'],['x-chenile-trajectory-id','pricing-v2','new','set on the exchange and the context']],ph:'Your interceptor (a pre-processor)',
      p:'class TenantTrajectoryMapper\n    extends BaseChenileInterceptor {\n  protected void doPreProcessing(\n      ChenileExchange exchange) {\n    String t = trajectories.get(tenant(exchange));\n    if (t == null) return;\n    HeaderUtils.setTrajectoryId(\n        exchange.getHeaders(), t);\n    contextContainer.setTrajectory(t);\n  }\n}\nchenile.pre.processors=tenantTrajectoryMapper',
      d:'Any criterion can choose the trajectory: a tenant, a region, a user group, a percentage of traffic. A pre-processor runs before the service is chosen, so it can set the trajectory for the rest of the request. Here acme is mapped to pricing-v2.'});
  }
  s.push({t:'Policies can act on it',f:['{P}-pol'],seg:[src==='tenant'?'M650 92 L690 92':'M410 92 L690 92'],hh:'In any interceptor',h:[['trajectory',t||'(none)',t?'new':''],['examples','tag logs and metrics, stricter validation, a different rate']],ph:'Reading it',
    p:'String trajectory =\n    contextContainer.getTrajectory();\n\n// or from the exchange headers:\nHeaderUtils.getTrajectoryId(\n    exchange.getHeaders());',
    d:'Because the trajectory travels as a header, every policy in the pipeline can see it. Tagging logs and metrics with it is what turns a trajectory into an experiment you can measure; a policy can also behave differently for the trajectory under test.'});
  s.push({t:t?'The service is swapped for the trajectory':'The default service is used',f:['{P}-csr',t?'{P}-v2':'{P}-def'],seg:['M890 92 L930 92',t?'M1175 124 L1175 190':'M1005 124 L1005 190'],hh:'Service reference',h:[['service id','pricingService'],['trajectory override',t?'pricingServiceV2':'none',t?'new':''],['bean used',t?'PricingServiceV2':'PricingServiceImpl','new']],ph:'Declared by the service that owns it',
    p:'@Bean PricingService pricingService() {\n  return new PricingServiceImpl();\n}\n\n@Bean @ConditionalOnTrajectory(\n    id = "pricing-v2", service = "pricingService")\nPricingService pricingServiceV2() {\n  return new PricingServiceV2();\n}',
    d:t?'The trajectory overrides pricingService with pricingServiceV2. The contract, the URL and every policy stay the same; only the bean behind them changes, and only for this trajectory. The jar that owns the service declares its variants, so a team can ship a variant without touching anyone else.':'With no trajectory, the service\'s own bean serves the request. A trajectory with no override for pricingService would land here too.'});
  s.push({t:'Configuration is layered by trajectory',f:['{P}-c1','{P}-c2','{P}-c3','{P}-c4'].filter(x=>x!=='{P}-c4'),seg:['M930 222 L880 222 L880 342 L857 342'],hh:'cconfig.value("pricing", "discount")',h:[['pricing.json','5%'],['acme/pricing.json',src==='tenant'?'currency INR':'(not read)',src==='tenant'?'new':''],['pricing-v2/pricing.json',t?'8%':'(not read)',t?'new':''],['effective','discount '+(t?'8%':'5%'),'new']],ph:'Layers, lowest to highest',
    p:'1  <base>/pricing.json\n2  <base>/<tenant>/pricing.json\n3  <base>/<trajectory>/pricing.json\n4  <base>/<tenant>/<trajectory>/pricing.json\n\nJSON objects deep-merge; later layers\nwin. The database store keeps a\ntrajectoryId on each row the same way.',
    d:'The same request reads its configuration through cconfig, which layers the trajectory on top of the base and the tenant. An experiment can therefore change a value, not just code: here pricing-v2 raises the discount to 8% and nothing else.'});
  s.push({t:'Outgoing calls carry the trajectory',f:['{P}-proxy'],seg:['M1090 254 L1090 330'],hh:'Remote call',h:[['x-chenile-trajectory-id',t||'(none)',t?'new':'','copied from the context'],['x-chenile-tenant-id',src==='tenant'?'acme':'(none)']],ph:'Proxies forward x- headers',
    p:'inventoryService.reserve(items)\n  → proxy → HTTP to the inventory\n    deployable, with every x- header\n\nLocal proxies keep the same context;\nevents and process work carry x- headers too.',
    d:'When the pricing service calls inventory through a Chenile proxy, the x- headers go with it. The whole call tree takes the same trajectory, across deployables.'});
  s.push({t:t?'The next service applies its own override':'The next service takes its main path',f:[t?'{P}-inv2':'{P}-inv'],seg:[t?'M1175 394 L1175 452':'M1010 394 L1010 452'],hh:'inventory deployable',h:[['service id','inventoryService'],['override for pricing-v2',t?'reserveV2 (its own)':'—',t?'new':''],['bean used',t?'ReserveV2':'InventoryServiceImpl','new']],ph:'Each service decides for itself',
    p:'// in the inventory service\'s own jar\n@Bean @ConditionalOnTrajectory(\n    id = "pricing-v2", service = "inventoryService")\nInventoryService reserveV2() { … }\n\n// a service with no override for the\n// trajectory simply uses its default',
    d:t?'Inventory has its own override for pricing-v2, declared in its own jar, so it swaps too. A service that knows nothing about the trajectory keeps its default: a trajectory spans services without forcing every one of them to care.':'With no trajectory, inventory uses its default bean as well.'});
  s.push({t:'Same contract, a different path',f:['{P}-client'],back:true,seg:['M920 500 L380 500 L380 560 L20 560 L20 92 L30 92'],hh:'What changed',h:[['pricing',t?'PricingServiceV2':'PricingServiceImpl'],['discount',t?'8%':'5%'],['inventory',t?'ReserveV2':'InventoryServiceImpl'],['URL, contract, policies','unchanged']],ph:'Compare',
    p:'no trajectory   → main path\npricing-v2      → V2 pricing, 8%,\n                  ReserveV2\nunknown id      → main path\n                  (it falls through)',
    d:'One header changed the beans and the values along the whole path, while the URL, the contract and the policies stayed the same. Remove the header, or map the tenant elsewhere, and the experiment is over. An unknown trajectory id falls through to the main path, so check ids at the edge.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: a Chenile trajectory. x-chenile-trajectory-id (set by the caller, or derived by a pre-processor from\n  the tenant or region) is copied into the request context; every interceptor can read it; ConstructServiceReference swaps\n  the service bean for the trajectory's override (@ConditionalOnTrajectory or trajectory JSON), after mock and before the\n  ServiceSelector; cconfig layers <trajectory>/ resources (and trajectoryId rows) over base and tenant; proxies forward x-\n  headers so the next deployable applies its own overrides. Source of truth: chenile-core (HeaderUtils,\n  ConstructServiceReference, ChenileTrajectoryInitializer, TrajectoryPostprocessor), cconfig (ResourceSupport,\n  CconfigClientImpl), chenile-proxies (HttpInvoker).",
 'A trajectory: one header that changes beans and values along a whole request',
 'A quote request arrives with a trajectory named pricing-v2, either in a header or derived from the tenant by a pre-processor. The trajectory is copied into the request context, where every policy can see it. The service reference step swaps the pricing service for its pricing-v2 variant; configuration lookups layer the pricing-v2 values over the base and tenant ones; and the call to the inventory service carries the header, so inventory applies its own override. Without a trajectory, every step takes the main path.',
 '0 10 1280 570', svg,
 [('src','trajectory from',[('header','a header'),('tenant','the tenant (acme)'),('none','none')])], js)
html=html.replace("function show(k){","function show(k){labels();")
open(os.path.join(HERE, '..', '..', '_includes', 'trajectory-schematic.html'), 'w').write(html)
print(len(html))
