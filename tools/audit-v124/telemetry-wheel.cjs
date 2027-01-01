const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),{performance}=require('perf_hooks');
const src=fs.readFileSync('dist/rally.js','utf8');
const i=src.indexOf('/* RALLY INPUT_TELEMETRY_V124'),j=src.indexOf('/* END_RALLY_INPUT_TELEMETRY_V124 */',i);
const store=new Map(),pad={id:'QA wheel with three pedals',index:2,connected:true,axes:[0,1,-1,0],buttons:Array.from({length:5},()=>({value:0,pressed:false}))};
const controller={id:'QA standard pad',index:0,connected:true,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({value:0,pressed:false}))};
let connected=[controller,pad];
const ctx={localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},navigator:{getGamepads:()=>connected},console};
vm.createContext(ctx);vm.runInContext(src.slice(i,j)+'\nglobalThis.api=RallyInputTelemetryV124',ctx);
const {api}=ctx;
const near=(a,b,e=.002)=>assert(Math.abs(a-b)<e,a+' != '+b);
const {Telemetry}=api;
const t=new Telemetry(5),car={c:{stage:{id:'test'}},t:0,clock:0,d:0,running:true,demo:false,gas:.55,brake:.15,vel:25,side:0,steer:.43,rev:4200,gear:3,latAccelV113:4.905,slip:.2,hits:0,recoveries:0};
for(let p=0;p<=120;p++){car.clock=car.t=p/120;car.d=car.vel*car.clock;t.observe(car,'works');}
assert.equal(t.count,5);assert.equal(t.total,11);assert(t.summary().truncated);near(t.at(4,0),1);near(t.at(4,2),90);near(t.at(4,5),55);near(t.at(4,11),.5);
near(t.summary().maximumSpeed,90);near(t.summary().averageSpeed,90);near(t.summary().averageThrottle,55);near(t.summary().averageBrake,15);
assert.equal(t.csv().split('\r\n').length,7);assert(t.csv().includes('lat'));// actual columns
car.done=true;car.clock=car.t=1.041;t.observe(car,'works');assert(t.summary().completed);near(t.at(4,0),1.041);
car.done=false;car.clock=car.t=0;t.observe(car,'works');assert.equal(t.total,1);assert(!t.summary().completed);
car.running=false;car.demo=true;car.clock=car.t=1;assert.equal(t.observe(car,'works'),false);
car.demo=false;car.running=true;car.clock=car.t=.9;t.observe(car,'works');assert.equal(t.total,2);assert(t.summary().observed<=.251);
const profile={id:pad.id,axisCount:4,buttonCount:5,steer:{kind:'axes',index:0,rest:.02,full:-.96,right:.98},gas:{kind:'axes',index:1,rest:1,full:-1},brake:{kind:'axes',index:2,rest:-1,full:1},slide:{kind:'axes',index:3,rest:0,full:1},up:{kind:'buttons',index:1,rest:0,full:1},down:{kind:'buttons',index:2,rest:0,full:1}};
assert(api.profileValid(profile));assert(!api.profileValid({...profile,brake:profile.gas}));
assert.equal(api.choose(),controller);assert(api.setProfile(profile,pad.index));assert.equal(api.choose(),pad);
pad.axes=[-.96,-1,1,1];let m=api.mapped(profile,pad);near(m.turn,-1);near(m.gas,1);near(m.brake,1);near(m.slide,1);
pad.axes=[.98,0,0,.5];m=api.mapped(profile,pad);near(m.turn,1);near(m.gas,.475/.975);near(m.brake,.475/.975);near(m.slide,.475/.975);
let w=api.wheelCommand(pad);assert.equal(w.gas,0);assert.equal(w.brake,0);
pad.axes=[.02,1,-1,0];api.wheelCommand(pad);pad.axes[1]=-1;w=api.wheelCommand(pad);assert.equal(w.gas,1);
pad.buttons[1].value=1;assert(api.wheelCommand(pad).up);assert(!api.wheelCommand(pad).up);api.wheelCommand(pad,true);pad.buttons[1].value=0;pad.axes[1]=1;api.wheelCommand(pad);pad.buttons[2].value=1;assert(api.wheelCommand(pad).down);
const combined={...profile,brake:{kind:'axes',index:1,rest:0,full:-1},gas:{kind:'axes',index:1,rest:0,full:1}};assert(api.profileValid(combined));pad.axes[1]=-.8;m=api.mapped(combined,pad);assert.equal(m.gas,0);assert(m.brake>.7);
connected=[controller];assert.equal(api.choose(),controller);assert(api.setProfile(null));assert.equal(api.choose(),controller);
const base={axes:[0,-1,1],buttons:[0,0]},sample={axes:[.92,-1,1],buttons:[0,0]};assert.equal(api.detect(base,sample,true).index,0);sample.axes[1]=1;assert.equal(api.detect(base,sample,false,[{kind:'axes',index:0}]).index,1);
// 120 Hz calls, 10 Hz records, simulated 5 min — no GL context needed.
const runs=[];for(let k=0;k<7;k++){const q=new Telemetry();car.clock=car.t=0;car.demo=false;car.running=true;const a=performance.now();for(let n=0;n<36000;n++){car.t=car.clock=n/120;car.vel=18+Math.sin(n*.01)*5;q.observe(car,'works');}const ms=performance.now()-a;runs.push(ms);assert.equal(q.total,3000);}
runs.sort((a,b)=>a-b);console.log(JSON.stringify({checks:"telemetry sampling, ring, summary, real-clock, export, combined/separate pedals, optional paddles, lockout, normal gamepad fallback",capacityBytes:18000*16*4,medianMs:runs[3],per60HzMs:runs[3]/18000,notes:"CPU microbenchmark only; not physical PC FPS"},null,2));
