'use strict';
const fs=require("node:fs"),vm=require("node:vm"),zlib=require("node:zlib"),assert=require("node:assert/strict"),path=require("node:path"),crypto=require("node:crypto");
const root=path.resolve(process.argv[2]||"test-build"),dist=path.join(root,"dist"),src=fs.readFileSync(path.join(dist,"rally.js"),"utf8");
const out={hash:crypto.createHash("sha256").update(src).digest("hex"),records:[],finish:[],crest:[],guide:[]};
const mem=new Map(),values=new Map(),el=id=>values.get(id)||values.set(id,{textContent:"",hidden:true,dataset:{},children:[{},{}]}).get(id);
const ctx={console,TextDecoder,URLSearchParams,URL,location:{search:"?car=works"},matchMedia:()=>({matches:false}),V:el,Ce(){},ee:{update(){}},Ln(){},Di:n=>n.toFixed(2),rallyTape:null,T:null,localStorage:{getItem:k=>mem.get(k),setItem:(k,v)=>mem.set(k,String(v))}};
vm.createContext(ctx);
vm.runInContext(src.slice(0,src.indexOf(";function Es(r,e,t)"))+";globalThis.q={Sn,RallyStage,RallyWorld,ie,RallyRunTape,RallyReplaySession,RallyDamagePrototype};})();",ctx);
const q=ctx.q;ctx.RallyStage=q.RallyStage;
vm.runInContext(src.slice(src.indexOf("function rallyDamageRecordKey("),src.indexOf("/* HANDLING_SETTINGS */"))+";globalThis.W=RallyWRCRecordsV88",ctx);
const ids=["works","a3","gr","i20"],select=id=>q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));
const b=f=>{const x=zlib.gunzipSync(fs.readFileSync(path.join(dist,"assets",f)));return x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength)};
function pack(id){if(id==="fir-pass"){const a={"course.json":JSON.parse(fs.readFileSync(path.join(dist,"assets/course.json"))),"earth.raw":b("earth.raw.gz"),"grove.raw":b("grove.raw.gz"),"grove.json":JSON.parse(fs.readFileSync(path.join(dist,"assets/grove.json")))};q.RallyStage.prepareBackdrop(a);return a["course.json"]}const st=q.RallyStage.find(id),a=q.RallyStage.parse(b("stage-tour/"+st.pack),st);q.RallyStage.prepareBackdrop(a);return a["course.json"]}
const fafe=pack("fafe"),fin=pack("ouninpohja"),W=ctx.W;
const legacyKey=ctx.rallyDamageRecordKey(fafe,"surface"),legacyOld=ctx.rallyDamageRecordKey(fafe,"surface",true);
mem.set(legacyKey,"54");mem.set(legacyOld,"45");
function result(id,time,{recover=0,mode="surface",dnf=false,slow=false,start=id,done=true}={}){
 select(id);q.RallyDamagePrototype.setMode(mode);const v=new q.Sn(fafe);v.reset(false);Object.assign(v,{clock:time,running:true,done,damageDNF:dnf,timingLimitedV85:slow,vel:27.5,recoveries:recover,hits:2});ctx.T=v;ctx.rallyTape={carId:start,seal(){}};ctx.Vl();out.records.push({id,time,recover,mode,dnf,slow,start,result:el("best").textContent});return v;
}
let v;
for(const [i,id] of ids.entries()){
 const k=W.ids(fafe,"surface",id),assist=W.ids(fafe,"surface",id,true);
 result(id,80+i);assert.equal(Number(mem.get(k.car)),80+i);
 // Recovery remains allowed and gets an explicitly different category.
 v=result(id,60+i,{recover:2});assert.equal(Number(mem.get(k.car)),80+i);assert.equal(Number(mem.get(assist.car)),60+i);
 assert(el("best").textContent.includes("2 recoveries"));
}
const modern=W.ids(fafe,"surface","gr");
assert.equal(Number(mem.get(modern.group)),82);assert.equal(Number(mem.get(modern.overall)),80);
assert.equal(Number(mem.get(W.ids(fafe,"surface","i20",true).group)),62);
result("works",72,{mode:"full"});assert.equal(Number(mem.get(W.ids(fafe,"full","works").car)),72);
assert.equal(Number(mem.get(W.ids(fafe,"surface","works").car)),80);
const snapshot=()=>JSON.stringify([...mem]);
for(const opts of [{dnf:true},{slow:true},{start:"gr"},{done:false}]){const before=snapshot();result("works",5,opts);assert.equal(snapshot(),before)}
assert.equal(mem.get(legacyKey),"54");assert.equal(mem.get(legacyOld),"45");
assert(W.describe(fafe,"surface","works").includes("previous overall (unqualified) 54.00"));
assert(W.describe(fafe,"surface","works").includes("clean 80.00 · recovered 60.00"));
assert.equal(W.ids({world:true},"surface","works"),null);assert.equal(W.ids(fafe,"surface","bmw"),null);
// Verify a real user recovery is sticky across simulation frames and cannot
// silently become a clean record; new run resets state.
select("works");v=new q.Sn(fafe);v.reset(false);Object.assign(v,{clock:87,running:true,lat:14,yaw:1.3});assert(v.recover());assert.equal(v.recoveries,1);assert.equal(v.clock,87);v.tick(1/120,{gas:1,auto:true});assert.equal(v.recoveries,1);v.reset(false);assert.equal(v.recoveries,0);
const re=c=>Math.round(c*1000)/1000;
for(const stage of q.RallyStage.all){
 const c=pack(stage.id);select("works");q.RallyDamagePrototype.setMode("surface");const v=new q.Sn(c);v.reset(false);Object.assign(v,{d:c.length-1.6,vel:100/3.6,gear:4,yaw:0,lat:0,running:true,clock:50});const tape=new q.RallyRunTape(v);let before,steps=0;
 for(;steps<120&&!v.done;steps++){before={vel:v.vel,hits:v.hits,time:v.clock};v.tick(1/120,{gas:.2,auto:true});tape.capture(v)}
 assert(v.done&&v.d===c.length,stage.id);assert(v.vel>25&&Math.abs(v.vel-before.vel)<.5,stage.id+" artificial finish stop");assert.equal(v.hits,before.hits);
 assert(Math.abs(v.clock-before.time-1/120)<1e-8);
 assert(tape.seal(v));const last=tape.sample(tape.duration);assert(last.done&&Math.abs(last.vel-v.vel)<1e-5);const end=[v.clock,v.t,v.d,v.vel,v.rev];v.tick(5,{gas:1,brake:1});assert.deepEqual([v.clock,v.t,v.d,v.vel,v.rev],end);
 out.finish.push({stage:stage.id,beforeKmh:re(before.vel*3.6),atLineKmh:re(v.vel*3.6),replayKmh:re(last.vel*3.6),endTime:re(v.clock),steps});
}
// Real packed stage, explicit airborne state crossing line exercises the other
// terminal branch (not a claim that the real finish is itself a jump).
{const c=fafe;select("works");const v=new q.Sn(c);v.reset(false);
 Object.assign(v,{d:c.length-1.6,vel:100/3.6,gear:4,yaw:0,lat:0,running:true,clock:50,airborne:true,air:2,airTime:.3,airWorld:q.ie(c,c.length-1.6)[2]+3,airV:-1});
 const tape=new q.RallyRunTape(v);let before,steps=0;for(;steps<120&&!v.done;steps++){before=v.vel;v.tick(1/120,{gas:0,brake:1,turn:1,auto:true});tape.capture(v)}
 assert(v.done&&v.airborne&&v.vel>25&&Math.abs(v.vel-before)<.5&&v.hits===0);assert(tape.seal(v));const last=tape.sample(tape.duration);assert(last.airborne&&Math.abs(last.vel-v.vel)<1e-5);out.finish.push({stage:"fafe-airborne-fixture",beforeKmh:re(before*3.6),atLineKmh:re(v.vel*3.6),replayKmh:re(last.vel*3.6),steps});
}
for(const id of ids){select(id);const c=fin,v=new q.Sn(c);v.reset(false);Object.assign(v,{d:490,gear:4,vel:75/3.6,airWorld:null});let air=false,segment=null,flights=[];
 for(let k=0;k<2000&&v.d<640;k++){let d=v.d,p=q.ie(c,d),lead=q.ie(c,d+5+v.vel*.23),h=p[3]+v.yaw,dx=lead[0]-p[0]-Math.cos(p[3])*v.lat,dy=lead[1]-p[1]+Math.sin(p[3])*v.lat,curvature=2*(dx*Math.cos(h)-dy*Math.sin(h))/Math.max(19,dx*dx+dy*dy),w=.465/(1+v.vel*v.vel*.0047),turn=Math.max(-1,Math.min(1,Math.atan(curvature*2.45)/w));v.tick(1/120,{gas:Math.min(1,Math.max(0,.27+(75/3.6-v.vel)*.4)),turn,auto:true});
  if(!air&&v.airborne)segment={launchKmh:re(v.vel*3.6),start:re(v.d),height:0};if(v.airborne)segment.height=Math.max(segment.height,v.air||0);if(air&&!v.airborne&&segment){if(segment.height>.03)flights.push({...segment,height:re(segment.height),station:re(v.d),landing:re(v.lat),clearance:re(q.ie(c,v.d)[5]-Math.abs(v.lat))});segment=null}air=v.airborne;
 }
 assert.equal(flights.length,1,id);assert(flights[0].clearance>1.3,id+" safe centreline margin");assert.equal(v.hits,0,id);out.crest.push({id,flights});
}
const c={demo:false,done:false,c:fin,d:419,vel:100/3.6,side:0};
assert.equal(ctx.rallyCrestAdviceV88(c),null);c.d=420;let note=ctx.rallyCrestAdviceV88(c);assert(note.caution&&note.tip.includes("75 km/h"));out.guide.push(note);
c.d=510;c.vel=75/3.6;note=ctx.rallyCrestAdviceV88(c);assert(!note.caution);out.guide.push(note);
c.d=548;note=ctx.rallyCrestAdviceV88(c);assert(note.tip.includes("no hard braking"));out.guide.push(note);
ctx.syncRallyCrestAdviceV88(c,false,false);assert.equal(el("rally-crest-advice-v88").hidden,false);
assert.equal(ctx.rallyCrestAdviceV88(c,true),null);ctx.syncRallyCrestAdviceV88(c,true,false);assert.equal(el("rally-crest-advice-v88").hidden,true);
c.d=566;assert.equal(ctx.rallyCrestAdviceV88(c),null);assert.equal(ctx.rallyCrestAdviceV88({...c,d:450,c:fafe}),null);
console.log(JSON.stringify(out,null,2));console.log("PASS separated records, preserved legacy, recovery provenance, intact flying finishes and 4 safe crest approaches");

