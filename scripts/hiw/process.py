import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='pr'
def node(id_,x,y,w,title,h=64):
    return f'<g id="{P}-{id_}"><rect class="bx" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/><text class="ttl" x="{x+w/2:g}" y="{y+h/2-10:g}" text-anchor="middle" dominant-baseline="central">{title}</text><text class="mono hot" x="{x+w/2:g}" y="{y+h/2+12:g}" text-anchor="middle" dominant-baseline="central" id="{P}-{id_}-st">·</text></g>'
svg=f'''
<rect x="20" y="40" width="790" height="490" rx="14" fill="none" stroke="#f89038" stroke-opacity=".45" stroke-dasharray="7 5"/>
<text class="grp" x="36" y="30">Process manager server · one deployable, owns the database</text>
<rect x="840" y="222" width="425" height="128" rx="14" fill="none" stroke="#4fd1c5" stroke-opacity=".55" stroke-dasharray="7 5"/>
<text class="grp" x="1262" y="212" text-anchor="end" id="{P}-wlabel">workers · acme · scale on their own</text>
{box(P,'trig',40,70,190,64,'src','triggers','cron · files · /trigger',mono=True)}
{box(P,'ob',300,70,240,64,'acc','durable outbox','0 rows',sub_id='obn',mono=True)}
{node('root',300,190,240,'billing (root)')}
{node('c1',140,320,170,'billing-part 1')}
{node('c2',335,320,170,'billing-part 2')}
{node('c3',530,320,170,'billing-part 3')}
{box(P,'done',300,446,240,58,'pub','ProcessCompleted','EMIT_COMPLETED',sub_id='dones',mono=True)}
{node('succ',580,446,200,'invoicing (successor)',h=58)}
{box(P,'ui',40,446,220,58,'alt','process-ui','triggers · processes · trace',mono=True)}
{box(P,'q',880,70,220,64,'bx','topic','work-acme',sub_id='topicn',mono=True)}
{box(P,'spl',860,262,120,64,'bx','splitter','SPLITTER')}
{box(P,'exe',995,262,120,64,'bx','executors','EXECUTOR')}
{box(P,'agg',1130,262,120,64,'bx','aggregator','AGGREGATOR')}
<g id="{P}-other"><rect class="bx" x="880" y="446" width="370" height="58" rx="8" style="stroke-dasharray:5 3"/><text class="ttl" x="1065" y="466" text-anchor="middle" dominant-baseline="central" style="font-size:13px" id="{P}-oth1">globex: its own topic and workers</text><text class="mono" x="1065" y="488" text-anchor="middle" dominant-baseline="central" id="{P}-oth2">work-globex · not slowed by acme</text></g>
<line class="cn" x1="230" y1="102" x2="298" y2="102" marker-end="url(#{P}ar)"/>
<line class="cn" x1="380" y1="134" x2="380" y2="188" marker-end="url(#{P}ar)"/><text class="mono" x="372" y="166" text-anchor="end">ProcessCreate</text>
<line class="cn" x1="460" y1="188" x2="460" y2="136" marker-end="url(#{P}ar)"/><text class="mono" x="468" y="166">same transaction</text>
<path class="cn" d="M420 254 L420 290 L225 290 L225 318" marker-end="url(#{P}ar)"/>
<line class="cn" x1="420" y1="254" x2="420" y2="318" marker-end="url(#{P}ar)"/>
<path class="cn" d="M420 290 L615 290 L615 318" marker-end="url(#{P}ar)"/>
<text class="mono" x="430" y="282">sub-processes</text>
<line class="cn dash" x1="420" y1="384" x2="420" y2="444"/>
<line class="cn" x1="540" y1="475" x2="578" y2="475" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="150" y1="444" x2="150" y2="136"/><text class="mono" x="158" y="420">reads</text>
<line class="cn" x1="540" y1="102" x2="878" y2="102" marker-end="url(#{P}ar)"/><text class="mono" x="690" y="94" text-anchor="middle">dispatcher publishes</text>
<path class="cn" d="M990 134 L990 240 L920 240 L920 260" marker-end="url(#{P}ar)"/>
<path class="cn" d="M990 240 L1055 240 L1055 260" marker-end="url(#{P}ar)"/>
<path class="cn" d="M990 240 L1190 240 L1190 260" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1055 350 L1055 412 L760 412 L760 222 L542 222" marker-end="url(#{P}ar)"/>
<text class="mono" x="822" y="432">report back over HTTP: splitDone, done…, aggregationDone</text>
'''
js=r'''
function setSt(id,t){$('{P}-'+id+'-st').textContent=t;}
function ob(t){$('{P}-obn').textContent=t;}
function labels(){const c=S.client,o=c==='acme'?'globex':'acme';['root','c1','c2','c3','succ'].forEach(k=>setSt(k,'·'));ob('0 rows');
  $('{P}-dones').textContent='EMIT_COMPLETED';$('{P}-topicn').textContent='work-'+c;$('{P}-wlabel').textContent='workers · '+c+' · scale on their own';
  $('{P}-oth1').textContent=o+': its own topic and workers';$('{P}-oth2').textContent='work-'+o+' · not slowed by '+c;}
function build(){
  const fail=S.run==='fail',c=S.client,s=[];
  s.push({t:'A trigger arrives, and is recorded',f:['{P}-trig','{P}-ob'],seg:['M230 102 L300 102'],ui:()=>ob('1 row · DISPATCH_TRIGGER'),hh:'Outbox row',h:[['command_type','DISPATCH_TRIGGER','new'],['event','ProcessCreate'],['x-chenile-tenant-id',c],['status','PENDING','','202 Accepted, Location /trigger/{id}']],ph:'Where triggers come from',
    p:'external:  POST /trigger  (TriggerService)\ninternal:  a cron schedule coming due,\n           a file landing in a watched folder,\n           TriggerService.trigger(...) in code\n\n{"eventId":"ProcessCreate",\n "payload":{"processDefName":"billing",\n            "args":{"month":"2026-11"}}}',
    d:'Something starts the first process. An outside system calls the trigger service; inside, a cron schedule or a file watcher raises the trigger. Either way it is accepted as a DISPATCH_TRIGGER row in the durable outbox, so it is recorded before anything runs and can be looked up later.'});
  s.push({t:'The trigger becomes the root process',f:['{P}-ob','{P}-root'],seg:['M380 134 L380 190'],ui:()=>{ob('trigger DONE');setSt('root','SPLIT_PENDING');},hh:'Process',h:[['processType','billing'],['leaf','false','','from the definition'],['triggerId','the trigger\'s id','new'],['state','SPLIT_PENDING','new']],ph:'Process definition',
    p:'{"processType":"billing","leaf":false,\n "config":{"queue":"billing-work"}}\n\nleaf == false  →  SPLIT_PENDING\nleaf == true   →  EXECUTING',
    d:'The dispatcher runs the trigger: it raises ProcessCreate, and the process manager creates the root, keeping the trigger id on it. The definition says billing is not a leaf, so the state machine puts it in SPLIT_PENDING.'});
  s.push({t:'State and next task commit together: no XA',f:['{P}-root','{P}-ob'],seg:['M460 190 L460 134'],ui:()=>ob('1 row · START_WORKER'),hh:'One local transaction',h:[['process','billing → SPLIT_PENDING','new'],['outbox row','START_WORKER (SPLITTER)','new'],['broker involved?','no','','published later']],ph:'Instead of a distributed transaction',
    p:'BEGIN\n  UPDATE process SET state = SPLIT_PENDING\n  INSERT INTO chenile_process_outbox\n         (START_WORKER, idempotency_key, …)\nCOMMIT\n\nSaving the state and publishing to Kafka\natomically would need XA across the\ndatabase and the broker. The outbox needs\nonly the database\'s own transaction.',
    d:'The process update and the scheduling of the next task are one row each in the same database, committed in one transaction. Either both happen or neither does, and no two-phase commit with the broker is needed. The outbox is a core Chenile component; triggers use it too.'});
  s.push({t:'The dispatcher publishes to this client\'s topic',f:['{P}-q','{P}-spl'],seg:['M540 102 L880 102','M990 134 L990 240 L920 240 L920 262'],ui:()=>ob('0 rows'),hh:'Message',h:[['topic','work-'+c,'new','template work-%{x-chenile-tenant-id}'],['header processType','billing'],['header workerType','SPLITTER'],['header x-chenile-tenant-id',c]],ph:'Per-client topics',
    p:'new QueueBasedProcessStarter(\n    "work-%{x-chenile-tenant-id}")\n\n// or per definition: config.queue\n\nacme   → work-acme   → acme workers\nglobex → work-globex → globex workers',
    d:'The queue starter builds the topic name from a template, filled from the process\'s headers. Each client gets its own topic and its own worker pool, so a client with a huge run cannot hold up the others: no noisy neighbour. A failed publish is retried and ends DEAD after the last attempt.'});
  s.push({t:'The splitter divides the work',f:['{P}-spl','{P}-root'],back:true,seg:['M920 326 L920 350 L1055 350 L1055 412 L760 412 L760 222 L540 222'],ui:()=>setSt('root','SUB_PROCESSES_PENDING · 0/3'),hh:'Event',h:[['event','splitDone','new'],['sub-processes','3'],['root','SUB_PROCESSES_PENDING']],ph:'BillingSplitter (worker jar)',
    p:'class BillingSplitter extends\n  SplitterWorkListener<Month, BillingPart> {\n  // return one BillingPart per account range\n}\n\n→ process-delegate calls the server:\n  splitDone with 3 children',
    d:'The splitter runs in the worker deployable, which never touches the process database. It returns the parts, and process-delegate reports them to the server with splitDone. The root records three sub-processes and waits.'});
  s.push({t:'Children are created and their executors started',f:['{P}-c1','{P}-c2','{P}-c3','{P}-ob'],seg:['M420 254 L420 320'],ui:()=>{['c1','c2','c3'].forEach(k=>setSt(k,'EXECUTING'));ob('6 rows');},hh:'Outbox rows',h:[['CREATE_SUBPROCESS','× 3','','one per child'],['START_WORKER (EXECUTOR)','× 3','new','one per child']],ph:'A leaf process',
    p:'leaf = true  →  EXECUTING\nparentId    = P-1\n\nEXECUTING --statusUpdate--> EXECUTING\nEXECUTING --doneSuccessfully--> PROCESSED\nEXECUTING --doneWithErrors--> PROCESSED_WITH_ERRORS',
    d:'Each child is a process of its own. These are leaves, so they enter EXECUTING, and each entry writes its own START_WORKER row in its own transaction. A child that is not a leaf would split again: the tree is as deep as the definitions say.'});
  s.push({t:'Executors run the parts in parallel',f:['{P}-exe'].concat(fail?['{P}-c2']:[]),seg:['M990 240 L1055 240 L1055 262','M1055 326 L1055 412 L760 412 L760 352 L700 352'],ui:()=>{setSt('c1','PROCESSED');setSt('c2',fail?'PROCESSED_WITH_ERRORS':'PROCESSED');setSt('c3','PROCESSED');ob('3 rows');},hh:'Events',h:[['billing-part 1','doneSuccessfully'],['billing-part 2',fail?'doneWithErrors':'doneSuccessfully','new'],['billing-part 3','doneSuccessfully']],ph:'BillingExecutor (worker jar)',
    p:'class BillingExecutor extends\n  ExecutorWorkListener<BillingPart, Invoices> {\n  // bill one account range\n}'+(fail?'\n\npart 2 throws → doneWithErrors':''),
    d:fail?'The executors work in parallel, on as many worker instances as '+c+'\'s topic has consumers. Part 2 fails: its failure becomes doneWithErrors, and that child ends PROCESSED_WITH_ERRORS.':'The executors work in parallel, on as many worker instances as '+c+'\'s topic has consumers. Scaling them means adding worker instances; the server does not change.'});
  s.push({t:'Each child signals the parent, exactly once',f:['{P}-root'],seg:['M225 320 L225 290 L420 290 L420 254'],ui:()=>{setSt('root','AGGREGATION_PENDING · 3/3');ob('1 row');},hh:'Parent',h:[['SIGNAL_PARENT','× 3','','one per child'],['numCompletedSubProcesses','3 / 3','new'],['errors',fail?'1 (from part 2)':'none','new'],['state','AGGREGATION_PENDING','new']],ph:'Counted once',
    p:'receipt PARENT [P-1, child-id]\n  first time → count it\n  a replay   → skip it\n\nareAllSubProcessesDone:\n  numSubProcesses == numCompletedSubProcesses\n  && splitCompleted',
    d:(fail?'Part 2 signals subProcessDoneWithErrors, which also adds its error to the parent. ':'')+'A receipt keyed by parent and child makes each child count once, even if a signal is delivered twice. When all three are in and the split is complete, the parent moves to AGGREGATION_PENDING and its aggregator is started.'});
  s.push({t:'The aggregator combines the results',f:['{P}-agg','{P}-root'],seg:['M990 240 L1190 240 L1190 262','M1190 326 L1190 350 L1055 350 L1055 412 L760 412 L760 222 L540 222'],ui:()=>setSt('root',fail?'PROCESSED_WITH_ERRORS':'PROCESSED'),hh:'Event',h:[['event','aggregationDone'],['errors on the parent',fail?'1':'0','new'],['state',fail?'PROCESSED_WITH_ERRORS':'PROCESSED','new']],ph:'BillingAggregator (worker jar)',
    p:'class BillingAggregator extends\n  AggregatorWorkListener<Month, Summary, Invoices> {\n  // combine the parts\' outputs\n}\n\nareThereErrors: errors.size() > 0',
    d:'The aggregator receives the children\'s outputs and reports aggregationDone. The parent checks its errors: '+(fail?'it has one, so it ends PROCESSED_WITH_ERRORS.':'there are none, so it ends PROCESSED.')});
  s.push({t:fail?'Completion: a failed run stops the chain':'Completion chains the next process',f:['{P}-done','{P}-succ'],bad:fail,seg:['M420 384 L420 446','M540 475 L580 475'],ui:()=>{$('{P}-dones').textContent=fail?'successful: false':'successful: true';setSt('succ',fail?'not started':'started');ob(fail?'0 rows':'1 row · START_WORKER');},hh:'Chaining',h:[['event','ProcessCompleted','new'],['successor definition','invoicing'],['predecessorProcessType','billing'],['predecessorArgs','OUTPUT','','INPUT, OUTPUT or BOTH'],['receipt','CHAIN [P-1, invoicing]','','created once'],['starts only if','successful = true','new']],ph:'invoicing definition',
    p:'{"processType":"invoicing",\n "predecessorProcessType":"billing",\n "predecessorArgs":"OUTPUT"}\n'+(fail?'\nbilling ended PROCESSED_WITH_ERRORS:\nsuccessful = false, so invoicing\nis not started. The chain stops.':'\nbilling\'s output becomes invoicing\'s\ninput; its own run begins.')+'\n\nEvery terminal process emits ProcessCompleted;\nonly a successful one starts the definitions\nthat name its processType.',
    d:fail?'The terminal state writes EMIT_COMPLETED, and ProcessCompleted is raised with successful: false. Only a successful run starts its successors, so invoicing does not run on a partly billed month; other subscribers can still react, for example by alerting someone.':'The terminal state writes EMIT_COMPLETED. ProcessCompleted is raised, and every definition that names billing as its predecessor starts as a new process, once, with billing\'s output as its input. Multi-step pipelines are chained by data, not code.'});
  s.push({t:'The operations UI shows the whole run',f:['{P}-ui','{P}-trig'],back:true,seg:['M150 446 L150 136'],ui:()=>{},hh:'process-ui',h:[['executions','the trigger · DONE','','trigger history'],['processes','billing, 3 parts'+(fail?'':', invoicing'),'','filter by type, status, trigger'],['trace','trigger → root → parts'+(fail?'':' → successor'),'new','causal graph and timeline']],ph:'Management API',
    p:'GET /process-management/api/executions\nGET /process-management/api/processes\nGET /process-management/api/trace\n      ?triggerId=…\nPOST /schedules   (cron, Quartz syntax)\nPOST /triggers    (start a run by hand)',
    d:'Because every trigger is recorded and every process keeps its trigger, parent and predecessor ids, the React console can show what was triggered, which processes it started, their states, and the whole chain as a clickable graph. It also manages cron schedules and definitions.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: a Chenile process management run. A trigger (POST /trigger, a cron schedule or a file watcher) is\n  recorded as a DISPATCH_TRIGGER outbox row; its dispatch raises ProcessCreate and the root process enters SPLIT_PENDING;\n  every state change and its next task commit in one local transaction (no XA); the dispatcher publishes a\n  WorkListenerInput to a per-client topic (QueueBasedProcessStarter topic template); the worker deployable's typed\n  splitter, executors and aggregator report back over HTTP; children signal the parent once (PARENT receipt); the\n  terminal state emits ProcessCompleted, which chains successor definitions (CHAIN receipt); process-ui reads the\n  trigger history, processes and trace. Source of truth: chenile-process-management (process-states.xml,\n  ProcessEntryAction, chenile-outbox, trigger-service, QueueBasedProcessStarter, process-delegate, process-ui).",
 'A process run: trigger, split, parallel execution, aggregation and chaining',
 'A trigger is recorded in the durable outbox and creates a billing root process. Its state change and the next task commit together in the database, with no distributed transaction. The dispatcher publishes the work to the client\'s own topic, consumed by a separate worker deployable; the splitter divides it into three parts, each a child process with its own executor; each child signals the parent once; the aggregator combines the results; ProcessCompleted starts the successor process, invoicing. The operations UI shows the trigger, the processes and the chain. Variants show a failing part and a second client with its own topic.',
 '0 10 1280 530', svg,
 [('run','scenario',[('ok','all parts succeed'),('fail','part 2 fails')]),('client','client',[('acme','acme'),('globex','globex')])], js)
html=html.replace("function show(k){","function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'process-schematic.html'), 'w').write(html)
print(len(html))
