import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'mc'
svg = f'''
{box(P, 'agent', 30, 60, 250, 64, 'src', 'AI agent', 'an MCP client', mono=True)}
{box(P, 'srv', 30, 200, 250, 64, 'svc', 'MCP endpoint', 'Streamable HTTP · /mcp', mono=True)}
<g id="{P}-reg"><rect class="acc" x="340" y="40" width="300" height="190" rx="10"/>
<text class="ttl" x="490" y="64" text-anchor="middle" dominant-baseline="central">tools (built at startup)</text>
<text class="mono" x="356" y="96" id="{P}-r1">issueProcessById_assign</text>
<text class="mono" x="356" y="120" id="{P}-r2">issueProcessById_resolve</text>
<text class="mono" x="356" y="144" id="{P}-r3">issueProcessById_close</text>
<text class="mono" x="356" y="168" id="{P}-r4">mcpQuerySearch_issues</text>
<text class="mono" x="356" y="192" id="{P}-r5">mcpQuerySearch_openIssues</text>
<text class="mono" x="356" y="216">from @ChenileMCP operations</text></g>
{box(P, 'cb', 340, 290, 300, 64, 'acc', 'ChenileToolCallback', 'arguments → ChenileExchange', mono=True)}
{box(P, 'pipe', 700, 290, 260, 64, 'bx', 'chenile-highway', 'every interceptor, security too', sub_id='pipe-s', mono=True)}
{box(P, 'svc', 1010, 290, 240, 64, 'pub', 'issue workflow', 'processById(id, eventID, …)', sub_id='svc-s', mono=True)}
{box(P, 'init', 700, 80, 260, 64, 'bx', 'ChenileMCPInitializer', 'one tool per operation or variant', mono=True)}
{box(P, 'poly', 1010, 80, 240, 64, 'bx', 'polymorph providers', 'events · named queries', mono=True)}
<line class="cn" x1="155" y1="124" x2="155" y2="198" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M280 232 L310 232 L310 135 L338 135" marker-end="url(#{P}ar)"/>
<path class="cn" d="M280 248 L310 248 L310 322 L338 322" marker-end="url(#{P}ar)"/>
<line class="cn" x1="640" y1="322" x2="698" y2="322" marker-end="url(#{P}ar)"/>
<line class="cn" x1="960" y1="322" x2="1008" y2="322" marker-end="url(#{P}ar)"/>
<line class="cn" x1="1008" y1="112" x2="962" y2="112" marker-end="url(#{P}ar)"/>
<line class="cn" x1="700" y1="112" x2="642" y2="112" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M830 354 L830 400 L14 400 L14 92 L28 92" marker-end="url(#{P}ar)"/>
<text class="mono" x="340" y="420">result: the GenericResponse payload, or a tool error</text>
'''
js = r'''
function hot(id,on){$(id).classList.toggle('hot',on);}
function labels(){
  const q=S.tool==='query';
  ['r1','r2','r3','r4','r5'].forEach(r=>hot('{P}-'+r,false));
  document.querySelector('#{P}-svc text.ttl').textContent=q?'query service':'issue workflow';
  $('{P}-svc-s').textContent=q?'search(queryName, request)':'processById(id, eventID, …)';
  $('{P}-pipe-s').textContent='every interceptor, security too';
}
function build(){
  const q=S.tool==='query',bad=S.run==='denied',s=[];
  const tool=q?'mcpQuerySearch_issues':'issueProcessById_assign';
  const pick=()=>hot(q?'{P}-r4':'{P}-r1',true);
  s.push({t:'At startup, operations become tools',f:['{P}-init','{P}-poly','{P}-reg'],seg:['M1010 112 L960 112','M700 112 L640 112'],hh:'ChenileMCPInitializer',h:[['scans','operations marked @ChenileMCP'],['plain operation','one tool, named by its contract'],['polymorphic operation','one tool per variant','new','an event, a named query'],['skipped','multi-part uploads','','MCP cannot carry them']],ph:'IssueController',
    p:'@PatchMapping("/issue/{id}/{eventID}")\n@BodyTypeSelector("issueBodyTypeSelector")\n@ChenileOperation(contractName = "issueProcessById",\n    description = "Process issue workflow event by id")\n@ChenileMCP\npublic ResponseEntity<…> processById(\n    HttpServletRequest r, @PathVariable String id,\n    @PathVariable String eventID,\n    @RequestBody String eventPayload)\n\n// the StmBodyTypeSelector also lists the\n// events as variants (JGen: enableMCP=true)',
    d:'Nothing is written by hand for the agent. Every operation marked @ChenileMCP becomes a tool. A polymorphic operation is split into one tool per variant: one per workflow event, one per named query, each with a precise schema.'});
  s.push({t:'The agent lists the tools',f:['{P}-agent','{P}-srv','{P}-reg'],seg:['M155 124 L155 200','M280 232 L310 232 L310 135 L340 135'],ui:pick,hh:'tools/list',h:[['name',tool,'new'],['description',q?'Search issues: filters, sort, paging':'Assign an issue: moves it to ASSIGNED'],['input schema',q?'{ searchRequest }':'{ id, eventPayload: {assignee, comment} }','new'],['hidden',q?'queryName = issues':'eventID = assign','','fixed by the variant']],ph:'One tool, one job',
    p:q?'{ "name": "mcpQuerySearch_issues",\n  "inputSchema": { "type": "object",\n    "properties": {\n      "searchRequest": { "$ref": … } } } }':'{ "name": "issueProcessById_assign",\n  "inputSchema": { "type": "object",\n    "properties": {\n      "id":      { "type": "string" },\n      "eventPayload": { "$ref": "#/$defs/AssignIssuePayload" } } } }',
    d:'The agent sees a short list of precise tools instead of one generic endpoint with a free-form event name. The value that picks the variant is fixed and left out of the schema, so the agent cannot get it wrong.'});
  s.push({t:'The agent calls a tool',f:['{P}-srv','{P}-cb'],seg:['M280 248 L310 248 L310 322 L340 322'],hh:'tools/call',h:[['tool',tool],['arguments',q?'{"searchRequest":{"filters":{"status":["OPEN"]}}}':'{"id":"I-17","eventPayload":{"assignee":"asha"}}','new'],['headers kept','Authorization, x-chenile-tenant-id','new','x- and Authorization only']],ph:'The HTTP request',
    p:'POST /mcp\nAuthorization: Bearer eyJ…\nx-chenile-tenant-id: acme\n\n{ "method": "tools/call",\n  "params": { "name": "'+tool+'",\n              "arguments": { … } } }\n\n# spring.ai.mcp.server.protocol=STREAMABLE',
    d:'The agent calls the tool over Streamable HTTP. The header extractor keeps the caller\'s Authorization and x- headers, so the call carries the user\'s identity and tenant, as any other request does.'});
  s.push({t:'The arguments become an exchange',f:['{P}-cb'],seg:['M340 322 L640 322'],hh:'ChenileToolCallback.makeExchange',h:q?[['caller headers','copied first'],['x-chenile-entry-point','mcp'],['queryName (HEADER)','issues','new','fixed'],['searchRequest (BODY)','the argument JSON','new']]:[['caller headers','copied first'],['x-chenile-entry-point','mcp'],['id (HEADER)','I-17','new'],['eventID (HEADER)','assign','new','fixed'],['eventPayload (BODY)','{"assignee":"asha"}','new']],ph:'No shortcut',
    p:'// the tool never calls the bean directly\nChenileExchange exchange = makeExchange(input, ctx);\nchenileEntryPoint.execute(exchange);\n\n// parameters bind as they do for HTTP:\n//   BODY → the body, HEADER → a header',
    d:'The callback builds the same ChenileExchange an HTTP request would, binding each argument as the operation declares it. It does not invoke the service method itself.'});
  s.push({t:'The full pipeline runs',f:['{P}-pipe'],bad:bad,seg:['M640 322 L700 322'],ui:()=>{if(bad)$('{P}-pipe-s').textContent='403: authority missing';},hh:'chenile-highway',h:bad?[['tenant','acme'],['authority needed',q?'QUERY_READ':'issue.assign'],['caller has','issue.read only','new'],['result','ErrorNumException 403','new']]:[['tenant','acme'],['security',q?'query acls: allowed':'event assign: allowed','new'],['body typed as',q?'SearchRequest':'AssignIssuePayload'],['other interceptors','validation, logging, …']],ph:'Same rules as a person',
    p:'An agent is one more caller. Its token\nis checked by the same interceptors, with\nthe same authorities, as a person using\nthe UI. Listing a tool does not grant the\nright to call it.',
    d:bad?'The caller\'s token does not carry the authority this '+(q?'query':'event')+' needs, so security stops the call in the pipeline, exactly as it would for the same user in the UI.':'Every interceptor runs: tenant, body typing, security for this particular '+(q?'query':'event')+', validation. The agent gets no more access than the user whose token it carries.'});
  if(!bad){
    s.push({t:q?'The query runs':'The workflow moves',f:['{P}-svc'],seg:['M960 322 L1010 322'],hh:q?'NamedQueryService':'StateEntityServiceImpl',h:q?[['query','issues'],['rows','12 open issues','new'],['allowedActions','per row, by state and authority']]:[['issue','I-17'],['state','OPENED → ASSIGNED','new'],['assignee','asha','new']],ph:'Business code',
      p:q?'// the same named query the UI uses,\n// with the tenant\'s datasource and\n// server-only system filters':'// the same assignIssue action the UI\n// triggers: typed payload, convention-\n// named bean, post-save hooks',
      d:'The service does its normal work. Nothing in it knows the caller is an agent.'});
  }
  s.push({t:bad?'The agent gets a tool error':'The agent gets the payload',f:['{P}-agent'],back:true,bad:bad,seg:['M830 354 L830 400 L14 400 L14 92 L30 92'],hh:bad?'ToolExecutionException':'Tool result',h:bad?[['isError','true','new'],['message','the GenericResponse error','new'],['agent can','explain or ask for access']]:[['content',q?'{list, maxRows, …}':'{mutatedEntity, allowedActionsAndMetadata}','new'],['envelope','removed: the payload only']],ph:bad?'What the agent reads':'What the agent reads',
    p:bad?'{ "isError": true,\n  "content": [ { "type": "text",\n    "text": "… 403 … not authorized …" } ] }':(q?'{ "list": [ { "row": { "id": "I-17", … },\n              "allowedActions": ["assign"] } ],\n  "maxRows": 12, … }':'{ "mutatedEntity": { "id": "I-17",\n    "currentState": { "stateId": "ASSIGNED" } },\n  "allowedActionsAndMetadata": [\n    { "allowedAction": "resolve" } ] }'),
    d:bad?'The failure comes back as a tool error carrying the same error the UI would show. The agent can tell the user why, instead of guessing.':'The payload of the GenericResponse is returned as the tool result. For a workflow it includes the actions now allowed, so the agent knows what it can do next.'});
  return s;
}
'''
html = build(P,
 "  Animated schematic: chenile-mcp. ChenileMCPInitializer registers a ToolCallback per @ChenileMCP operation (name = contractName)\n  or per polymorph variant (workflow events via StmBodyTypeSelector/ProcessIdPolymorph, named queries via QueryPolymorph on\n  /mcp/q/{name}); fixed variant parameters are left out of the schema. ChenileMcpHeaderExtractor keeps x- and Authorization\n  headers. ChenileToolCallback builds a ChenileExchange (caller headers, entry point, bound parameters) and runs ChenileEntryPoint;\n  it returns the GenericResponse payload or throws ToolExecutionException.",
 'MCP: services as AI tools, through the same pipeline',
 'At startup every @ChenileMCP operation becomes a tool, and a polymorphic operation becomes one tool per variant, such as one per workflow event or named query. An AI agent lists the tools and calls one over Streamable HTTP with the user\'s token and tenant. The tool callback turns the arguments into a ChenileExchange and runs the full pipeline, security included, so the agent has exactly the user\'s rights. The result is the response payload, or a tool error. A variant shows a call refused for a missing authority.',
 '0 10 1280 425', svg,
 [('tool', 'tool', [('wf', 'workflow event'), ('query', 'named query')]),
  ('run', 'scenario', [('ok', 'allowed'), ('denied', 'authority missing')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'mcp-schematic.html'), 'w').write(html)
print(len(html))
