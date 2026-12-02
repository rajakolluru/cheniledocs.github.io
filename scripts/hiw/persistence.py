import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'ps'
svg = f'''
{box(P, 'svc', 30, 60, 250, 64, 'svc', 'OrderServiceImpl', 'orderRepository.save(order)', sub_id='svc-s', mono=True)}
{box(P, 'repo', 30, 200, 250, 64, 'bx', 'Spring Data JPA', 'OrderRepository', mono=True)}
<g id="{P}-ent"><rect class="acc" x="330" y="40" width="320" height="250" rx="10"/>
<text class="ttl" x="490" y="64" text-anchor="middle" dominant-baseline="central" id="{P}-ent-t">BaseJpaEntity</text>
<text class="mono" x="346" y="98" id="{P}-f1">id</text>
<text class="mono" x="346" y="124" id="{P}-f2">createdTime · lastModifiedTime</text>
<text class="mono" x="346" y="150" id="{P}-f3">createdBy · lastModifiedBy</text>
<text class="mono" x="346" y="176" id="{P}-f4">tenant</text>
<text class="mono" x="346" y="202" id="{P}-f5">testEntity</text>
<text class="mono" x="346" y="228" id="{P}-f6">version (@Version)</text>
<text class="mono" x="346" y="266">@PrePersist · from the request context</text></g>
{box(P, 'ids', 700, 40, 260, 64, 'bx', 'IDGenerator', 'prefix-requestId-counter', sub_id='ids-s', mono=True)}
{box(P, 'ctx', 700, 140, 260, 64, 'bx', 'ContextContainer', 'user · tenant · test mode', mono=True)}
{box(P, 'ds', 700, 260, 260, 64, 'acc', 'routing DataSource', 'one pool per tenant', mono=True)}
<g id="{P}-db"><rect class="pub" x="1010" y="160" width="240" height="190" rx="10"/>
<text class="ttl" x="1130" y="184" text-anchor="middle" dominant-baseline="central">acme · table orders</text>
<text class="mono" x="1024" y="216" id="{P}-d1">(no row yet)</text>
<text class="mono" x="1024" y="240" id="{P}-d2"></text>
<text class="mono" x="1024" y="264" id="{P}-d3"></text>
<text class="mono" x="1024" y="288" id="{P}-d4"></text>
<text class="mono" x="1024" y="320" id="{P}-d5"></text></g>
<line class="cn" x1="155" y1="124" x2="155" y2="198" marker-end="url(#{P}ar)"/>
<path class="cn" d="M280 232 L305 232 L305 165 L328 165" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="698" y1="72" x2="652" y2="98" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="698" y1="172" x2="652" y2="160" marker-end="url(#{P}ar)"/>
<path class="cn" d="M650 270 L675 270 L675 292 L698 292" marker-end="url(#{P}ar)"/>
<path class="cn" d="M960 292 L985 292 L985 255 L1008 255" marker-end="url(#{P}ar)"/>
<text class="mono" x="30" y="330">the entity extends a Chenile base class;</text>
<text class="mono" x="30" y="348">the service sets only business fields</text>
'''
js = r'''
function hot(id,on){$(id).classList.toggle('hot',on);}
function row(a,b,c,d,e){['d1','d2','d3','d4','d5'].forEach((k,i)=>$('{P}-'+k).textContent=[a,b,c,d,e][i]||'');}
function labels(){
  const k=S.id;
  $('{P}-ent-t').textContent=(k==='str'?'BaseJpaEntity':k==='app'?'BaseJpaGeneratedLongEntity':'BaseJpaLongEntity')+'';
  document.querySelector('#{P}-ids text.ttl').textContent=k==='str'?'IDGenerator':k==='app'?'TypedIdGenerator':'the database';
  $('{P}-ids-s').textContent=k==='str'?'prefix-requestId-counter':k==='app'?'strategy bean "orderId"':'GenerationType.AUTO';
  $('{P}-svc-s').textContent='orderRepository.save(order)';
  for(let i=1;i<=6;i++)hot('{P}-f'+i,false);
  row(S.run==='lock'?'id '+idv()+' · version 3':'(no row yet)');
}
function idv(){return S.id==='str'?'Order-7c1e…-0001':S.id==='app'?'900000017':'42';}
function build(){
  const k=S.id,lock=S.run==='lock',s=[];
  const id=idv();
  if(!lock){
    s.push({t:'The service saves a plain entity',f:['{P}-svc','{P}-repo'],seg:['M155 124 L155 200'],hh:'Order',h:[['item','book','new','business fields only'],['qty','2','new'],['id','null'],['tenant, createdBy, …','null','','not the service\'s job']],ph:'Order.java',
      p:k==='str'?'@Entity\npublic class Order extends BaseJpaEntity {\n  public String item;\n  public int qty;\n}':k==='app'?'@Entity\n@ChenileGeneratedId(strategy = "orderId")\npublic class Order\n    extends BaseJpaGeneratedLongEntity {\n  public String item;\n  public int qty;\n}':'@Entity\npublic class Order extends BaseJpaLongEntity {\n  public String item;\n  public int qty;\n}',
      d:'The entity extends one of Chenile\'s JPA base classes and declares only its business fields. The service sets those and calls an ordinary Spring Data repository.'});
    s.push({t:'Before the insert, the base class fills in the rest',f:['{P}-ent','{P}-ctx'],seg:['M280 232 L305 232 L305 165 L330 165'],ui:()=>{for(let i=2;i<=6;i++)hot('{P}-f'+i,true);},hh:'@PrePersist',h:[['createdTime, lastModifiedTime','now','new'],['createdBy, lastModifiedBy','asha','new','x-chenile-auth-user'],['tenant','acme','new','x-chenile-tenant-id'],['testEntity','false','','x-chenile-test-mode'],['version','0','new','optimistic locking']],ph:'Audit fields, for free',
      p:'@PrePersist @PreUpdate\nvoid initializeIfRequired() {\n  if (createdTime == null) createdTime = new Date();\n  lastModifiedTime = new Date();\n  lastModifiedBy = ctx.get(AUTH_USER_KEY);\n  tenant = ctx.get(TENANT_ID_KEY);\n  testEntity = ctx.isTestMode();\n  …\n}',
      d:'A JPA lifecycle callback in the base class stamps the audit fields from the request context: who, when, which tenant, and whether this is test data. No service writes these by hand, so no service forgets them.'});
    s.push({t:k==='db'?'The id is left to the database':'The id is generated',f:['{P}-ids','{P}-ent'],seg:['M700 72 L650 98'],ui:()=>hot('{P}-f1',true),hh:k==='str'?'IDGenerator.generateID("Order")':k==='app'?'TypedIdGenerator':'GenerationType.AUTO',h:k==='str'?[['prefix','Order','','the class name'],['request id','7c1e…','','x-request-id'],['id',id,'new','same request → same id']]:k==='app'?[['strategy','orderId','','@ChenileGeneratedId'],['bean','TypedIdGenerationStrategy<Long>'],['type check','Long, as the entity needs','','checked before use'],['id',id,'new']]:[['id','null before the insert'],['assigned by','the database','new'],['after save','42','new']],ph:k==='str'?'Deterministic ids':k==='app'?'Your own numbers':'Database ids',
      p:k==='str'?'String.format("%s-%s-%0,4d",\n    prefix, requestId, counter)\n\n// replaying the same request on another\n// machine produces the same ids: useful\n// for systems that replicate by replay':k==='app'?'@Bean("orderId")\nTypedIdGenerationStrategy<Long> orderId() {\n  return new TypedIdGenerationStrategy<>() {\n    public Class<Long> idType() { return Long.class; }\n    public Long generate(TypedIdGenerationRequest r) {\n      return idService.nextId(r.entityType(), …);\n    }\n  };\n}':'// BaseJpaLongEntity / BaseJpaIntegerEntity:\n@Id @GeneratedValue(strategy = AUTO)\n\n// workflow entities keep String ids',
      d:k==='str'?'String ids are built from the entity name, the request id and a counter. The same request replayed on another machine makes the same ids, which is what replicating systems need.':k==='app'?'For numeric ids from your own scheme, the entity names a strategy and a bean of that name generates the id. Chenile checks that the bean exists and produces the type the entity declares.':'With the plain numeric bases the database assigns the id on insert, as in any JPA application. The audit, tenant and version fields still come from Chenile.'});
    s.push({t:'The connection goes to the tenant\'s database',f:['{P}-ds','{P}-db'],seg:['M650 270 L675 270 L675 292 L700 292','M960 292 L985 292 L985 255 L1010 255'],ui:()=>row('id '+id,'item book · qty 2','tenant acme · by asha','created now','version 0'),hh:'INSERT',h:[['DataSource','acme pool','new','routed by tenant'],['row','id '+id+', version 0','new']],ph:'SQL',
      p:'insert into orders\n  (id, item, qty, tenant, created_by,\n   created_time, last_modified_by,\n   last_modified_time, version)\nvalues (?, \'book\', 2, \'acme\', \'asha\', …, 0)',
      d:'With multi-datasource-utils, the one DataSource the repository uses routes the connection to the current tenant\'s pool. The row lands in acme\'s database with every audit column filled.'});
    s.push({t:'Saved',f:['{P}-svc'],back:true,seg:['M1010 255 L985 255 L985 292 L960 292','M700 292 L675 292 L675 270 L650 270','M330 165 L305 165 L305 232 L280 232','M155 200 L155 124'],hh:'Returned entity',h:[['id',id,'new'],['version','0'],['workflow entities','also state, stateEntryTime, SLA dates','','AbstractJpaStateEntity']],ph:'Workflow entities',
      p:'public class Issue extends AbstractJpaStateEntity {\n  …\n}\n// adds: currentState (flowId, stateId),\n// stateEntryTime, slaYellowDate, slaRedDate,\n// slaTendingLate, slaLate',
      d:'The service gets back the entity with its id and version. A workflow entity extends AbstractJpaStateEntity, which adds the current state, when it was entered and the SLA dates on top of the same base.'});
  } else {
    s.push({t:'Two requests read the same row',f:['{P}-svc','{P}-db'],seg:['M155 124 L155 200'],ui:()=>hot('{P}-f6',true),hh:'Both loaded',h:[['request A','Order '+id+', version 3'],['request B','Order '+id+', version 3'],['both change','qty','new']],ph:'The race',
      p:'A: order.qty = 3;  repository.save(order);\nB: order.qty = 5;  repository.save(order);\n\n// without a version, the last write\n// silently wins',
      d:'Two users edit the same order at the same time. Both loaded version 3 of the row.'});
    s.push({t:'The first save wins and bumps the version',f:['{P}-ent','{P}-db'],seg:['M280 232 L305 232 L305 165 L330 165','M650 270 L675 270 L675 292 L700 292','M960 292 L985 292 L985 255 L1010 255'],ui:()=>row('id '+id,'qty 3','lastModifiedBy asha','','version 4'),hh:'UPDATE (A)',h:[['where','id = '+id+' and version = 3'],['rows','1','new'],['version','4','new'],['lastModifiedBy','asha','','@PreUpdate']],ph:'SQL',
      p:'update orders\n   set qty = 3, version = 4,\n       last_modified_by = \'asha\', …\n where id = ? and version = 3\n\n-- 1 row updated',
      d:'JPA adds the version to the update\'s where clause and increments it. Request A updates one row; the row is now version 4.'});
    s.push({t:'The second save is refused',f:['{P}-db','{P}-svc'],bad:true,back:true,seg:['M1010 255 L985 255 L985 292 L960 292','M700 292 L675 292 L675 270 L650 270','M330 165 L305 165 L305 232 L280 232'],ui:()=>$('{P}-svc-s').textContent='OptimisticLockException',hh:'UPDATE (B)',h:[['where','id = '+id+' and version = 3'],['rows','0','new','someone changed it'],['result','optimistic lock failure','new'],['row','keeps A\'s change']],ph:'Fail, don\'t overwrite',
      p:'update orders … where id = ? and version = 3\n-- 0 rows updated\n\n→ ObjectOptimisticLockingFailureException\n→ an error on the exchange\n→ the caller reloads and retries',
      d:'Request B\'s update matches no row because the version moved on, so JPA raises an optimistic-lock failure instead of overwriting A\'s change. The error reaches the caller through the pipeline, and the client can reload and try again.'});
  }
  return s;
}
'''
html = build(P,
 "  Animated schematic: persistence (chenile-core jpa-utils). Entities extend BaseJpaEntity (String id from IDGenerator:\n  prefix-requestId-counter), BaseJpaGeneratedLong/IntegerEntity (@ChenileGeneratedId strategy bean, TypedIdGenerationStrategy)\n  or BaseJpaLong/IntegerEntity (GenerationType.AUTO). @PrePersist/@PreUpdate stamp createdTime, lastModifiedTime,\n  createdBy/lastModifiedBy (x-chenile-auth-user), tenant (x-chenile-tenant-id), testEntity; @Version gives optimistic locking.\n  multi-datasource-utils routes the connection by tenant.",
 'Persistence: entities that fill in their own audit fields',
 'A service saves an entity that declares only business fields. Before the insert, the Chenile base class stamps the creation and modification times, the user, the tenant and the test flag from the request context, and an id: built from the request id, produced by a named strategy bean, or left to the database. The routing DataSource sends the connection to the tenant\'s database. A variant shows two concurrent updates: the version column lets the first win and refuses the second.',
 '0 10 1280 380', svg,
 [('id', 'id', [('str', 'String (request-based)'), ('app', 'numeric, your strategy'), ('db', 'numeric, database')]),
  ('run', 'scenario', [('ins', 'insert'), ('lock', 'concurrent update')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'persistence-schematic.html'), 'w').write(html)
print(len(html))
