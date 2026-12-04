import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'jx'
STAGES = [('disc', 'discover extensions', 'at start-up · ServiceLoader'), ('load', 'load the blueprint', 'requires · rule names'),
          ('val', 'validate inputs', 'built-in and pack rules'), ('help', 'helpers', 'Mustache lambdas · filters · jgen.*'),
          ('rnd', 'render templates', 'engine chosen by file extension'), ('tags', 'path tags', 'one pass per tag, by order'),
          ('rec', 'generation record', 'kind:name@version')]
st = ''
for k, (gid, t, sub) in enumerate(STAGES):
    y = 40 + k * 64
    st += box(P, gid, 330, y, 330, 50, 'bx', t, sub, sub_id=gid + '-s', mono=True)
    if k < len(STAGES) - 1:
        st += f'<line class="cn" x1="495" y1="{y + 50}" x2="495" y2="{y + 62}" marker-end="url(#{P}ar)"/>'
svg = f'''
<text class="grp" x="30" y="30">~/.jgen/blueprints/bp-demo.jar</text>
{box(P, 'eng', 30, 44, 250, 64, 'alt', 'TemplateEngine', 'demo-subst · .demo files', mono=True)}
{box(P, 'pack', 30, 128, 250, 64, 'alt', 'LanguagePack', 'demo · DEMO_LABEL · demoLabel', mono=True)}
{box(P, 'tag', 30, 212, 250, 64, 'alt', 'PathTag', 'demo-kebab · ++key++ · order 250', mono=True)}
<g id="{P}-svc"><rect class="src" x="30" y="296" width="250" height="96" rx="6"/>
<text class="ttl" x="155" y="316" text-anchor="middle" dominant-baseline="central">META-INF/services/</text>
<text class="mono" x="42" y="344">…ext.TemplateEngine</text>
<text class="mono" x="42" y="362">…ext.LanguagePack</text>
<text class="mono" x="42" y="380">…template.tags.PathTag</text></g>
{box(P, 'bp', 30, 412, 250, 58, 'svc', 'blueprint.json', '"requires": ["demo-kebab", …]', sub_id='bp-s', mono=True)}
<text class="grp" x="330" y="30">JGen generation</text>
{st}
<g id="{P}-tree"><rect class="pub" x="710" y="40" width="540" height="270" rx="10"/>
<text class="ttl" x="980" y="62" text-anchor="middle" dominant-baseline="central">template folder → generated project</text>
''' + ''.join(f'<text class="mono" style="white-space:pre" x="726" y="{94 + 24 * i}" id="{P}-f{i}"></text>' for i in range(9)) + f'''</g>
<g id="{P}-recb"><rect class="bx" x="710" y="330" width="540" height="140" rx="10"/>
<text class="ttl" x="980" y="352" text-anchor="middle" dominant-baseline="central">.jgen/generation.json</text>
''' + ''.join(f'<text class="mono" style="white-space:pre" x="726" y="{384 + 22 * i}" id="{P}-r{i}"></text>' for i in range(4)) + f'''</g>
<path class="cn dash" d="M280 76 L305 76 L305 65 L328 65" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M280 160 L305 160 L305 65" />
<path class="cn dash" d="M280 244 L305 244 L305 160" />
<path class="cn dash" d="M280 441 L315 441 L315 129 L328 129" marker-end="url(#{P}ar)"/>
<line class="cn" x1="660" y1="361" x2="708" y2="200" marker-end="url(#{P}ar)"/>
<line class="cn" x1="660" y1="425" x2="708" y2="250" marker-end="url(#{P}ar)"/>
<line class="cn" x1="660" y1="449" x2="708" y2="400" marker-end="url(#{P}ar)"/>
'''
js = r'''
const TREE={
 eng:['template  NOTES.md.demo','template  pom.xml.mustache','','project   NOTES.md      ← demo-subst','project   pom.xml       ← mustache'],
 pack:['input     label = "Order Desk"   ✗ DEMO_LABEL','input     label = "order-desk"   ✓','template  README.md.mustache','          {{#demoLabel}}{{projectName}}{{/demoLabel}}','project   README.md: order-desk'],
 tag:['template  __projectName__/++projectName++.md','','200 placeholder  → orderDesk/++projectName++.md','250 demo-kebab   → orderDesk/order-desk.md','300 dot, 400 conditional: nothing to do']};
function setF(rows){for(let i=0;i<9;i++)$('{P}-f'+i).textContent=i<rows.length?rows[i]:'';}
function setR(rows){for(let i=0;i<4;i++)$('{P}-r'+i).textContent=i<rows.length?rows[i]:'';}
function labels(){setF([]);setR([]);$('{P}-bp-s').textContent='"requires": ["'+req()+'"]';['disc','load','val','help','rnd','tags','rec'].forEach(s=>$('{P}-'+s+'-s').classList.remove('hot'));}
function req(){return S.ext==='eng'?'demo-subst':S.ext==='pack'?'demo':'demo-kebab';}
function hotS(id){$('{P}-'+id+'-s').classList.add('hot');}
function build(){
  const x=S.ext,miss=S.run==='missing',s=[];
  const self=x==='eng'?'{P}-eng':x==='pack'?'{P}-pack':'{P}-tag';
  const kind=x==='eng'?'engine':x==='pack'?'pack':'tag';
  const name=req();
  s.push({t:'At start-up, JGen finds the extension',f:[self,'{P}-svc','{P}-disc'],seg:['M280 '+(x==='eng'?76:x==='pack'?160:244)+' L305 '+(x==='eng'?76:x==='pack'?160:244)+' L305 65 L330 65'],ui:()=>hotS('disc'),bad:miss,
    hh:'Extensions.discover',h:miss?[['blueprints folders','~/.jgen/blueprints, $JGEN_HOME/blueprints, $JGEN_BLUEPRINTS'],['bp-demo.jar','not there','new'],[name,'not installed','new']]:(x==='eng'?[['found','DemoTemplateEngine','new','listed in services'],['name','demo-subst','','unique across all kinds'],['extension','.demo','new','unique among engines'],['built in','mustache (.mustache)']]:x==='pack'?[['found','DemoPack','new','listed in services'],['rule','DEMO_LABEL','new','not a built-in, not another pack\'s'],['helper','demoLabel','new','not a core helper'],['built in','python, node']]:[['found','DemoKebabTag','new','listed in services'],['name','demo-kebab','','unique across all kinds'],['order','250','new','sorted with the built-ins'],['built in','filelist 100 · placeholder 200 · dot 300 · conditional 400']]),
    ph:'META-INF/services',p:miss?'The launcher puts every jar in the blueprints\nfolders on JGen\'s class path. A jar elsewhere,\nor a blueprint fetched with jgen -g github:…\n(loaded in isolation), contributes nothing.':(x==='eng'?'# META-INF/services/org.chenile.jgen.ext.TemplateEngine\norg.chenile.jgen.blueprint.demo.DemoTemplateEngine':x==='pack'?'# META-INF/services/org.chenile.jgen.ext.LanguagePack\norg.chenile.jgen.blueprint.demo.DemoPack':'# META-INF/services/org.chenile.jgen.template.tags.PathTag\norg.chenile.jgen.blueprint.demo.DemoKebabTag'),
    d:miss?'The jar is not in a blueprints folder, so nothing registers '+name+'.':'When JGen starts it loads every implementation listed in a services file on its class path, which includes the jars in the blueprints folders. It refuses clashes: two extensions with one name, two engines for one file extension, a rule or helper that already exists.'});
  s.push({t:miss?'The blueprint is refused':'The blueprint says what it needs',f:['{P}-bp','{P}-load'],bad:miss,seg:['M280 441 L315 441 L315 129 L330 129'],ui:()=>hotS('load'),hh:'Registry.load',h:[['requires','["'+name+'"]'],['checked','before the input fields are read'],[name,miss?'missing: refused':'installed',miss?'new':''],x==='pack'?['"validation": "DEMO_LABEL"','resolved to the demo pack']:['minimum version','"'+name+'@1.2" compares Implementation-Version']],ph:miss?'The message':'blueprint.json',
    p:miss?'Blueprint demo needs extensions that are not\ninstalled: '+name+' is not installed. Add their\njars to ~/.jgen/blueprints (or JGEN_BLUEPRINTS).':'{ "name": "demo",\n  "templateFolder": "demo-template",\n  "requires": ["'+name+'"],\n  "inputFields": [ … ] }',
    d:miss?'The requirement check runs when the blueprint loads, so the user learns which jar is missing instead of getting a half-generated project or an "unknown rule" error.':'A blueprint lists the extensions it depends on. JGen checks them when it loads the blueprint, before reading the input fields'+(x==='pack'?', so a rule name such as DEMO_LABEL is known by the time the fields are parsed.':'.')});
  if(miss) return s;
  if(x==='pack'){
    s.push({t:'Inputs are checked with the pack\'s rule',f:['{P}-val','{P}-tree'],seg:['M495 154 L495 168'],ui:()=>{hotS('val');setF(TREE.pack.slice(0,2));},hh:'Input validation',h:[['label = "Order Desk"','fails DEMO_LABEL','new','a label: lowercase letters, digits and -'],['label = "order-desk"','passes','new'],['when','CLI, portal and -f input files alike']],ph:'blueprint.json field',
      p:'{ "name": "label",\n  "type": "STRING",\n  "validation": "DEMO_LABEL" }',
      d:'A pack\'s rule is used exactly like a built-in rule such as JAVA_IDENTIFIER: the field names it in "validation", and JGen checks every input against it before generating anything.'});
    s.push({t:'Helpers reach every template language',f:['{P}-help'],seg:['M495 218 L495 232'],ui:()=>{hotS('help');setF(TREE.pack.slice(0,4));},hh:'lambda-loader',h:[['Mustache','{{#demoLabel}}…{{/demoLabel}}','new','a lambda in the data map'],['Pebble','{{ name | demoLabel }}','','a filter'],['JavaScript hooks','jgen.helper("demoLabel", text)']],ph:'DemoPack.helpers()',
      p:'public Map<String, Function<String, String>>\n        helpers() {\n  return Map.of("demoLabel", DemoPack::label);\n}',
      d:'The pack\'s helpers are added next to the core ones (camelCase, snakeCase, kebabCase, …). Mustache gets them as lambdas, engines such as Pebble as filters, scripts through the jgen object.'});
    s.push({t:'Templates use the helper',f:['{P}-rnd','{P}-tree'],seg:['M495 282 L495 296'],ui:()=>{hotS('rnd');setF(TREE.pack);},hh:'Rendering README.md.mustache',h:[['projectName','orderDesk'],['{{#demoLabel}}{{projectName}}{{/demoLabel}}','order-desk','new']],ph:'Output',p:'Label: order-desk',
      d:'Any template in any engine can call the helper. The pack never sees the files: it only supplies rules and functions.'});
  } else if(x==='eng'){
    s.push({t:'Each template goes to the engine for its extension',f:['{P}-rnd','{P}-tree','{P}-eng'],seg:['M495 154 L495 296'],ui:()=>{hotS('rnd');setF(TREE.eng.slice(0,2));},hh:'FileTemplateExecutor',h:[['NOTES.md.demo','demo-subst','new','claims .demo'],['pom.xml.mustache','mustache','','built in'],['README.md','no engine','','copied as it is'],['several match','the longest extension wins']],ph:'NOTES.md.demo',
      p:'# Notes for ${projectName}\n\n`${projectName|kebabCase}` is the project\nname passed through a helper.',
      d:'The render step asks which engine claims each file\'s extension. One blueprint can mix engines; a file no engine claims is copied unchanged.'});
    s.push({t:'Rendered, and the extension dropped',f:['{P}-rnd','{P}-tree'],seg:['M660 307 L708 200'],ui:()=>{hotS('rnd');setF(TREE.eng);},hh:'render(template, name, data, out)',h:[['data','every input and derived value'],['output','orderDesk/NOTES.md','new'],['escaping','none: JGen writes code'],['missing value','renders empty']],ph:'NOTES.md',p:'# Notes for orderDesk\n\n`order-desk` is the project\nname passed through a helper.',
      d:'The engine writes the rendered text and the file loses its template extension. Engines should expose the template helpers in their own idiom and must not HTML-escape.'});
  } else {
    s.push({t:'Templates are rendered first',f:['{P}-rnd','{P}-tree'],seg:['M495 154 L495 296'],ui:()=>{hotS('rnd');setF(TREE.tag.slice(0,1));},hh:'After rendering',h:[['contents','final'],['names','still carry their tags'],['next','path-tag-processor']],ph:'Template folder',p:'__projectName__/\n  ++projectName++.md',
      d:'Path tags act on file and folder names, never contents, and only after every template has been rendered.'});
    s.push({t:'Each tag gets one pass, in order',f:['{P}-tags','{P}-tree','{P}-tag'],seg:['M495 346 L495 360','M660 385 L708 250'],ui:()=>{hotS('tags');setF(TREE.tag);},hh:'path-tag-processor',h:[['100 filelist','no .filelist files'],['200 placeholder','__projectName__ → orderDesk'],['250 demo-kebab','++projectName++ → order-desk','new'],['300 dot · 400 conditional','nothing to do']],ph:'DemoKebabTag',
      p:'public int order() { return 250; }\npublic boolean matches(String name) {\n  return name.contains("++");\n}\npublic void process(File file,\n                    TemplateContext context) {\n  // rename using context.map\n}',
      d:'JGen walks the generated tree once per tag, in order, and calls process() for each name the tag matches. 250 puts this tag after placeholders, so it could also use their results, and before dots.'});
  }
  s.push({t:'The record names what the project depended on',f:['{P}-rec','{P}-recb'],seg:['M660 449 L708 400'],ui:()=>{hotS('rec');setR(['"extensions": [',x==='eng'?'  "engine:demo-subst@0.1.0"':x==='pack'?'  "pack:demo@0.1.0"':'  "tag:demo-kebab@0.1.0"',']','jgen -r refuses to regenerate without them']);},hh:'provenance-writer',h:[['recorded',x==='eng'?'engines that rendered files':x==='pack'?'packs whose rules the blueprint uses':'every added path tag'],['and','whatever the blueprint requires'],['version','the jar\'s Implementation-Version'],['jgen -r','refuses if one is missing']],ph:'Why record it',
    p:'Regenerating without the extension would\nproduce different files: an unrendered\ntemplate, an unrenamed file, an unchecked\ninput. jgen -r stops instead.',
    d:'Added extensions (not built-ins) that affected the output are written into .jgen/generation.json as kind:name@version, so a later jgen -r can insist on them.'});
  return s;
}
'''
html = build(P,
 "  Animated schematic: JGen extensions (jgen-base org.chenile.jgen.ext and template.tags). Extensions.discover loads\n  TemplateEngine, LanguagePack and PathTag implementations from META-INF/services on JGen's class path (blueprints folders),\n  Registry.load checks requires, InputValidation uses pack rules, LambdaLoader/engines/scripts get helpers,\n  FileTemplateExecutor picks the engine by extension, path-tag-processor runs tags by order, provenance-writer records\n  added extensions. The example extensions are the samples the jgen-blueprint blueprint generates for a blueprint named demo.",
 'JGen extensions in the generation pipeline',
 'An extension jar in a blueprints folder lists a template engine, a language pack or a path tag in META-INF/services. JGen discovers it at start-up and refuses name clashes. A blueprint lists what it requires, and JGen checks that when the blueprint loads. A language pack\'s rule validates inputs and its helpers reach every template language; a template engine renders the files with its extension; a path tag renames files in its turn among the other tags. The generation record lists the extensions the project depended on. A variant shows a blueprint refused because its extension is not installed.',
 '0 10 1280 480', svg,
 [('ext', 'extension', [('tag', 'path tag'), ('pack', 'language pack'), ('eng', 'template engine')]),
  ('run', 'scenario', [('ok', 'installed'), ('missing', 'not installed')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
# narrow doc column on jgen.chenile.org: stack the three panels
html = html.replace("</style>", ".jx .jx-panel{grid-template-columns:1fr}\n</style>", 1)
# the steps show {{…}} Mustache text: keep Liquid away
head, tail = html.split('{% endcomment %}', 1)
html = head + '{% endcomment %}{% raw %}' + tail + '{% endraw %}\n'
# The page lives on jgen.chenile.org (jgen-welcome-page, a sibling of this repo); JGEN_SITE overrides the location.
site = os.environ.get('JGEN_SITE', os.path.join(HERE, '..', '..', '..', 'jgen-welcome-page'))
if not os.path.isdir(site): site = os.path.join(HERE, '..', '..')
open(os.path.join(site, '_includes', 'extensions-schematic.html'), 'w').write(html)
print(len(html))
