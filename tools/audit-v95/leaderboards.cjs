/* The actual V95 result functions and Greenvale gate counter. Storage is
   instrumented, not the ranking code: faster interrupted times must never write. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.join(__dirname,'../..'),s=fs.readFileSync(path.join(root,'dist/rally.js'),'utf8'),store=new Map(),writes=[],nodes=new Map();
const ctx={finishCinematicV114:null,rallyReplay:null,console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&event=greenvale'},matchMedia:()=>({matches:false}),V:id=>{if(!nodes.has(id))nodes.set(id,{});return nodes.get(id)},Ce(){},ee:{update(){}},Ln(){},Di:n=>n.toFixed(2),rallyTape:null,localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>{writes.push(k);store.set(k,String(v))}}};
vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={RallyStage,RallyDamagePrototype,Greenvale};})();',ctx);
const {RallyStage,RallyDamagePrototype,Greenvale}=ctx.q;Object.assign(ctx,ctx.q);
vm.runInContext(s.slice(s.indexOf('function finishStartV114(){'),s.indexOf('function finishEndV114(')),ctx);
vm.runInContext(s.slice(s.indexOf('function rallyDamageRecordKey('),s.indexOf('/* HANDLING_SETTINGS */'))+';globalThis.records=RallyWRCRecordsV88;',ctx);
function finish(id,practice,clock,mode,recover){
 RallyStage.activateVehicle(RallyStage.describeVehicle(id));RallyDamagePrototype.setMode(mode);
 ctx.T={c:{stage:{id:'fafe'}},clock,running:true,done:true,contextPracticeV95:practice,recoveries:recover,hits:3,vel:10,side:2};
 RallyDamagePrototype.reset(ctx.T,false,mode);ctx.rallyTape={carId:id,seal(){}};ctx.Vl();
}
let tested=0;
for(const id of ['works','a3','gr','i20'])for(const mode of ['surface','full'])for(const recover of [0,1]){
 const keys=ctx.records.ids({stage:{id:'fafe'}},mode,id,recover>0);
 store.clear();writes.length=0;finish(id,false,150,mode,recover);assert.equal(Number(store.get(keys.car)),150);
 const old=JSON.stringify([...store]);writes.length=0;finish(id,true,135,mode,recover);
 assert.equal(JSON.stringify([...store]),old);assert.equal(writes.length,0);assert.match(ctx.V('best').textContent,/Practice.*No personal best/);
 ctx.vlWrcResultV88();assert.equal(writes.length,0,'writer also rejects direct interrupted call');
 finish(id,false,145,mode,recover);assert.equal(Number(store.get(keys.car)),145);tested++;
}
const distances=[205,390,570,755,940,1090,1245,1410,1580,1745],points=Array.from({length:1900},(_,i)=>({x:0,z:i,distance:i})),world={edges:[]};world.edges[310]={points};const c={c:{world},_droppedFrameV85:0};
const cross=(i,step=1)=>Greenvale.tick(c,{x:0,y:distances[i]-.1},0,distances[i]+.1,step);
RallyDamagePrototype.setMode('surface');Greenvale.reset();distances.forEach((v,i)=>cross(i,2));assert(Greenvale.state.record);
const prev=Greenvale.state.best,w=JSON.stringify([...store]);writes.length=0;Greenvale.reset();cross(0);cross(1);const before=Greenvale.state;Greenvale.graphicsInterrupted();assert.equal(Greenvale.state.next,before.next);assert.equal(Greenvale.state.elapsed,before.elapsed);
for(let i=2;i<distances.length;i++)cross(i);assert.equal(Greenvale.state.best,prev);assert.equal(Greenvale.state.graphicsInvalidV95,true);assert.equal(Greenvale.state.record,false);assert.equal(writes.length,0);assert.equal(JSON.stringify([...store]),w);
Greenvale.reset();assert.equal(Greenvale.state.graphicsInvalidV95,false);distances.forEach((v,i)=>cross(i,1));assert(Greenvale.state.record);assert(Greenvale.state.best<prev);
console.log('PASS',tested,'WRC car/damage/recovery combinations: faster interrupted time cannot write car/class/overall; fresh ranked retry writes. Greenvale preserves checkpoints, rejects interrupted PB and accepts fresh attempt.');
