import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from engine import build, box
P = 'ms'
svg = f'''
<text class="grp" x="30" y="40">order deployable</text>
{box(P, 'pub', 30, 60, 260, 64, 'svc', 'OrderServiceImpl', 'publishes after saving', mono=True)}
{box(P, 'cp', 30, 200, 260, 64, 'acc', 'ChenilePub', 'KafkaPublisher', sub_id='cp-s', mono=True)}
<g id="{P}-brk"><rect class="pub" x="340" y="110" width="270" height="190" rx="12"/>
<text class="ttl" x="475" y="134" text-anchor="middle" dominant-baseline="central">Kafka</text>
<text class="mono" x="356" y="168" id="{P}-t1">topic orderPlaced</text>
<text class="mono" x="356" y="192" id="{P}-t2">topic chenile_global_service</text>
<text class="mono" x="356" y="216" id="{P}-t3">  header chenile-topic</text>
<text class="mono" x="356" y="250" id="{P}-t4">topic orderPlaced.DLT</text>
<text class="mono" x="356" y="280">MQTT · Azure Event Hubs · in-JVM</text></g>
<text class="grp" x="660" y="40">inventory deployable</text>
{box(P, 'lst', 660, 60, 260, 64, 'bx', 'Kafka listener', 'topic → event binding', sub_id='lst-s', mono=True)}
{box(P, 'dsp', 660, 190, 260, 64, 'acc', 'EventProcessor', 'one exchange per subscriber', sub_id='dsp-s', mono=True)}
{box(P, 'dlt', 660, 330, 260, 64, 'alt', 'dead-letter topic', 'after 1 s × 3 retries', sub_id='dlt-s', mono=True)}
{box(P, 'op1', 980, 120, 270, 64, 'svc', 'inventoryService.reserve', 'pipeline → service', mono=True)}
{box(P, 'op2', 980, 250, 270, 64, 'bx', 'notificationService.notify', 'pipeline → service', sub_id='op2-s', mono=True)}
<line class="cn" x1="160" y1="124" x2="160" y2="198" marker-end="url(#{P}ar)"/>
<path class="cn" d="M290 232 L315 232 L315 205 L338 205" marker-end="url(#{P}ar)"/>
<path class="cn" d="M610 180 L635 180 L635 92 L658 92" marker-end="url(#{P}ar)"/>
<line class="cn" x1="790" y1="124" x2="790" y2="188" marker-end="url(#{P}ar)"/>
<path class="cn" d="M920 222 L950 222 L950 152 L978 152" marker-end="url(#{P}ar)"/>
<path class="cn" d="M920 222 L950 222 L950 282 L978 282" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M660 92 L640 92 L640 362 L658 362" marker-end="url(#{P}ar)"/>
<path class="cn dash" d="M660 362 L625 362 L625 255 L612 255" marker-end="url(#{P}ar)"/>
<text class="mono" x="30" y="330">the publisher does not know who listens;</text>
<text class="mono" x="30" y="348">subscribers run the full pipeline</text>
'''
js = r'''
function hot(id,on){$(id).classList.toggle('hot',on);}
function labels(){
  const ev=S.route==='event';
  $('{P}-lst-s').textContent=ev?'topic → event binding':'chenile_global_service';
  document.querySelector('#{P}-dsp text.ttl').textContent=ev?'EventProcessor':'PubSubEntryPoint';
  $('{P}-dsp-s').textContent=ev?'one exchange per subscriber':'topic names the operation';
  $('{P}-op2-s').textContent=ev?'pipeline → service':'not called';
  $('{P}-dlt-s').textContent='after 1 s × 3 retries';
  ['t1','t2','t3','t4'].forEach(t=>hot('{P}-'+t,false));
}
function topic(){const ev=S.route==='event';hot('{P}-t1',ev);hot('{P}-t2',!ev);hot('{P}-t3',!ev);}
function build(){
  const ev=S.route==='event',bad=S.run==='fail',s=[];
  s.push({t:'A service publishes',f:['{P}-pub','{P}-cp'],seg:['M160 124 L160 200'],hh:'ChenilePub',h:ev?[['call','asyncPublish(topic, payload, properties)'],['topic','orderPlaced','new','the event id'],['properties','x-chenile-tenant-id: acme','','become message headers']]:[['call','publishToOperation(service, operation, …)'],['service','inventoryService','new','a @ChenilePubSub service'],['operation','reserve','new'],['properties','x-chenile-tenant-id: acme']],ph:'OrderServiceImpl',
    p:ev?'chenilePub.asyncPublish("orderPlaced",\n    json(order),\n    Map.of("x-chenile-tenant-id", tenant));':'chenilePub.publishToOperation(\n    "inventoryService", "reserve",\n    json(reservation),\n    Map.of("x-chenile-tenant-id", tenant));',
    d:ev?'The order service announces that an order was placed. It names an event, not a receiver: it does not know who, if anyone, will act on it.':'The order service asks another service to do something, through messaging instead of HTTP. It names the service and the operation; the topic is worked out from the service\'s @ChenilePubSub annotation.'});
  s.push({t:'The transport carries it',f:['{P}-cp','{P}-brk'],seg:['M290 232 L315 232 L315 205 L340 205'],ui:topic,hh:ev?'KafkaPublisher.asyncPublish':'KafkaPublisher.publish',h:ev?[['Kafka topic','orderPlaced','new'],['headers','x-chenile-tenant-id: acme'],['value','the JSON payload']]:[['Kafka topic','chenile_global_service','new','one topic for all operations'],['header chenile-topic','<publish topic>_reserve','new','names the operation'],['headers','x-chenile-tenant-id: acme']],ph:'Swap the transport',
    p:'<!-- one implementation of ChenilePub per\n     deployable, chosen by the jar you add -->\nchenile-kafka         KafkaPublisher\nchenile-mqtt          MqttPublisher\nchenile-azure         Event Hubs\nchenile-jvm-pub-sub   in-process (tests, dev)',
    d:'ChenilePub is an interface. Which broker carries the message depends only on the module on the classpath, so the same service runs on Kafka in the cloud, MQTT at the edge or in memory in a test.'});
  s.push({t:ev?'A listener maps the topic to an event':'A listener reads the operation topic',f:['{P}-lst'],seg:['M610 180 L635 180 L635 92 L660 92'],hh:ev?'CustomKafkaConsumer':'KafkaConsumerConfig',h:ev?[['binding','orderPlaced → orderPlaced','new','chenile.kafka.consumer.topic-bindings'],['default','every event id is a topic'],['unknown event','startup fails']]:[['listens to','chenile_global_service'],['chenile-topic','<subscribe topic>_reserve','new']],ph:'application.yml',
    p:ev?'chenile:\n  kafka:\n    consumer:\n      topic-bindings:\n        orders.placed.v1: orderPlaced\n      retry-interval-ms: 1000\n      max-retries: 3\n      dead-letter-suffix: .DLT':'@ChenilePubSub   // subscribe and publish\n@ChenileController(value = "inventoryService",\n    serviceName = "_inventoryService_")\npublic class InventoryController { … }',
    d:ev?'On the receiving side a topic is bound to a Chenile event in configuration. With no bindings, each event id is used as the topic name. A binding to an event nobody declared stops the application at startup.':'Services annotated with @ChenilePubSub get a subscribe topic. Every operation of the service is reachable as that topic followed by the operation name.'});
  s.push({t:ev?'Every subscriber gets its own exchange':'The topic names one operation',f:['{P}-dsp'],seg:['M790 124 L790 190'],hh:ev?'EventProcessor.handleEvent':'PubSubEntryPoint.process',h:ev?[['event','orderPlaced'],['subscribers','inventoryService.reserve, notificationService.notify','new','@EventsSubscribedTo("orderPlaced")'],['headers','copied onto each exchange']]:[['service','inventoryService','new','from the topic'],['operation','reserve','new','after the last _ or /'],['x-chenile-entry-point','pubsub']],ph:ev?'A subscriber':'Topic to operation',
    p:ev?'@PostMapping("/inventory/reserve")\n@EventsSubscribedTo("orderPlaced")\npublic ResponseEntity<GenericResponse<…>>\n    reserve(HttpServletRequest r,\n            @RequestBody Reservation body) {\n  return process(r, body);\n}':'…/inventoryService_reserve\n          ^^^^^^^^^^^^^^^^ ^^^^^^^\n          service id       operation\n\nan unknown service or operation is a\nServerException',
    d:ev?'EventProcessor finds every operation subscribed to the event and builds one exchange for each, with the message headers on it. Adding a subscriber is an annotation; the publisher is not touched.':'PubSubEntryPoint splits the topic into a service id and an operation name and builds an exchange for that one operation.'});
  if(!bad){
    s.push({t:'Each runs the full pipeline',f:ev?['{P}-op1','{P}-op2']:['{P}-op1'],seg:ev?['M920 222 L950 222 L950 152 L980 152','M920 222 L950 222 L950 282 L980 282']:['M920 222 L950 222 L950 152 L980 152'],hh:'chenile-highway',h:[['tenant','acme, from the message header','new'],['body','JSON → Reservation'],['interceptors','the same as for HTTP'],['ran',ev?'reserve and notify':'reserve','new']],ph:'Same policies',
      p:'An operation reached by a message is the\nsame operation reached over HTTP: the same\nheader checks, tenant context, body typing,\nsecurity and validation interceptors.\n\nOne method; two ways in.',
      d:'From here a message behaves exactly like an HTTP request: the tenant comes from the message headers, the body is typed and every interceptor runs. A policy written once covers both.'});
    s.push({t:'Committed',f:['{P}-lst','{P}-brk'],back:true,seg:['M660 92 L635 92 L635 180 L610 180'],hh:'Acknowledgement',h:[['ack mode','RECORD','','one message at a time'],['offset','committed','new']],ph:'At least once',
      p:'Kafka delivers at least once: after a crash\nbefore the commit, the message comes again.\nSubscribers should be idempotent, for\nexample by remembering the ids they handled.',
      d:'When every subscriber has succeeded the offset is committed. Delivery is at least once, so a subscriber should tolerate seeing the same message twice.'});
  } else {
    s.push({t:'A subscriber fails',f:['{P}-op1'],bad:true,seg:['M920 222 L950 222 L950 152 L980 152'],hh:'Exchange',h:[['inventoryService.reserve','ErrorNumException: out of stock','new'],['exchange.getException()','set'],['listener','throws: "Chenile event subscriber failed"','new']],ph:'Failure is not swallowed',
      p:ev?'exchanges.stream()\n  .filter(e -> e.getException() != null)\n  .findFirst()\n  .ifPresent(e -> { throw new IllegalStateException(\n      "Chenile event subscriber failed …",\n      e.getException()); });':'pubSubEntryPoint.process(topic, …);\n// rethrows exchange.getException()',
      d:'The operation throws. The pipeline turns that into an exception on the exchange, and the listener rethrows it so Kafka knows the message was not handled.'});
    s.push({t:'Retried, then parked on the dead-letter topic',f:['{P}-dlt','{P}-brk'],bad:true,back:true,seg:['M660 92 L640 92 L640 362 L660 362','M660 362 L625 362 L625 255 L610 255'],ui:()=>{hot('{P}-t4',true);$('{P}-dlt-s').textContent=(ev?'orderPlaced':'chenile_global_service')+'.DLT';},hh:'DefaultErrorHandler',h:[['retries','3, one second apart','','FixedBackOff'],['then','published to '+(ev?'orderPlaced':'chenile_global_service')+'.DLT','new'],['offset','committed: the partition moves on']],ph:'Never blocks the topic',
      p:'new DefaultErrorHandler(\n    new DeadLetterPublishingRecoverer(template,\n        (record, ex) -> new TopicPartition(\n            record.topic() + ".DLT", -1)),\n    new FixedBackOff(1000, 3));',
      d:(ev?'A retry redelivers the message to every subscriber, so notify runs again even though it succeeded: another reason to make subscribers idempotent. ':'')+'The message is retried three times, a second apart. If it still fails it is published to a dead-letter topic and the partition moves on, so one bad message does not stop the ones behind it. The dead-letter topic is where an operator inspects and replays.'});
  }
  return s;
}
'''
html = build(P,
 "  Animated schematic: chenile-messaging. ChenilePub (KafkaPublisher here; MQTT, Azure, in-JVM implement the same interface).\n  Event route: asyncPublish(topic) → CustomKafkaConsumer binds topic → event (chenile.kafka.consumer.topic-bindings; default\n  event id = topic) → EventProcessor.handleEvent, one exchange per subscriber. Service route: publishToOperation → topic\n  chenile_global_service with header chenile-topic → PubSubEntryPoint splits <topic>_<operation>. Failures: listener rethrows,\n  DefaultErrorHandler FixedBackOff(retry-interval-ms 1000, max-retries 3) then DeadLetterPublishingRecoverer to <topic>.DLT.",
 'Messaging: one publish, any transport, every subscriber through the pipeline',
 'A service publishes through the ChenilePub interface, either an event or a call to another service\'s operation. Kafka carries it here; MQTT, Azure Event Hubs and an in-JVM transport implement the same interface. On the receiving deployable a listener maps the topic to a Chenile event, and EventProcessor runs every subscribed operation through the full pipeline; an operation topic reaches exactly one operation through PubSubEntryPoint. A variant shows a failing subscriber: three retries, then the dead-letter topic.',
 '0 10 1280 420', svg,
 [('route', 'route', [('event', 'event to subscribers'), ('op', 'call one operation')]),
  ('run', 'scenario', [('ok', 'succeeds'), ('fail', 'subscriber fails')])], js)
html = html.replace("function show(k){", "function show(k){labels();for(let q=0;q<=k;q++){if(steps[q]&&steps[q].ui)steps[q].ui();}")
open(os.path.join(HERE, '..', '..', '_includes', 'messaging-schematic.html'), 'w').write(html)
print(len(html))
