import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='qy'
svg=f'''
{box(P,'client',30,60,150,64,'src','UI or agent','POST /q/accounts',sub_id='url',mono=True)}
{box(P,'hwy',220,60,200,64,'acc','chenile-highway','tenant · query acls')}
{box(P,'filt',460,60,200,64,'acc','user filter','authIds: me + reportees',mono=True)}
{box(P,'svc',700,60,240,64,'svc','NamedQueryService','search(name, request)',mono=True)}
{box(P,'defs',980,60,270,64,'alt','query definitions','accounts · acme override',sub_id='defs-s',mono=True)}
{box(P,'enh',700,190,240,64,'acc','filters from metadata','like · in · between · sort · page')}
{box(P,'mb',700,320,240,64,'acc','MyBatis mapper','Account.search',mono=True)}
{box(P,'route',460,320,200,64,'bx','routing datasource','acme → acme DB',sub_id='route-s',mono=True)}
<rect x="30" y="292" width="390" height="190" rx="12" fill="none" stroke="#f89038" stroke-opacity=".45" stroke-dasharray="7 5"/>
<text class="grp" x="46" y="284" id="{P}-dbl">acme database · domain and security tables together</text>
{box(P,'view',50,320,175,64,'bx','account_summary_v','account ⨝ customer',mono=True)}
{box(P,'acc',240,320,160,64,'bx','account_access','who may see which',mono=True)}
{box(P,'tbl',50,410,350,56,'bx','account · customer · …','the tables commands write (JPA)',mono=True)}
{box(P,'resp',700,450,240,64,'pub','SearchResponse','rows · actions · columns · paging')}
{box(P,'wf',980,450,270,64,'bx','workflow (Finito)','allowed actions per row')}
<line class="cn" x1="180" y1="92" x2="218" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="420" y1="92" x2="458" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="660" y1="92" x2="698" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="940" y1="92" x2="978" y2="92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="820" y1="124" x2="820" y2="188" marker-end="url(#{P}ar)"/>
<line class="cn" x1="820" y1="254" x2="820" y2="318" marker-end="url(#{P}ar)"/>
<line class="cn" x1="700" y1="352" x2="662" y2="352" marker-end="url(#{P}ar)"/>
<line class="cn" x1="460" y1="352" x2="422" y2="352" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M135 384 L135 410"/><path class="cn dash" d="M320 384 L320 410"/>
<line class="cn" x1="820" y1="384" x2="820" y2="448" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="978" y1="482" x2="942" y2="482" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M700 500 L640 500 L640 540 L20 540 L20 92 L28 92" marker-end="url(#{P}ar)"/>
<text class="mono" x="640" y="560" text-anchor="middle">rows as JSON maps (or your DTOs), each with the actions allowed in its state</text>
<text class="mono" x="320" y="146" text-anchor="middle" id="{P}-sec">needs: QUERY_READ</text>
'''
js=r'''
function labels(){const acme=S.tenant==='acme';
  $('{P}-defs-s').textContent=acme?'accounts · acme override':'accounts · base';
  $('{P}-route-s').textContent=(acme?'acme':'globex')+' → '+(acme?'acme':'globex')+' DB';
  $('{P}-dbl').textContent=(acme?'acme':'globex')+' database · domain and security tables together';
  $('{P}-sec').textContent='needs: QUERY_READ'+(S.run==='lacks'?' · caller lacks it':'');}
function build(){
  const acme=S.tenant==='acme',t=acme?'acme':'globex',s=[];
  s.push({t:'A consumer asks a named query',f:['{P}-client'],seg:['M180 92 L220 92'],hh:'Request',h:[['queryName','accounts','','the external name'],['x-chenile-tenant-id',t],['body','SearchRequest as JSON','','no Java DTO needed']],ph:'POST /q/accounts',
    p:'{"filters":{"lastName":"Smith",\n             "status":["OPEN","FROZEN"],\n             "openedOn":["2026-01-01","2026-06-30"]},\n "sortCriteria":[{"name":"balance",\n                  "ascendingOrder":false}],\n "pageNum":1, "numRowsInPage":20}',
    d:'A data grid or an AI agent asks for "accounts" by name. It sends filters, sorting and a page as plain JSON, so neither needs a Java class for the query. An agent calls the same query through /mcp/q/accounts, where it is published as a tool of its own.'});
  s.push({t:'The query\'s own acls guard it',f:['{P}-hwy'],seg:['M180 92 L220 92','M220 92 L420 92'],hh:'Exchange',h:[['operation','querySearch'],['variant','querySearch_accounts','new','one per named query'],['authorities','QUERY_READ','new','from '+t+'\'s definition'],['caller has it',S.run==='lacks'?'no':'yes','new']],ph:'Why per query',
    p:'One operation, POST /q/{queryName},\nserves every query. QueryPolymorph turns\neach named query into a variant with\nits own authorities, read from the\ntenant\'s definition of that query.',
    d:'Every query goes through one operation, but each query carries its own acls. The query polymorph resolves the variant for this query and tenant, and, with security on, the security interceptor checks its authorities like any other policy.'});
  if(S.run==='lacks'){
    s.push({t:'403 before any SQL runs',f:['{P}-client'],back:true,bad:true,seg:['M320 124 L320 146 L20 146 L20 92 L30 92'],hh:'Response',h:[['status','403 Forbidden']],ph:'Response body',
      p:'{"success":false,"code":"403",\n "description":"Forbidden"}',
      d:'The caller lacks QUERY_READ for this query. The request stops in the pipeline: the definition is not executed and no database is touched.'});
    return s;
  }
  s.push({t:'Relationships become a system filter',f:['{P}-filt'],seg:['M420 92 L460 92'],hh:'systemFilters',h:[['authUser','u-17'],['AuthUser.reportees','u-21, u-34','new','a query of its own'],['authIds','u-17, u-21, u-34','new','server only; a client cannot set or replace it']],ph:'ReBAC in the same database',
    p:'queryUserFilterInterceptor\n  (a post-processor)\n\nauthIds = the caller\n        + everyone who reports to them\n\nThe mapper joins account_access on\nprincipal_id IN authIds.',
    d:'Before the query runs, the user filter works out whose data the caller may see: the caller and their reportees. It puts them in the system filters as authIds, which a client can neither send nor replace. Because the security tables live in the same database as the domain tables, the query can simply join them.'});
  s.push({t:'The named query is looked up',f:['{P}-svc','{P}-defs'],seg:['M660 92 L700 92','M940 92 L980 92'],hh:'QueryMetadata',h:[['name','accounts'],['id','Account.search','','mapper namespace + select id'],['definition',acme?'acme\'s override':'the base definition','new',acme?'tenantId: acme':'no tenantId'],['paginated · sortable','true · true']],ph:acme?'acme override (accounts.json)':'base definition (accounts.json)',
    p:'{"id":"Account.search","name":"accounts",\n'+(acme?' "tenantId":"acme",\n':'')+' "acls":["QUERY_READ"],\n "paginated":true,"sortable":true,\n "workflowName":"account",\n "columnMetadata":{\n   "lastName":{"filterable":true,"likeQuery":true},\n   "status":{"filterable":true,"containsQuery":true},\n   "openedOn":{"filterable":true,"betweenQuery":true,\n               "columnType":"Date"},\n   "balance":{"sortable":true,"columnType":"Number"}'+(acme?',\n   "creditLimit":{"columnType":"Number"}':'')+'}}',
    d:acme?'A query is configuration: a definition in JSON, or in a database catalog, plus a MyBatis select. Acme has its own definition of "accounts" (here with an extra column), so acme gets it; every other tenant gets the base one.':'A query is configuration: a definition in JSON, or in a database catalog, plus a MyBatis select. Globex has no override, so it gets the base definition of "accounts".'});
  s.push({t:'Column metadata shapes the filters',f:['{P}-enh'],seg:['M820 124 L820 190'],hh:'enhanced filters',h:[['lastName','%Smith%','new','likeQuery'],['status','[OPEN, FROZEN]','new','containsQuery → IN'],['openedOn','[2026-01-01, 2026-06-30]','new','betweenQuery'],['not filterable','dropped, with a warning']],ph:'What the client did not have to know',
    p:'likeQuery      →  wraps the value in %…%\ncontainsQuery  →  a list, for IN (…)\nbetweenQuery   →  a [from, to] pair\nfilterable: false → ignored\n\nsystemFilters and customVariables are\nadded after the client\'s filters.',
    d:'The client sent plain values. The column metadata says how each filter applies, so the framework turns them into what the select expects. Filters on columns that are not filterable are dropped.'});
  s.push({t:'Sorting and paging are added',f:['{P}-enh'],seg:['M820 124 L820 190'],hh:'enhanced filters',h:[['orderby','order by balance DESC','new','balance is marked sortable'],['sort on another column','400 · Q724','','rejected before any SQL'],['pagination','limit 20 offset 0','new','paginated query'],['row count',"Account.search-count",'','or fetch 21 rows to see if a next page exists']],ph:'Paging two ways',
    p:'count query on:\n  run Account.search-count first\n  → maxRows, maxPages\n\ncount query off:\n  ask for numRowsInPage + 1 rows;\n  one extra row means a next page',
    d:'For a sortable, paginated query the framework adds the order by and limit/offset fragments that the select includes. Only columns marked sortable can be sorted on, because the names become part of the SQL. Totals come from a companion count query, or, when counting is too expensive, from fetching one row more than the page.'});
  s.push({t:'The tenant\'s database is chosen',f:['{P}-route'],seg:['M820 254 L820 320','M700 352 L660 352'],hh:'Routing',h:[['tenant',t],['datasource',t,'new','query.datasources.'+t],['missing tenant','400 MISSING_TENANT','','unless query.defaultTenantId is set']],ph:'application.properties',
    p:'query.datasources.acme.jdbcUrl=…/acme\nquery.datasources.globex.jdbcUrl=…/globex\nquery.defaultTenantId=   (optional)\nquery.mapperFiles=classpath*:**/mapper/*.xml\nquery.definitionFiles=classpath*:**/mapper/*.json',
    d:'Queries run through a routing datasource that picks the database from the request\'s tenant. Every tenant\'s data, and its security tables, live in its own database.'});
  s.push({t:'MyBatis runs the select on a view',f:['{P}-mb','{P}-view','{P}-acc'],seg:['M660 352 L420 352'],hh:'MyBatis',h:[['statement','Account.search'],['reads','account_summary_v','new','joined and computed up front'],['joins','account_access','new','the ReBAC check'],['result','resultType="map"','','or a DTO']],ph:'account-mapper.xml',
    p:'<select id="search" resultType="map">\n SELECT v.* FROM account_summary_v v\n  JOIN account_access a ON a.account_id = v.id\n <where>\n  a.principal_id IN\n   <foreach collection="authIds" item="i"\n     open="(" separator="," close=")">#{i}</foreach>\n  <if test="lastName != null">\n   AND v.last_name LIKE #{lastName}</if>\n  <if test="status != null"> AND v.status IN …</if>\n </where>\n ${orderby} ${pagination}\n</select>',
    d:'The select reads a view, not the tables the commands write: the join of account and customer and the computed balance are done up front, and the view can be materialised. A filter on the customer\'s last name works because the view already has it. The security table is one more join.'});
  s.push({t:'Rows come back, with what can be done to each',f:['{P}-resp','{P}-wf'],seg:['M820 384 L820 450','M980 482 L940 482'],hh:'ResponseRow',h:[['row','{id, accountNo, firstName, lastName, balance, stateId…}','','a map; no entity'],['allowedActions','freeze, close','new','from the account workflow'],['columnMetadata','returned','','grids build columns from it']],ph:'Why maps',
    p:'A UI or an agent reads JSON, so a map\nper row is enough. When Java callers\nwant types, point resultType or a\nresultMap at a DTO instead: MyBatis\nmaps either way.',
    d:'Each row is a map shaped by the select, spanning account and customer, not a JPA entity. Because the query names its workflow, each row also carries the actions allowed in its state, so a grid can show buttons and an agent knows what it may do next.'});
  s.push({t:'One response, ready for a grid or an agent',f:['{P}-client'],back:true,seg:['M700 500 L640 500 L640 540 L20 540 L20 92 L30 92'],hh:'SearchResponse',h:[['list','20 rows'],['currentPage · maxPages','1 · 7'],['columnMetadata','types, filterable, sortable'],['allowedActions','per row']],ph:'Response body (abridged)',
    p:'{"success":true,"payload":{\n  "currentPage":1,"maxPages":7,"maxRows":131,\n  "list":[{"row":{"id":"A-9","lastName":"Smith",\n                  "balance":5120.4,"stateId":"OPEN"},\n           "allowedActions":[{"allowedAction":"freeze"}]}],\n  "columnMetadata":{…}}}',
    d:'Paging, columns and the rows come back in one envelope. The same query serves a data grid, a report and an AI agent, and adding another query means adding configuration and a select, not code.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: a Chenile named query. POST /q/{queryName} (or /mcp/q/{queryName}) is one operation; QueryPolymorph\n  gives each named query its own variant and authorities from the tenant's definition; queryUserFilterInterceptor adds\n  authIds (the caller and reportees) as system filters; NamedQueryServiceSpringMybatisImpl looks up QueryMetadata\n  (tenant override first), turns filters into like / IN / between values from column metadata, adds order by and\n  limit/offset (count query or n+1 slice), and runs the MyBatis select through a tenant routing datasource against a\n  view joined with security tables; rows are maps (or DTOs) with allowed actions from the entity's workflow.\n  Source of truth: chenile-query-workflow-blueprints (query-api, chenile-query-service, chenile-query-controller, query-mcp).",
 'A named query: from JSON request to rows with allowed actions',
 'A UI or an agent posts a search to /q/accounts as JSON. The pipeline checks the query\'s own authorities, and the user filter adds the ids whose data the caller may see. The service looks up the tenant\'s definition of the query, turns the filters into like, IN and between values from its column metadata, adds sorting and paging, picks the tenant\'s database, and runs a MyBatis select on a view joined with the security table. Rows come back as maps, each with the workflow actions allowed in its state. Variants show a caller without the authority and a tenant without its own definition.',
 '0 10 1280 570', svg,
 [('run','scenario',[('ok','allowed'),('lacks','caller lacks QUERY_READ')]),('tenant','tenant',[('acme','acme (own definition)'),('globex','globex (base definition)')])], js)
html=html.replace("function show(k){","function show(k){labels();")
open(os.path.join(HERE, '..', '..', '_includes', 'query-schematic.html'), 'w').write(html)
print(len(html))
