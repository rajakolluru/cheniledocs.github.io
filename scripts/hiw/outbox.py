import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='ob'
svg=f'''
<rect x="30" y="44" width="440" height="236" rx="12" fill="none" stroke="#f89038" stroke-opacity=".45" stroke-dasharray="7 5"/>
<text class="grp" x="46" y="36">one local database transaction</text>
{box(P,'svc',50,70,190,64,'acc','state change','process P-1 → EXECUTING',mono=True)}
{box(P,'prod',260,70,190,64,'acc','command producer','which consequences?',)}
{box(P,'proc',50,190,190,64,'bx','process_table','UPDATE state',mono=True)}
{box(P,'ins',260,190,190,64,'bx','INSERT outbox row','ON CONFLICT DO NOTHING',mono=True)}
<g id="{P}-tbl"><rect class="acc" x="520" y="120" width="320" height="150" rx="10"/>
<text class="ttl" x="680" y="146" text-anchor="middle" dominant-baseline="central">chenile_process_outbox</text>
<text class="mono" x="540" y="178">START_WORKER · key P-1:EXECUTOR</text>
<text class="mono hot" x="540" y="202" id="{P}-st">status: (no row yet)</text>
<text class="mono" x="540" y="226" id="{P}-att">attempt 0</text>
<text class="mono" x="540" y="250" id="{P}-own">no claim</text></g>
<text class="mono" x="520" y="294">retry 1 s, 2 s, 4 s… ≤ 60 s · 5 tries</text>
{box(P,'ra',890,60,170,64,'bx','dispatcher · A','poll · SKIP LOCKED',sub_id='ra-s',mono=True)}
{box(P,'rb',1080,60,170,64,'bx','dispatcher · B','poll · SKIP LOCKED',sub_id='rb-s',mono=True)}
{box(P,'reg',890,190,360,64,'alt','command registry','START_WORKER → StartWorkerCommand',mono=True)}
{box(P,'topic',890,330,170,64,'pub','topic','WorkListenerInput',mono=True)}
{box(P,'rcpt',1080,330,170,64,'bx','receipts','WORKER P-1:EXECUTOR',mono=True)}
{box(P,'ops',520,340,320,64,'bx','operator','deadCount · replayDead(id)',sub_id='ops-s',mono=True)}
<line class="cn" x1="240" y1="102" x2="258" y2="102" marker-end="url(#{P}ar)"/>
<line class="cn" x1="145" y1="134" x2="145" y2="188" marker-end="url(#{P}ar)"/>
<line class="cn" x1="355" y1="134" x2="355" y2="188" marker-end="url(#{P}ar)"/>
<path class="cn" d="M450 222 L480 222 L480 195 L518 195" marker-end="url(#{P}ar)"/>
<path class="cn" d="M840 160 L870 160 L870 92 L888 92" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M870 92 L870 40 L1165 40 L1165 58" marker-end="url(#{P}ar)"/>
<line class="cn" x1="975" y1="124" x2="975" y2="188" marker-end="url(#{P}ar)"/>
<line class="cn" x1="1165" y1="124" x2="1165" y2="188" marker-end="url(#{P}ar)"/>
<line class="cn" x1="975" y1="254" x2="975" y2="328" marker-end="url(#{P}ar)"/>
<line class="cn" x1="1165" y1="254" x2="1165" y2="328" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M890 230 L860 230 L860 250 L842 250" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="820" y1="338" x2="820" y2="272" marker-end="url(#{P}ar)"/>
<text class="mono" x="866" y="430">publish is at least once: receivers dedupe on dispatchId</text>
'''
js=r'''
function row(st,att,own){$('{P}-st').textContent='status: '+st;$('{P}-att').textContent='attempt '+att;$('{P}-own').textContent=own;}
function labels(){row('(no row yet)',0,'no claim');$('{P}-ra-s').textContent='poll · SKIP LOCKED';$('{P}-rb-s').textContent='poll · SKIP LOCKED';$('{P}-ops-s').textContent='deadCount · replayDead(id)';}
function build(){
  const run=S.run,s=[];
  s.push({t:'A state change decides its consequences',f:['{P}-svc','{P}-prod'],seg:['M240 102 L260 102'],ui:()=>row('(no row yet)',0,'no claim'),hh:'In the business transaction',h:[['transition','P-1 → EXECUTING'],['producer','OutboxCommandProducer<ProcessTransition>'],['shouldEnqueue','StartWorkerCommand: yes','new','no writes, just a decision'],['others','CreateSubProcess, SignalParent, EmitCompleted: no']],ph:'ProcessEntryAction',
    p:'// saves the process, then:\ncommands.enqueue(\n    new ProcessTransition(process, toState));\n\n// each registered command asks:\n//   shouldEnqueue(transition)?  (no writes)\n//   enqueue(transition)         (one row)',
    d:'A process has just entered EXECUTING, so a worker must start. The code does not start it. It asks each registered command whether this transition needs it; StartWorkerCommand says yes.'});
  s.push({t:'State and next task commit together',f:['{P}-proc','{P}-ins','{P}-tbl'],seg:['M145 134 L145 190','M355 134 L355 190','M450 222 L480 222 L480 195 L520 195'],ui:()=>row('PENDING',0,'visible now'),hh:'One transaction',h:[['UPDATE process_table','state = EXECUTING','new'],['INSERT outbox','START_WORKER · PENDING','new'],['idempotency_key','P-1:EXECUTOR','','unique'],['broker involved?','no','','published later']],ph:'Why not publish here',
    p:'BEGIN\n  UPDATE process_table SET state = \'EXECUTING\' …\n  INSERT INTO chenile_process_outbox (…)\n    VALUES (…, \'START_WORKER\', \'P-1:EXECUTOR\', …)\n    ON CONFLICT DO NOTHING\nCOMMIT\n\nsave, then publish  → a crash in between\n                       loses the publish\npublish, then save  → a rollback leaves a\n                       worker for nothing\nboth atomically     → XA with the broker',
    d:'The new state and the command that carries out its consequence are written in one local transaction: both commit or neither does. No distributed transaction with the broker is needed. ON CONFLICT DO NOTHING turns a duplicate into a no-op without aborting the business transaction.'});
  s.push({t:'One replica claims it; the others skip it',f:['{P}-ra','{P}-rb','{P}-tbl'],seg:['M840 160 L870 160 L870 92 L890 92'],ui:()=>{row('RUNNING',1,'claim A-7f3 · lease 300 s');$('{P}-ra-s').textContent='claimed P-1:EXECUTOR';$('{P}-rb-s').textContent='skipped (locked)';},hh:'claimNext',h:[['status','RUNNING','new'],['attempt','1','new'],['claim_token','A-7f3','new','fences every later write'],['locked_until','now + 300 s','new','the lease']],ph:'claimNext (one statement each)',
    p:'SELECT * FROM chenile_process_outbox\n WHERE (status = \'PENDING\'\n    OR (status = \'RUNNING\' AND locked_until < now))\n   AND visible_after <= now AND attempt < 5\n ORDER BY visible_after, created_at, id\n LIMIT 1 FOR UPDATE SKIP LOCKED\n\nUPDATE … SET status = \'RUNNING\', attempt = 1,\n  claim_token = \'A-7f3\', locked_until = …',
    d:'Every replica polls the table, every second by default. FOR UPDATE SKIP LOCKED gives the row to exactly one of them; the others move on to other rows. The claim gets a fresh token and a lease.'});
  s.push({t:'The registry finds the command, in the row\'s context',f:['{P}-reg','{P}-ra'],seg:['M975 124 L975 190'],ui:()=>{},hh:'handleAndComplete',h:[['re-check','status RUNNING, token A-7f3','','under a row lock'],['command_type','START_WORKER'],['lifecycle','StartWorkerCommand','new','registered by type'],['context','tenant acme + execution headers','new','from the row']],ph:'OutboxCommandLifecycle<C>',
    p:'String type();\nboolean shouldEnqueue(C context);\nvoid enqueue(C context);\nMap<String,String> executionHeaders(\n    OutboxCommand command);\nvoid dispatch(OutboxCommand command);\nvoid onDead(OutboxCommand command);',
    d:'In a new transaction the replica locks the row again and checks it still owns the claim. The registry maps the stored type to its command; a new kind of command is just another bean. The tenant and headers saved with the row are installed, so the work runs as the original request did.'});
  if(run==='ok'){
    s.push({t:'Dispatch: the effect, with its receipt',f:['{P}-topic','{P}-rcpt'],seg:['M975 254 L975 330','M1165 254 L1165 330'],ui:()=>{},hh:'In the handler transaction',h:[['receipt WORKER','P-1:EXECUTOR','new','first time → run'],['publish','WorkListenerInput → work-acme','new'],['dispatchId','carried in the message','','for the receiver']],ph:'StartWorkerCommand.dispatch',
      p:'if (!outbox.checkIdempotency("WORKER",\n        processId + ":" + workerType))\n    return;            // already done once\nworkerStarter.start(workerDto);\n\n// the receipt is an INSERT … ON CONFLICT\n// DO NOTHING in this same transaction',
      d:'The command carries out its effect. A receipt keyed by the business identity makes the local part happen once, even if the command runs again. The publish to the broker cannot be rolled back, so it is at least once, and the receiver ignores a dispatchId it has seen.'});
    s.push({t:'Acknowledged in the same transaction',f:['{P}-tbl'],seg:['M890 230 L860 230 L860 250 L840 250'],ui:()=>{row('DONE',1,'claim released');$('{P}-ra-s').textContent='acknowledged';},hh:'acknowledge',h:[['UPDATE … WHERE claim_token = A-7f3','1 row','new','still the owner'],['status','DONE','new'],['commits with','the handler\'s changes and receipt']],ph:'The fence',
      p:'UPDATE chenile_process_outbox\n   SET status = \'DONE\', claim_token = NULL, …\n WHERE id = ? AND status = \'RUNNING\'\n   AND claim_token = \'A-7f3\'\n\n1 row  → this replica still owned it\n0 rows → it lost the lease: roll back',
      d:'Marking the row done is one conditional update. It succeeds only if this replica still holds the claim, and it commits together with the handler\'s local changes and receipt. The consequence of the state change has now happened, exactly once for everything in the database.'});
  } else if(run==='crash'){
    s.push({t:'Replica A dies in the middle',f:['{P}-ra','{P}-topic'],bad:true,seg:['M975 254 L975 330'],ui:()=>{$('{P}-ra-s').textContent='crashed mid-dispatch';},hh:'What survives',h:[['row','RUNNING · token A-7f3','','committed at claim'],['handler transaction','rolled back','new','receipt not kept'],['publish','may or may not have gone out']],ph:'Nothing is lost',
      p:'claim      committed  (its own transaction)\nhandler    not committed → rolled back\nrow        still RUNNING, lease running out\n\nNo one has to notice the crash: the\nlease does the remembering.',
      d:'Replica A crashes while dispatching. Its handler transaction never commits, so its receipt and local changes vanish with it. The row stays RUNNING with A\'s lease, which will run out.'});
    s.push({t:'The lease runs out; B takes over',f:['{P}-rb','{P}-tbl'],seg:['M870 92 L870 40 L1165 40 L1165 60'],ui:()=>{row('RUNNING',2,'claim B-21c · lease 300 s');$('{P}-rb-s').textContent='reclaimed after lease';},hh:'claimNext on B',h:[['condition','RUNNING and locked_until < now'],['attempt','2','new'],['claim_token','B-21c','new','A\'s token is now stale']],ph:'Reclaiming',
      p:'… OR (status = \'RUNNING\'\n       AND locked_until < now) …\n\nA lease that ran out on the last allowed\nattempt is swept to DEAD instead.',
      d:'Once the lease expires, any replica may claim the row again. B gets it with attempt 2 and a new token, runs the command, and its receipt makes the local effect happen once.'});
    s.push({t:'B finishes; A\'s late write is fenced off',f:['{P}-rb','{P}-rcpt','{P}-tbl'],seg:['M1165 254 L1165 330','M890 230 L860 230 L860 250 L840 250'],ui:()=>{row('DONE',2,'claim released');$('{P}-rb-s').textContent='acknowledged';$('{P}-ra-s').textContent='late ack: 0 rows';},hh:'Two acknowledgements',h:[['B: WHERE claim_token = B-21c','1 row → DONE','new'],['A, back from a pause: token A-7f3','0 rows → rolled back','new'],['publish','possibly twice','','receivers dedupe on dispatchId']],ph:'Why tokens',
      p:'A replica that was only paused (a long GC,\na network partition) may wake up and try to\nfinish. Its acknowledgement matches no row,\nso its transaction rolls back and nothing\nit did locally is kept.',
      d:'B acknowledges and the row is DONE. If A was only paused and comes back, its acknowledgement updates nothing and its transaction rolls back. Local effects happened once; the broker message may have gone out twice, which is why receivers deduplicate.'});
  } else {
    s.push({t:'Dispatch fails',f:['{P}-topic','{P}-tbl'],bad:true,seg:['M975 254 L975 330','M890 230 L860 230 L860 250 L840 250'],ui:()=>row('PENDING',1,'visible in 1 s'),hh:'markFailure',h:[['error','broker unavailable','new'],['status','PENDING','new','not exhausted'],['visible_after','now + 1 s','new','backoff for attempt 1']],ph:'OutboxRetryPolicy',
      p:'initialIntervalMillis = 1000\nbackoffCoefficient    = 2.0\nmaxIntervalMillis     = 60000\nmaxAttempts           = 5\n\nattempt 1 → 1 s, 2 → 2 s, 3 → 4 s, 4 → 8 s\nattempt 5 fails → DEAD',
      d:'The handler throws, so its transaction rolls back. The owning replica records the failure: the row goes back to PENDING, invisible until its backoff has passed.'});
    s.push({t:'Retries back off, then the row is dead',f:['{P}-tbl','{P}-ops'],bad:true,seg:['M820 340 L820 272'],ui:()=>{row('DEAD',5,'no claim');$('{P}-ops-s').textContent='deadCount = 1 · alert';},hh:'After five attempts',h:[['attempts 2–4','after 2 s, 4 s, 8 s','','each fails'],['attempt 5','fails → DEAD','new'],['onDead','StartWorkerCommand ends P-1 with doneWithErrors','new','so the tree unwinds'],['poller log','DEAD commands require intervention']],ph:'Never forever',
      p:'A command does not loop. After the last\nattempt it is DEAD and the poller logs it\nevery cycle (deadCount). Its onDead hook\nruns once: START_WORKER drives the process\nto its error state instead of leaving it\nwaiting; other commands wait for replay.',
      d:'Each retry waits twice as long. After the fifth failure the row is DEAD. StartWorkerCommand\'s onDead ends the process with errors so nothing waits forever; for other commands an operator decides.'});
    s.push({t:'An operator fixes the cause and replays',f:['{P}-ops','{P}-tbl'],seg:['M820 340 L820 272'],ui:()=>{row('PENDING',0,'replayed · visible now');$('{P}-ops-s').textContent='replayDead(id)';},hh:'replayDead',h:[['status','DEAD → PENDING','new'],['attempt','0','new'],['idempotency_key, receipts','kept','','effects already done stay done']],ph:'Replay keeps identity',
      p:'UPDATE chenile_process_outbox\n   SET status = \'PENDING\', attempt = 0,\n       visible_after = now\n WHERE id = ? AND status = \'DEAD\'\n\nNever delete receipts to "help" a replay:\nthey record effects that already committed.',
      d:'Once the cause is fixed, replay puts the same row back in the queue. It keeps its identity and the receipts stay, so any effect that already committed is not repeated.'});
  }
  return s;
}
'''
html=build(P,
 "  Animated schematic: Chenile's durable transactional outbox (chenile-outbox). A state change asks each registered\n  OutboxCommandLifecycle whether it needs a consequence (shouldEnqueue) and enqueues a row in the SAME local transaction\n  (INSERT ... ON CONFLICT DO NOTHING on a unique idempotency key). OutboxDispatcher replicas claim rows with\n  SELECT ... FOR UPDATE SKIP LOCKED, a claim token and a lease; handleAndComplete re-locks and validates the claim,\n  installs the row's tenant and execution headers, dispatches through OutboxCommandRegistry and acknowledges with\n  UPDATE ... WHERE claim_token=? in the handler's transaction. Failures back off (OutboxRetryPolicy) to DEAD, onDead,\n  and replayDead. Source of truth: chenile-process-management/chenile-outbox (ProcessOutboxRepository, OutboxDispatcher).",
 'The durable outbox: a state change and its next task, committed together',
 'A process enters a new state. Instead of starting a worker directly, it writes the new state and a START_WORKER row in one local database transaction. Dispatcher replicas poll the outbox; one claims the row with a lease and a claim token, finds its command through the registry, carries out the effect with a receipt and acknowledges the row in the same transaction. Variants show a replica dying mid-dispatch, with another taking over after the lease, and a command that keeps failing, backs off, goes dead and is replayed.',
 '0 10 1280 440', svg,
 [('run','scenario',[('ok','succeeds'),('crash','replica dies mid-dispatch'),('fail','keeps failing')])], js)
html=html.replace("function show(k){","function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'outbox-schematic.html'), 'w').write(html)
print(len(html))
