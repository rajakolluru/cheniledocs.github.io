import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='wf'
Y=78
def man(id_,x,w,label):
    return f'<g id="{P}-s-{id_}"><rect class="bx" x="{x}" y="{Y}" width="{w}" height="44" rx="22"/><text class="ttl" x="{x+w/2:g}" y="{Y+22}" text-anchor="middle" dominant-baseline="central">{label}</text></g>'
def aut(id_,x,w,label,kind):
    return (f'<g id="{P}-s-{id_}"><rect class="bx" x="{x}" y="{Y}" width="{w}" height="44" rx="6" style="stroke-dasharray:5 3"/>'
            f'<text class="mono hot" x="{x+w/2:g}" y="{Y+14}" text-anchor="middle" dominant-baseline="central">{kind}</text>'
            f'<text class="ttl" x="{x+w/2:g}" y="{Y+30}" text-anchor="middle" dominant-baseline="central" style="font-size:13px">{label}</text></g>')
def arr(x1,x2,label):
    return f'<line class="cn" x1="{x1}" y1="{Y+22}" x2="{x2}" y2="{Y+22}" marker-end="url(#{P}ar)"/><text class="mono" x="{(x1+x2)/2:g}" y="{Y+62}" text-anchor="middle">{label}</text>'
svg=f'''
<text class="grp" x="40" y="40">The states XML · issue-states.xml   <tspan class="mono">(rounded = manual, dashed = automatic)</tspan></text>
{man('opened',40,120,'OPENED')}{arr(160,196,'assign')}
{man('assigned',198,128,'ASSIGNED')}{arr(326,362,'resolve')}
{aut('iscritical',364,126,'isCritical','&lt;if&gt;')}{arr(490,526,'no')}
{aut('autoclose',528,150,'autoCloseCheck','&lt;auto-state&gt;')}{arr(678,714,'keepOpen')}
{man('resolved',716,128,'RESOLVED')}{arr(844,880,'close')}
{man('closed',882,116,'CLOSED')}
{man('review',1060,180,'REVIEW_PENDING')}
<path class="cn" d="M427 {Y} L427 62 L1150 62 L1150 {Y-2}" marker-end="url(#{P}ar)"/><text class="mono" x="1000" y="56">yes</text>
<path class="cn" d="M603 {Y+44} L603 {Y+70} L940 {Y+70} L940 {Y+46}" marker-end="url(#{P}ar)"/><text class="mono" x="772" y="{Y+84}" text-anchor="middle">close</text>
<text class="mono hot" x="262" y="{Y+104}" text-anchor="middle" id="{P}-here">I-7 is here</text>
{box(P,'client',30,220,140,60,'src','Client','PATCH …/resolve',sub_id='url',mono=True)}
{box(P,'hwy',210,220,200,60,'acc','chenile-highway','typing · security')}
{box(P,'svc',450,220,230,60,'svc','StateEntityServiceImpl','processById(id, event, …)',mono=True)}
{box(P,'store',720,220,170,60,'bx','EntityStore','retrieve · store')}
<text class="mono" x="310" y="306" text-anchor="middle" id="{P}-sec">needs: issue.resolve</text>
<rect x="440" y="330" width="820" height="250" rx="12" fill="none" stroke="#f89038" stroke-opacity=".5" stroke-dasharray="7 5"/>
<text class="grp" x="456" y="354">STM.proceed · Finito</text>
<text class="mono" x="1244" y="354" text-anchor="end">automatic state? compute the next event and go again</text>
{box(P,'look',460,380,170,62,'acc','which transition?','ASSIGNED --resolve-->',sub_id='looks',mono=True)}
{box(P,'exit',650,380,130,62,'bx','exit action','of the old state',sub_id='exits')}
{box(P,'act',800,380,200,62,'acc','transition action','issueResolveAction',sub_id='acts',mono=True)}
{box(P,'entry',1020,380,220,62,'acc','entry action','store · SLA · post-save hook')}
{box(P,'second',600,500,190,58,'bx','second actions','IssueMetricsAction · 1',mono=True)}
{box(P,'resolver',810,500,190,58,'alt','component resolver','acme… › issue… › default',sub_id='res',mono=True)}
{box(P,'hook',1020,500,220,58,'pub','post-save hook','issueRESOLVEDPostSaveHook',mono=True)}
<line class="cn" x1="180" y1="250" x2="208" y2="250" marker-end="url(#{P}ar)"/>
<line class="cn" x1="410" y1="250" x2="448" y2="250" marker-end="url(#{P}ar)"/>
<line class="cn" x1="680" y1="250" x2="718" y2="250" marker-end="url(#{P}ar)"/>
<line class="cn" x1="545" y1="280" x2="545" y2="378" marker-end="url(#{P}ar)"/>
<line class="cn" x1="630" y1="411" x2="648" y2="411" marker-end="url(#{P}ar)"/>
<line class="cn" x1="780" y1="411" x2="798" y2="411" marker-end="url(#{P}ar)"/>
<line class="cn" x1="1000" y1="411" x2="1018" y2="411" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1130 380 L1130 364 L545 364 L545 378" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M860 442 L860 498"/><path class="cn dash" d="M760 442 L760 470 L695 470 L695 498"/><path class="cn dash" d="M1130 442 L1130 498"/>
<path class="cn dash" d="M1060 380 L1060 310 L805 310 L805 282" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1250 411 L1268 411 L1268 600 L100 600 L100 282" marker-end="url(#{P}ar)"/>
<text class="mono" x="300" y="592">response: the entity and its allowed actions, or the error</text>
'''
js=r'''
const CASE={ok:{ev:'resolve',acl:true},lacks:{ev:'resolve',acl:false},invalid:{ev:'close',acl:true}};
const STATES=['opened','assigned','iscritical','autoclose','resolved','closed','review'];
const HERE={opened:100,assigned:262,iscritical:427,autoclose:603,resolved:780,closed:940,review:1150};
function moveTo(state){STATES.forEach(k=>{$('{P}-s-'+k).querySelector('rect').setAttribute('class',k===state?'acc':'bx');});
  $('{P}-here').setAttribute('x',HERE[state]);}
function labels(){const c=CASE[S.run],acme=S.tenant==='acme';$('{P}-url').textContent='PATCH …/'+c.ev;
  $('{P}-sec').textContent='needs: issue.'+c.ev+(c.acl?'':' · caller lacks it');
  $('{P}-looks').textContent='ASSIGNED --'+c.ev+'-->';$('{P}-exits').textContent='of the old state';
  $('{P}-acts').textContent=acme?'acmeIssueResolveAction':'issueResolveAction';
  $('{P}-res').textContent=acme?'acmeIssue… found':'acme… › issue… › default';moveTo('assigned');}
function build(){
  const c=CASE[S.run],ev=c.ev,acme=S.tenant==='acme',tenant=acme?'acme':'globex',s=[];
  const act=acme?'acmeIssueResolveAction':'issueResolveAction',cls=acme?'AcmeResolveIssueAction':'ResolveIssueAction';
  s.push({t:'A client raises an event',f:['{P}-client','{P}-s-assigned'],seg:['M170 250 L210 250'],hh:'Request',h:[['id','I-7','','path variable'],['eventID',ev,'','path variable'],['x-chenile-tenant-id',tenant]],ph:'HTTP request',
    p:'PATCH /issue/I-7/'+ev+'\nx-chenile-tenant-id: '+tenant+'\n{"comment":"fixed in build 512"}',
    d:'Issue I-7 is in ASSIGNED. The client does not say what the new state is; it says what happened, and the state machine decides the rest. Every event of every workflow uses this one operation.'});
  s.push({t:'One operation, typed and guarded per event',f:['{P}-hwy'],seg:['M210 250 L410 250'],hh:'Exchange',h:[['operation','processById','','the only event operation'],['bodyType','MinimalPayload','new','StmBodyTypeSelector'],['guarding authorities','issue.'+ev,'new','the event\'s acls'],['MCP tool','…_'+ev,'','one variant per event']],ph:'Why one operation',
    p:'A method per event would put the flow in Java:\n  resolve(id, ResolvePayload)\n  close(id, ClosePayload) ...\nOne processById(id, eventID, payload) keeps it in\nthe states XML. StmBodyTypeSelector gives the\nbody its per-event type, taken from the 2nd type\nargument of the event\'s transitionTo(...).',
    d:'Every event goes through one polymorphic operation, so a new event needs no new endpoint. The price is in the framework: StmBodyTypeSelector types the body per event, guards it with that event\'s acls and publishes one MCP tool per event.'});
  if(!c.acl){
    s.push({t:'403 before the workflow runs',f:['{P}-client'],back:true,bad:true,seg:['M310 280 L310 600 L100 600 L100 282'],hh:'Response',h:[['status','403 Forbidden']],ph:'Response body',
      p:'{"success":false,"code":"403",\n "description":"Forbidden"}',
      d:'The caller lacks issue.resolve, so the request stops in the pipeline. The entity is not even loaded. Another event of the same operation may still be allowed for the same caller.'});
    return s;
  }
  s.push({t:'The service loads the entity',f:['{P}-svc','{P}-store'],seg:['M410 250 L450 250','M450 250 L720 250'],hh:'Invocation',h:[['service','StateEntityServiceImpl'],['method','processById("I-7", "'+ev+'", payload)'],['entity','I-7 · ASSIGNED','new','EntityStore.retrieve']],ph:'One generic service',
    p:'StateEntityServiceImpl<Issue>\n  retrieve(id)        // 404 if missing\n  stm.proceed(entity, eventID, payload)\n  store, then allowed actions',
    d:'One generic service serves every workflow entity. It retrieves I-7 from the entity store and hands it, with the event and payload, to the state machine.'});
  if(ev==='close'){
    s.push({t:'No such transition from ASSIGNED',f:['{P}-look','{P}-s-assigned'],seg:['M545 280 L545 380'],hh:'STM',h:[['current state','ASSIGNED'],['event','close'],['transitions from ASSIGNED','resolve'],['result','invalid event','new']],ph:'What the STM checks',
      p:'ASSIGNED allows: resolve\n"close" is not a transition of ASSIGNED\n→ STMException → 422',
      d:'The event exists in the workflow, so typing and security passed, but it is not allowed in the state the entity is in. The state machine refuses it.'});
    s.push({t:'422: invalid event or transition',f:['{P}-client'],back:true,bad:true,seg:['M460 411 L450 411 L450 600 L100 600 L100 282'],hh:'Response',h:[['status','422'],['subError','WF-6001']],ph:'Response body',
      p:'{"success":false,"code":"422",\n "description":"Invalid event or transition: …"}',
      d:'Nothing was changed or stored. The allowed actions the client got with I-7 last time (only "resolve") would have told it not to offer "close".'});
    return s;
  }
  s.push({t:'Is resolve allowed from ASSIGNED?',f:['{P}-look'],seg:['M545 280 L545 380'],hh:'STM',h:[['current state','ASSIGNED'],['event','resolve'],['transition','ASSIGNED → isCritical','new'],['acls','issue.resolve','','the STM security strategy']],ph:'issue-states.xml',
    p:'<manual-state id="ASSIGNED">\n  <on eventId="resolve" newStateId="isCritical"\n      meta-acls="issue.resolve"/>\n</manual-state>',
    d:'The state machine looks up the transition for this event in the current state. It leads to isCritical, an automatic state: nobody waits there.'});
  s.push({t:'The exit action of ASSIGNED runs',f:['{P}-exit'],seg:['M630 411 L650 411'],hh:'STM',h:[['exit action','GenericExitAction']],ph:'Order of work',
    p:'1. exit action of the old state\n2. transition action (+ second actions)\n3. set the new state\n4. entry action of the new state\n5. automatic state? compute the next\n   event and go again from 1',
    d:'Every transition follows the same order. Each step is a component named in the states XML or found by convention, never a branch in a big switch.'});
  s.push({t:'The resolver finds the transition action',f:['{P}-resolver','{P}-act'],seg:['M780 411 L800 411','M860 442 L860 500'],hh:'STMTransitionActionResolver',h:(acme?[['tries','acmeIssueResolveAction','new','x-chenile-tenant-id = acme'],['found','AcmeResolveIssueAction','new','acme\'s own bean']]:[['tries','globexIssueResolveAction','','no such bean'],['then','issueResolveAction','new','prefix + Event + Action'],['found','ResolveIssueAction','new']]).concat([['if nothing matches','issueBaseTransitionAction\'s default']]),ph:'Configuration (Java, not XML)',
    p:'new STMTransitionActionResolver(\n    "issue", defaultAction, true,\n    "chenile-tenant-id")\n\n@Bean ResolveIssueAction issueResolveAction()\n@Bean AcmeResolveIssueAction\n    acmeIssueResolveAction()   // acme only',
    d:acme?'The XML names no class. The resolver builds bean names from the event: first with the tenant from x-chenile-tenant-id, then without. Acme ships its own resolve action, so only acme gets it; nothing else changes.':'The XML names no class. The resolver builds bean names from the event: first with the tenant from x-chenile-tenant-id (globex has none), then the base name. The workflow stays readable by a business analyst, and a tenant or a trajectory overrides only what differs.'});
  s.push({t:'Your logic runs, then the second actions',f:['{P}-act','{P}-second'],seg:['M860 500 L860 442','M760 442 L760 470 L695 470 L695 500'],hh:'In one transaction',h:[['1',cls+'.transitionTo','new','owned by the issue team'],['2','IssueMetricsAction · index 1','new','the metrics team\'s jar']],ph:'A second transition action',
    p:'public class IssueMetricsAction extends\n    SecondSTMTransitionAction<Issue, MinimalPayload> {\n  IssueMetricsAction(MultipleCommandsRegistry<Issue,\n      MinimalPayload> registry) {\n    super(registry, 1, "resolve", "close");\n  }\n  public void transitionTo(Issue issue, ...) {\n    // update metrics for this event\n  }\n}',
    d:'The main action runs first. Then MultipleCommandsRegistry runs every second action registered for "resolve", in index order. A second team ships its action in its own jar; it registers itself when the application starts and runs in the same transition.'});
  s.push({t:'isCritical: an <if> decides the event',f:['{P}-s-iscritical','{P}-entry','{P}-look'],seg:['M1000 411 L1020 411','M1130 380 L1130 364 L545 364 L545 380'],hh:'Automatic state',h:[['state','isCritical','new','entry action runs here too'],['condition','severity == \'CRITICAL\''],['value','false → "no"','new'],['next','autoCloseCheck']],ph:'issue-states.xml',
    p:'<if id="isCritical"\n    condition="severity == \'CRITICAL\'"\n    then="yes" else="no">\n  <on eventId="yes" newStateId="REVIEW_PENDING"/>\n  <on eventId="no"  newStateId="autoCloseCheck"/>\n</if>',
    d:'The STM enters isCritical, runs its entry action and finds it automatic, so it does not return. The <if> evaluates its condition on the entity and raises "no" itself; no Java is needed for a decision like this.',enter:'iscritical'});
  s.push({t:'autoCloseCheck: a component decides',f:['{P}-s-autoclose','{P}-resolver','{P}-look'],seg:['M545 380 L545 364 L1130 364 L1130 380','M1130 442 L1130 470 L905 470 L905 500'],hh:'Automatic state',h:[['state','autoCloseCheck','new'],['component','issueAutoCloseCheckAutoState','new','found by the resolver'],['returns','"keepOpen"','new'],['next','RESOLVED · manual']],ph:'issue-states.xml',
    p:'<auto-state id="autoCloseCheck">\n  <on eventId="keepOpen" newStateId="RESOLVED"/>\n  <on eventId="close"    newStateId="CLOSED"/>\n</auto-state>\n\n// STMAutomaticStateComputation<Issue>\n// returns the next event',
    d:'The next automatic state asks a component for the event. The resolver finds it by convention, with the same tenant and trajectory overrides. It answers "keepOpen", which leads to RESOLVED, a manual state, so the chain ends there. Automatic transitions skip the acl check.',enter:'autoclose'});
  s.push({t:'RESOLVED: stored, then the post-save hook',f:['{P}-entry','{P}-hook','{P}-store','{P}-s-resolved'],seg:['M545 380 L545 364 L1130 364 L1130 380','M1130 442 L1130 500','M1060 380 L1060 310 L805 310 L805 282'],hh:'GenericEntryAction',h:[['currentState','RESOLVED','new'],['stateEntryTime · SLA','stamped','new'],['EntityStore.store','saved','new'],['post-save hook','issueRESOLVEDPostSaveHook','new','after the save returns']],ph:'Where the transaction ends',
    p:'entity.setStateEntryTime(new Date());\nentityStore.store(entity);\npostSaveHook.execute(start, end, entity, map);\n\nNo transaction around the call:\n  the save has committed; the hook\'s\n  failure cannot undo it (after-effects).\nA transaction around the call:\n  the hook\'s failure rolls the save back.',
    d:'The entry action stamps the entry time and SLA hours, stores the issue and only then calls the post-save hook for RESOLVED. Notifications and events belong here, after the save. Whether the hook sits inside the transaction depends on where you draw it.',enter:'resolved'});
  s.push({t:'The response: new state, allowed actions',f:['{P}-client'],back:true,seg:['M1240 411 L1268 411 L1268 600 L100 600 L100 282'],hh:'Response',h:[['mutatedEntity.currentState','RESOLVED'],['allowedActionsAndMetadata','close','new','acls issue.close']],ph:'Response body',
    p:'{"success":true,"payload":{\n  "mutatedEntity":{"id":"I-7",\n    "currentState":{"stateId":"RESOLVED"}},\n  "allowedActionsAndMetadata":[\n    {"allowedAction":"close","acls":"issue.close"}]}}',
    d:'One request moved I-7 through two automatic states to RESOLVED. The client gets the events allowed there, with their metadata; a UI builds its buttons from this list instead of hard-coding the workflow.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: a workflow event on a Chenile state entity. PATCH /issue/{id}/{eventID} is one polymorphic\n  operation, typed and guarded per event (StmBodyTypeSelector). StateEntityServiceImpl loads the entity; the Finito STM\n  finds the transition, runs the exit action, the transition action found by STMTransitionActionResolver (tenant prefix\n  first) and any SecondSTMTransitionActions (MultipleCommandsRegistry), then the entry action of each state entered,\n  looping through automatic states (<if>, <auto-state>) until a manual state. GenericEntryAction stores the entity and\n  calls the post-save hook. Source of truth: chenile-core/stm (STMImpl, XmlFlowReader),\n  chenile-query-workflow-blueprints/workflow-service (stmcmds), bp-wfcustom.",
 'A workflow event: one operation, the state machine decides',
 'Issue I-7 is in ASSIGNED. A client sends PATCH /issue/I-7/resolve. The pipeline types the payload and checks the event\'s authorities. StateEntityServiceImpl loads the issue and calls the state machine. It runs the exit action, the transition action the resolver finds (a tenant\'s own bean first) and a second transition action from another team, then passes through two automatic states, isCritical and autoCloseCheck, to the manual state RESOLVED, where the entry action stores the issue and the post-save hook runs. Variants show a caller without the authority (403), an event not allowed in the current state (422), and a tenant with its own transition action.',
 '0 14 1280 600', svg,
 [('run','scenario',[('ok','resolve'),('lacks','resolve, caller lacks issue.resolve'),('invalid','close from ASSIGNED')]),
  ('tenant','tenant',[('base','globex (base beans)'),('acme','acme (own resolve action)')])], js)
html=html.replace("function show(k){","function show(k){let _e='assigned';for(let q=0;q<=k;q++){if(steps[q]&&steps[q].enter)_e=steps[q].enter;}moveTo(_e);")
open(os.path.join(HERE, '..', '..', '_includes', 'workflow-schematic.html'), 'w').write(html)
print(len(html))
