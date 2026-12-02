import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P='bd'
lines=[('ln0','Feature: Orders',''),('ln0b','  Scenario: create an order',''),
 ('ln1','    Given that "tenant" equals "acme"','ln'),
 ('ln2','    When I construct a REST request','ln'),('ln2b','      with header "x-chenile-tenant-id"','ln2'),('ln2c','      and value "${tenant}"','ln2'),
 ('ln3','    And I POST a REST request','ln'),('ln3b','      to URL "/order" with payload','ln3'),('ln3c','      """{"item":"pen","qty":2}"""','ln3'),
 ('ln4','    Then success is true','ln'),
 ('ln5','    And store "$.payload.id"','ln'),('ln5b','      from response to "orderId"','ln5')]
txt=''
y=86
groups={}
for lid,t,grp in lines:
    t=t.replace('"','&quot;')
    key=lid if grp in ('','ln') else grp
    groups.setdefault(key,[]).append(f'<text class="mono ln" x="44" y="{y}" xml:space="preserve">{t}</text>')
    y+=24
feat=''.join(f'<g id="{P}-{k}">'+''.join(v)+'</g>' for k,v in groups.items())
svg=f'''
<g id="{P}-feat"><rect class="acc" x="30" y="40" width="330" height="390" rx="8"/>
<text class="ttl" x="44" y="62">order.feature</text></g>
{feat}
<text class="mono" x="44" y="410">src/test/resources/features</text>
<text class="grp" x="400" y="40">mvn test · a unit test, in process</text>
{box(P,'urun',400,62,230,70,'bx','CukesRestTest','glue from cucumber-utils')}
{box(P,'mock',670,62,160,70,'bx','MockMvc','no network')}
{box(P,'uapp',870,52,380,90,'svc','order-service in the test JVM','@SpringBootTest · chenile-highway → OrderServiceImpl')}
{box(P,'vocab',400,206,850,52,'pub','One step vocabulary: org.chenile.cucumber.rest.RestCukesSteps','the same Gherkin sentences in cucumber-utils and it-cucumber-utils')}
<text class="grp" x="400" y="306">against a running server · an integration test</text>
{box(P,'irun',400,328,230,70,'bx','CukesRestTest','glue from it-cucumber-utils')}
{box(P,'ra',670,328,160,70,'bx','REST Assured','real HTTP')}
{box(P,'iapp',870,318,380,90,'svc','order-service, deployed','chenile.bdd.target.host · chenile-highway → OrderServiceImpl')}
<path class="cn" d="M360 200 L380 200 L380 97 L398 97" marker-end="url(#{P}ar)"/>
<path class="cn" d="M360 260 L380 260 L380 363 L398 363" marker-end="url(#{P}ar)"/>
<line class="cn" x1="630" y1="97" x2="668" y2="97" marker-end="url(#{P}ar)"/>
<line class="cn" x1="830" y1="97" x2="868" y2="97" marker-end="url(#{P}ar)"/>
<line class="cn" x1="630" y1="363" x2="668" y2="363" marker-end="url(#{P}ar)"/>
<line class="cn" x1="830" y1="363" x2="868" y2="363" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M515 132 L515 204" />
<path class="cn dash" d="M515 260 L515 326" />
<path class="cn dash" d="M1060 142 L1060 170 L560 170 L560 134" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M1060 408 L1060 436 L560 436 L560 400" marker-end="url(#{P}ar)"/>
'''
js=r'''
const R={
 unit:{run:'{P}-urun',tool:'{P}-mock',app:'{P}-uapp',
   seg:{in:'M360 200 L380 200 L380 97 L400 97',run:'M400 97 L630 97',voc:'M515 132 L515 206 L515 132',send:'M630 97 L670 97 L830 97 L870 97',pipe:'M900 112 L1220 112',back:'M1060 142 L1060 170 L560 170 L560 132',chk:'M560 132 L560 97',out:'M400 97 L380 97 L380 200 L360 200'}},
 it:{run:'{P}-irun',tool:'{P}-ra',app:'{P}-iapp',
   seg:{in:'M360 260 L380 260 L380 363 L400 363',run:'M400 363 L630 363',voc:'M515 328 L515 258 L515 328',send:'M630 363 L670 363 L830 363 L870 363',pipe:'M900 378 L1220 378',back:'M1060 408 L1060 436 L560 436 L560 398',chk:'M560 398 L560 363',out:'M400 363 L380 363 L380 260 L360 260'}}
};
function labels(){}
function build(){
  const u=S.run==='unit',r=R[S.run],sg=r.seg,s=[];
  s.push({t:'One Gherkin specification',f:['{P}-feat'],seg:[sg.in],hh:'The scenario',h:[['Given','that "tenant" equals "acme"'],['When','I construct a REST request with header …'],['And','I POST a REST request to URL "/order" …'],['Then','success is true'],['And','store "$.payload.id" from response to "orderId"']],ph:'Where it lives',
    p:'order-service/src/test/resources/features/order.feature\n\nOne file. It does not say how the request is sent.',
    d:'The scenario describes behaviour in the shared step language. Nothing in it says whether it runs in process or against a server.'});
  s.push({t:u?'The unit-test runner':'The integration-test runner',f:[r.run],seg:[sg.run],hh:'Runner',h:u?[['library','cucumber-utils (chenile-core)'],['context','@SpringBootTest, profile unittest'],['client','MockMvc']]:[['library','it-cucumber-utils (chenile-bdd)'],['context','none: the app runs elsewhere'],['client','REST Assured']],ph:'Configuration',
    p:u?'@RunWith(Cucumber.class)\n@CucumberOptions(features = "src/test/resources/features",\n  glue = {"classpath:com/acme/order/bdd",\n          "classpath:org/chenile/cucumber/rest"})\npublic class CukesRestTest {}\n\n@SpringBootTest(webEnvironment = RANDOM_PORT)\n@AutoConfigureMockMvc @ActiveProfiles("unittest")\n@CucumberContextConfiguration\npublic class CukesSteps { … }'
       :'@RunWith(Cucumber.class)\n@CucumberOptions(features = "src/test/resources/features",\n  glue = {"classpath:com/acme/order/it",\n          "classpath:org/chenile/cucumber/rest"})\npublic class CukesRestTest {}\n\n# application properties\nchenile.bdd.target.host=https://staging.acme.com\nchenile.bdd.target.port=443',
    d:u?'In the service\'s own module, mvn test starts the service in an ephemeral Spring context. The glue points at org.chenile.cucumber.rest, which cucumber-utils provides.'
       :'A separate integration-test project (the it blueprint generates one) points the same glue package at it-cucumber-utils, and aims it at a deployed server.'});
  s.push({t:'Each sentence maps to the same step',f:['{P}-ln1','{P}-ln2','{P}-vocab'],seg:[sg.voc],hh:'Sentence → Java',h:[['that {string} equals {string}','sets a variable'],['I construct a REST request with header {string} and value {string}','adds a header'],['I POST a REST request to URL {string} with payload','sends it']],ph:'Both libraries',
    p:'package org.chenile.cucumber.rest;\n\npublic class RestCukesSteps {\n  @When("I construct a REST request with header {string} and value {string}")\n  public void i_construct_a_REST_request_with_header_and_value(…)\n  …\n}',
    d:'Both libraries ship a RestCukesSteps class in the same package, with the same Gherkin sentences. Only the body of each method differs: '+(u?'this one uses MockMvc':'this one uses REST Assured')+'. ${tenant} is replaced by the variable set in the Given step.'});
  s.push({t:u?'MockMvc sends the request in process':'REST Assured sends a real HTTP request',f:['{P}-ln3',r.tool],seg:[sg.send],hh:'Request',h:[['method','POST'],['url','/order'],['x-chenile-tenant-id','acme']],ph:'What goes out',
    p:u?'mvc.perform(post("/order")\n  .header("x-chenile-tenant-id", "acme")\n  .content("{\\"item\\":\\"pen\\",\\"qty\\":2}"))\n\nNo socket: straight into the DispatcherServlet.'
       :'POST https://staging.acme.com/order\nx-chenile-tenant-id: acme\nContent-Type: application/json\n\n{"item":"pen","qty":2}',
    d:u?'MockMvc drives the real Spring MVC stack from the outside, without opening a port, so the test is fast enough for every build.':'REST Assured calls the deployed service over the network, so the wire, the packaging, the configuration and the environment are all under test.'});
  s.push({t:'Through the real Chenile pipeline',f:[r.app],seg:[sg.pipe],hh:'Exchange',h:[['entry point','HttpEntryPoint'],['interceptors','validate-copy-headers, security, tenancy, …'],['service','OrderServiceImpl.save']],ph:'Why this matters',
    p:'The request passes every interceptor\nthe service is configured with.\n\nGovernance is under test,\nnot only the business logic.',
    d:u?'Because the request enters through the HTTP entry point, the test exercises the service and its interceptors: security, tenancy, validation. This is not a mock of the service.':'The same pipeline runs in the deployed server, now with its real configuration, data source and neighbours.'});
  s.push({t:'The response comes back',f:[r.run],back:true,seg:[sg.back],hh:'Response',h:[['status','200'],['success','true'],['payload.id','O-91']],ph:'Response body',
    p:'{"success":true,"code":"200",\n "payload":{"id":"O-91","item":"pen","qty":2}}',
    d:'Every Chenile response has the same GenericResponse envelope, so the same assertions work against any service.'});
  s.push({t:'The Then steps check it',f:['{P}-ln4','{P}-ln5'],back:true,seg:[sg.chk],hh:'Assertions',h:[['success is true','$.success == true'],['store "$.payload.id" … "orderId"','orderId = O-91']],ph:'Next scenario',
    p:'When I GET a REST request to URL "/order/${orderId}"\nThen the REST response key "item" is "pen"\n\nStored values carry across scenarios.',
    d:u?'MockMvc evaluates the JSON paths on the response.':'REST Assured reads the same JSON paths from the HTTP response.'});
  s.push({t:'One spec, two runs',f:['{P}-feat','{P}-urun','{P}-irun'],back:true,seg:[sg.out],hh:'Same file',h:[['unit test','every build, in process'],['integration test','against staging, over HTTP']],ph:'The point',
    p:'Swap the glue, not the spec.',
    d:'Switch the run above to see the other path. The feature file is identical; only the library behind the glue package changes.'});
  return s;
}
'''
html=build(P,
 "  Animated schematic: one Gherkin feature file runs as a unit test (cucumber-utils + Spring MockMvc, in process,\n  through the real chenile-highway) and as an integration test (it-cucumber-utils from chenile-bdd + REST Assured,\n  against a deployed server set by chenile.bdd.target.host/port). Both libraries provide\n  org.chenile.cucumber.rest.RestCukesSteps with the same Gherkin sentences.\n  Source of truth: chenile-core/cucumber-utils, chenile-bdd/it-cucumber-utils, the bp-service and bp-it blueprints.",
 'One Gherkin specification, a unit test and an integration test',
 'An order.feature file is run two ways. As a unit test, the CukesRestTest runner uses the cucumber-utils glue: MockMvc sends the request in process through the real Chenile pipeline of order-service. As an integration test, the same file uses the it-cucumber-utils glue: REST Assured sends a real HTTP request to a deployed order-service. The same step sentences, implemented by RestCukesSteps in both libraries, build the request and check the response.',
 '0 20 1280 440', svg,
 [('run','run as',[('unit','unit test'),('it','integration test')])], js)
open(os.path.join(HERE, '..', '..', '_includes', 'testing-schematic.html'), 'w').write(html)
print(len(html))
