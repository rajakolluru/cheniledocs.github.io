import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'jg'
STAGES = [('inp', 'inputs, validated', 'config merged · sinceVersion'), ('hook', 'init hook', 'postInputCapture: Java or JS'),
          ('rnd', 'copy and render', '.mustache · .peb'), ('tags', 'path tags', '__x__ · _DoT_ · %%k=v%% · .filelist'),
          ('inc', 'included blueprints', '%{{blueprint attrs}}'), ('rec', 'record and Git', '.jgen/generation.json')]
st = ''
for k, (gid, t, sub) in enumerate(STAGES):
    y = 40 + k * 70
    st += box(P, gid, 330, y, 320, 56, 'acc' if gid in ('rnd', 'tags') else 'bx', t, sub, sub_id=gid + '-s', mono=True)
    if k < len(STAGES) - 1:
        st += f'<line class="cn" x1="490" y1="{y + 56}" x2="490" y2="{y + 68}" marker-end="url(#{P}ar)"/>'
svg = f'''
{box(P, 'you', 30, 50, 250, 64, 'src', 'jgen', 'interactive prompts', sub_id='you-s', mono=True)}
{box(P, 'cfg', 30, 170, 250, 64, 'bx', 'config', 'com.mycompany · chenileVersion', mono=True)}
{box(P, 'reg', 30, 290, 250, 64, 'bx', 'blueprint registry', 'META-INF/blueprint.json', mono=True)}
<text class="grp" x="330" y="30">processors.xml</text>
{st}
<g id="{P}-tpl"><rect class="bx" x="700" y="40" width="270" height="200" rx="10"/>
<text class="ttl" x="835" y="62" text-anchor="middle" dominant-baseline="central">template folder</text>
<text class="mono" style="white-space:pre" x="712" y="92" id="{P}-a1"></text><text class="mono" style="white-space:pre" x="712" y="114" id="{P}-a2"></text>
<text class="mono" style="white-space:pre" x="712" y="136" id="{P}-a3"></text><text class="mono" style="white-space:pre" x="712" y="158" id="{P}-a4"></text>
<text class="mono" style="white-space:pre" x="712" y="180" id="{P}-a5"></text><text class="mono" style="white-space:pre" x="712" y="202" id="{P}-a6"></text>
<text class="mono" style="white-space:pre" x="712" y="224" id="{P}-a7"></text></g>
<g id="{P}-out"><rect class="pub" x="1000" y="40" width="260" height="400" rx="10"/>
<text class="ttl" x="1130" y="62" text-anchor="middle" dominant-baseline="central">generated project</text>
''' + ''.join(f'<text class="mono" style="white-space:pre" x="1012" y="{92 + 24 * i}" id="{P}-o{i}"></text>' for i in range(15)) + f'''</g>
<line class="cn" x1="280" y1="82" x2="328" y2="68" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="280" y1="202" x2="328" y2="80" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="280" y1="322" x2="328" y2="90" marker-end="url(#{P}ar)"/>
<line class="cn dash" x1="698" y1="140" x2="652" y2="208" marker-end="url(#{P}ar)"/>
<path class="cn" d="M650 278 L675 278 L675 300 L998 300" marker-end="url(#{P}ar)"/>
<text class="mono" x="700" y="330">jgen -r replays the record</text>
<text class="mono" x="700" y="348">after a blueprint update</text>
'''
js = r'''
const T={svc:['__service__/','  __service__-api/','  __service__-service/','    …/__Service__ServiceImpl…','    …/%%jpa=true%%/dao/…','    features/%%jpa=true%%/…','  %%gitInit=true%%/.gitignore'],
 pm:['__application__/','  %{{minimonolith role=server}}/','  %{{minimonolith role=worker}}/','  %{{chenile-process-worker-set}}/','  __application__-server-service/','  __application__-worker-listener/','  run-workers.sh.mustache']};
const O={svc:['orders/','  pom.xml','  orders-api/…/Orders.java','  orders-api/…/OrdersService.java','  orders-service/','    …/OrdersServiceImpl.java','    …/OrdersController.java','    …/dao/OrdersRepository.java','    …/OrdersConfiguration.java','    features/service.feature','    bdd/CukesRestTest.java','  .gitignore','  .jgen/generation.json'],
 pm:['fulfil/','  pom.xml','  fulfil-server/ (a minimonolith)','  fulfil-worker/ (a minimonolith)','  fulfil-workers/','    pick-worker/  pack-worker/','  fulfil-server-service/','  fulfil-worker-listener/','  fulfil-server-config/','  run-server.sh  run-workers.sh','  .jgen/generation.json']};
function setT(n){const t=T[S.bp];for(let i=0;i<7;i++)$('{P}-a'+(i+1)).textContent=i<n?t[i]:'';}
function setO(n){const o=O[S.bp];for(let i=0;i<15;i++)$('{P}-o'+i).textContent=i<n?(o[i]||''):'';}
function labels(){
  const f=S.inp==='file';
  $('{P}-you-s').textContent=f?'jgen -f orders/input-file.json':'interactive prompts';
  setT(0);setO(0);
}
function build(){
  const pm=S.bp==='pm',f=S.inp==='file',s=[];
  const name=pm?'fulfil':'orders';
  s.push({t:'Pick a blueprint, give its inputs',f:['{P}-you','{P}-reg'],seg:['M155 60 L155 114'],hh:pm?'chenile-process-management':'chenile-service',h:pm?[['application','fulfil'],['processSpec','defs.json','','the processes'],['scheduleSpec','schedules.json'],['transport','kafka'],['workTopic','fulfil-work']]:[['service','orders','new'],['serviceVersion','0.0.1'],['jpa','true','new'],['security','false'],['enableMCP','false']],ph:f?'orders.json (jgen -f)':'Interactive',
    p:f?(pm?'{ "blueprint": "chenile-process-management",\n  "application": "fulfil",\n  "processSpec": "defs.json",\n  "scheduleSpec": "schedules.json",\n  "transport": "kafka",\n  "workTopic": "fulfil-work" }':'{ "blueprint": "chenile-service",\n  "service": "orders",\n  "serviceVersion": "0.0.1",\n  "jpa": true, "security": false }\n\n# jgen -g chenile-service -o orders.json\n# writes a sample like this'):'$ jgen\n? blueprint  › '+(pm?'chenile-process-management':'chenile-service')+'\n? '+(pm?'application':'service')+'    › '+name+'\n? '+(pm?'processSpec':'jpa')+'        › '+(pm?'defs.json':'y')+'\n…',
    d:'Every blueprint on the classpath declares its inputs in META-INF/blueprint.json. jgen asks for them one by one, or reads them all from a JSON file so generation can run in a script or CI.'});
  s.push({t:'Inputs are merged and validated',f:['{P}-inp','{P}-cfg'],seg:['M280 82 L330 68'],hh:'Before any file is written',h:[[pm?'application':'service',name+' · JAVA_IDENTIFIER','new','valid'],['com, company, org','from the config','new','the package'],['sinceVersion',pm?'2.1.32':'2.1.37','','≤ config chenileVersion'],['defaults','filled in']],ph:'blueprint.json (excerpt)',
    p:pm?'{ "name": "chenile-process-management",\n  "sinceVersion": "2.1.32",\n  "inputFields": [\n    { "name": "application",\n      "validation": "JAVA_IDENTIFIER" },\n    { "name": "workTopic",\n      "validation": "KAFKA_TOPIC" }, … ] }':'{ "name": "chenile-service",\n  "sinceVersion": "2.1.37",\n  "templateFolder": "service-template",\n  "inputFields": [\n    { "name": "service",\n      "validation": "JAVA_IDENTIFIER" },\n    { "name": "jpa", "type": "BOOLEAN" }, … ] }',
    d:'Config defaults such as the package and the Chenile version are merged in, every field is checked against its declared rule, and a blueprint newer than the configured Chenile version is refused, all before a single file is written.'});
  s.push({t:'The blueprint\'s hook adds derived values',f:['{P}-hook'],seg:['M490 96 L490 110'],hh:'postInputCapture',h:pm?[['reads','defs.json and schedules.json'],['derives','worker modules, queues, crontabs','new'],['childBlueprintInputs','inputs for each included blueprint','new']]:[['Service','Orders','new','capitalized for class names']],ph:pm?'InitProcessManagementBlueprint':'InitServiceBlueprint',
    p:pm?'// a Java hook can read the spec files and\n// compute everything the templates need,\n// including the inputs of the blueprints\n// this one includes':'blueprintConfig.postInputCaptureHook = map -> {\n  String s = (String) map.get("service");\n  map.put("Service", CapUtils.capitalizeFirst(s));\n};\n\n// or, without a build, scripts/hooks.js in a\n// GraalJS sandbox: postInputCapture(inputs, jgen)',
    d:pm?'The process blueprint\'s hook reads the process definitions and works out the modules, queues and schedules to generate, and the inputs each included blueprint will get.':'A hook computes values the templates need from the inputs, here the capitalized name used in class names. Hooks are Java, or JavaScript in a sandbox for blueprints that ship only templates.'});
  s.push({t:'The template folder is copied and rendered',f:['{P}-rnd','{P}-tpl'],seg:['M490 166 L490 180','M700 140 L650 208'],ui:()=>setT(7),hh:'Templates',h:[['*.mustache','rendered, suffix dropped','new'],['*.peb','Pebble, if the blueprint requires it'],['other files','copied as they are'],['names','not yet replaced']],ph:pm?'pom.xml.mustache (excerpt)':'__Service__ServiceImpl.java.mustache',
    p:pm?'<modules>\n  <module>{{application}}-server</module>\n  <module>{{application}}-worker</module>\n  …\n</modules>':'package {{com}}.{{company}}.{{org}}.{{service}}.service.impl;\n\npublic class {{Service}}ServiceImpl\n        implements {{Service}}Service {\n  {{#jpa}}@Autowired {{Service}}Repository repo;{{/jpa}}\n  …\n}',
    d:'The whole template folder is copied to the destination and every template file is rendered with the input map. File contents are now final; the names still carry placeholders.'});
  s.push({t:'Path tags shape the tree',f:['{P}-tags','{P}-out'],seg:['M490 236 L490 250'],ui:()=>{setT(7);setO(pm?2:12);},hh:'In order',h:[['.filelist','split into several files'],['__service__ → '+name,'placeholders in names','new'],['_DoT_gitignore → .gitignore','dots in names'],['%%jpa=true%%','kept: its contents move up',pm?'':'new'],['%%jpa=false%%','dropped',pm?'':'new']],ph:'One blueprint, many shapes',
    p:'__service__/__service__-service\n  → orders/orders-service\n\nconfiguration/%%jpa=true%%/dao/…\n  jpa = true  → configuration/dao/…\n  jpa = false → (folder removed)',
    d:'Placeholders in file and folder names are replaced, _DoT_ becomes a dot, and conditional folders are kept or dropped by the inputs, so one template tree yields the variant the inputs ask for.'});
  if(pm){
    s.push({t:'Included blueprints generate their parts',f:['{P}-inc','{P}-out'],seg:['M490 306 L490 320'],ui:()=>{setT(7);setO(10);},hh:'Aggregation',h:[['%{{minimonolith role=server}}','a full minimonolith, as fulfil-server','new'],['%{{minimonolith role=worker}}','another, as fulfil-worker','new'],['%{{chenile-process-worker-set}}','one module per process definition','new'],['each','runs its own whole pipeline']],ph:'Composition',
      p:'// the enclosing blueprint computes each\n// child\'s inputs from its own:\nchildBlueprintInputs = (map, blueprint, attrs) ->\n    "worker".equals(attrs.get("role"))\n        ? workerInputs(map) : serverInputs(map);',
      d:'A folder named %{{blueprint attributes}} runs another registered blueprint in its place, with inputs the enclosing blueprint computes. The process blueprint is mostly composition: two minimonoliths and a set of worker modules, each generated by its own blueprint.'});
  }
  s.push({t:'The run is recorded',f:['{P}-rec','{P}-out'],back:true,seg:['M490 '+(pm?376:306)+' L490 390','M650 418 L675 418 L675 300 L1000 300'],ui:()=>{setT(7);setO(15);},hh:'.jgen/generation.json',h:[['blueprint',pm?'chenile-process-management':'chenile-service'],['inputs','all of them'],['extensions','engines and path tags used'],['Git','a local repository, if asked','new']],ph:'Regenerate later',
    p:'$ jgen -r\n# reads .jgen/generation.json and generates\n# again with the same inputs, for example\n# after upgrading the blueprint\n\n# a project generated with an extension\n# refuses to regenerate without it',
    d:'jgen writes what it did, blueprint, inputs and extensions, into the project. Running jgen -r later regenerates with the same inputs, which is how a project picks up an improved blueprint. The result is a buildable project with its Cucumber tests already in place.'});
  return s;
}
'''
html = build(P,
 "  Animated schematic: JGen (chenile-gen/jgen). Blueprints are discovered from META-INF/blueprint.json; inputs come from prompts\n  or -f; jgen-base/src/main/resources/org/chenile/jgen/template/processors.xml merges config, validates (sinceVersion, field rules),\n  runs init hooks (Java or GraalJS), copies and renders templates (Mustache, Pebble), applies path tags (filelist, __placeholder__,\n  _DoT_, %%key=value%%), expands %{{blueprint attrs}} with childBlueprintInputs, post hooks, writes .jgen/generation.json, inits Git.",
 'JGen: from a blueprint and a few answers to a buildable project',
 'You choose a blueprint and give its inputs, interactively or from a JSON file. JGen merges configuration defaults and validates every input and the blueprint\'s minimum Chenile version, runs the blueprint\'s hook to derive values, copies and renders the template folder, then lets path tags rename files, add dots and keep or drop conditional folders. A blueprint can include other blueprints, which generate their own parts. The run is recorded so the project can be regenerated later.',
 '0 10 1280 470', svg,
 [('bp', 'blueprint', [('svc', 'chenile-service'), ('pm', 'chenile-process-management')]),
  ('inp', 'inputs', [('ask', 'interactive'), ('file', 'from a file')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
# the templates shown contain {{…}}: keep Liquid away from everything after the comment
head, tail = html.split('{% endcomment %}', 1)
html = head + '{% endcomment %}{% raw %}' + tail + '{% endraw %}\n'
open(os.path.join(HERE, '..', '..', '_includes', 'jgen-schematic.html'), 'w').write(html)
print(len(html))
