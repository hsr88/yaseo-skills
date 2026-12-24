// Feed synthetic, browser-shaped entries to the same observer used in the local probe.
const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, "observe.js"), "utf8");

function page(types, ttfb = 300) {
  const handlers = {};
  class Observer {
    static supportedEntryTypes = types;
    constructor(fn) {this.fn = fn;}
    observe({type}) {handlers[type] = this.fn;}
  }
  const ctx = {window:{}, PerformanceObserver:Observer,
    performance:{
      getEntriesByType:() => [{responseStart:ttfb}],
      getEntriesByName:key => key === "cover" ? [{startTime:800,responseEnd:1220}] : []
    }
  };
  vm.runInNewContext(source,ctx);
  return {
    give:(type,...events) => handlers[type]({getEntries:()=>events}),
    result:()=>JSON.parse(JSON.stringify(ctx.window.__yaSeoReport()))
  };
}

test("missing CLS API produces no CLS score",()=>{
  assert.equal(page([]).result().cls,undefined);
  assert.equal(page(["layout-shift"]).result().cls,0);
});

test("CLS uses largest burst, skips input and identifies moved node",()=>{
  const p = page(["layout-shift"]);
  p.give("layout-shift",{startTime:50,value:0.03},{startTime:140,value:0.11,sources:[{node:{localName:"p"}}]},
    {startTime:170,value:0.8,hadRecentInput:true},{startTime:1140,value:0.13});
  assert.equal(p.result().cls,0.14);
  assert.equal(p.result().shifted,"p");
});

test("a CLS burst ends at 5 seconds even with shorter gaps",()=>{
  const p = page(["layout-shift"]);
  for(let i=0;i<11;i++) p.give("layout-shift",{startTime:500*i,value:0.01});
  assert.ok(Math.abs(p.result().cls - .10)<1e-8);
});

test("latest LCP and matching resource give coherent phases",()=>{
  const p = page(["largest-contentful-paint"]);
  const img = {localName:"img",classList:["cover","private@invalid"],getAttribute:key=>key==="loading"?"lazy":null};
  p.give("largest-contentful-paint",{startTime:600},{startTime:1450,element:img,url:"cover"});
  assert.deepEqual(p.result().breakdown_ms,[300,500,420,230]);
  assert.equal(p.result().element,"img.cover");
  assert.equal(p.result().loading,"lazy");
});

test("text paint has no fabricated network phases",()=>{
  const p=page(["largest-contentful-paint"]);
  p.give("largest-contentful-paint",{startTime:1500,url:""});
  assert.equal(p.result().breakdown_ms,undefined);
});

test("click sample keeps longest eligible event, never fabricates INP",()=>{
  const p=page(["event","longtask"]);
  p.give("event",{interactionId:1,name:"pointerdown",duration:128},
    {interactionId:1,name:"click",duration:224},{interactionId:0,name:"click",duration:440},
    {interactionId:2,name:"keydown",duration:560});
  p.give("longtask",{duration:105},{duration:70});
  assert.equal(p.result().longest_task_ms,105);
  assert.equal(p.result().event,"click");
  assert.equal(p.result().interaction_ms,224);
  assert.equal(p.result().inp_ms,undefined);
});
