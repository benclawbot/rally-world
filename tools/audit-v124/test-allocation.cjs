'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=process.argv[2]||path.resolve(__dirname,'../..'),s=fs.readFileSync(path.join(root,'dist/rally.js'),'utf8'),storage=new Map(),nodes=new Map(),location={search:'',href:'https://rally.example/'};
const node=id=>{if(!nodes.has(id))nodes.set(id,{setAttribute(){},addEventListener(){}});return nodes.get(id)};
const ctx={console,TextDecoder,URLSearchParams,URL,location,matchMedia:()=>({matches:false}),document:{getElementById:node},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,String(v))},Di:n=>n.toFixed(2),st(){},Se:false,rallyReplay:null};
vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={RallyStage,RallyDamagePrototype,RallyCompetitionV124,RallyStageWeatherV124,Sn};})();',ctx);
Object.assign(ctx,ctx.q);
vm.runInContext(s.slice(s.indexOf('const RallyWRCRecordsV88='),s.indexOf('function vlWrcResultV88()'))+';globalThis.career=RallyCareerV124;',ctx);ctx.RallyCareerV124=ctx.career;
const {career:c,RallyStage:S,RallyDamagePrototype:D,RallyCompetitionV124:P,RallyStageWeatherV124:W}=ctx;
const legacyStages=S.all.filter(s=>!s.fullWrc);
const key='rallyWorld.career.v124.champ',saved=()=>JSON.parse(storage.get(key)),total=k=>Object.values(k.allocation).reduce((a,b)=>a+b,0);
S.activateVehicle(S.describeVehicle('works'));D.setMode('surface');
P.configure({enabled:true,compound:'wet'});
assert.ok(c.startChamp(legacyStages));
let camp=saved();assert.ok(camp.advanced&&total(camp)===11);
location.search='?champ='+camp.id;
const stage=legacyStages[0];
const mk=(s)=>({c:{stage:s,length:s.length},d:0,clock:0,lat:0,yaw:0,vel:0,side:0,demo:false,done:false,running:true,recoveries:0});
function start(stage){
 const car=mk(stage);D.reset(car,false,'surface');const state=P.reset(car,false);assert.ok(state,'campaign advanced latch');
 c.begin(car);return {car,state};
}
function complete(car,invalid=false){
 car.clock=car.c.length/28;car.d=car.c.length;car.done=true;car.damageDNF=invalid;c.tick(car);c.finish(car);
}
let {car,state}=start(stage);assert.equal(state.compound,'wet');assert.equal(total(saved()),11);
P.configure({enabled:false,compound:'hard'}); ({car,state}=start(stage));assert.equal(state.compound,'wet');assert.equal(total(saved()),11);complete(car);
assert.equal(total(saved()),10);assert.equal(saved().allocation.wet,2);
({car,state}=start(stage));assert.equal(state.compound,'wet');complete(car);assert.equal(total(saved()),10);
assert.ok(c.cycleNextSet(car));let nextId=legacyStages[1].id;const selected=saved().reserved[nextId];assert.ok(selected);assert.equal(total(saved()),10);
P.configure({enabled:false,compound:'wet'});
let consumed=1;
for(const st of legacyStages.slice(1)){const a=start(st),before=saved(),expected=before.reserved[st.id];assert.equal(a.state.compound,expected);assert.ok(before.allocation[expected]>0);complete(a.car,st.id==='fafe');const after=saved();assert.equal(total(after),total(before)-1);assert.equal(after.allocation[expected],before.allocation[expected]-1);consumed++}
assert.equal(consumed,8);assert.equal(total(saved()),3);assert.equal(saved().results.fafe.find(p=>p.name==='YOU').pts,0);
assert.ok(Object.keys(saved().results).length===8);
assert.equal(c.cycleNextSet(car),false);
// Standard campaign ignores later preferences and does not allocate.
location.search='';P.configure({enabled:false,compound:'auto'});c.startChamp(legacyStages);camp=saved();assert.equal(camp.advanced,false);assert.equal(camp.allocation,undefined);
location.search='?champ='+camp.id;P.configure({enabled:true,compound:'stud'});const standard=mk(stage);assert.equal(P.reset(standard,false),null);c.begin(standard);complete(standard);assert.ok(saved().results[stage.id]);assert.equal(saved().allocation,undefined);
// Existing save from before allocation retains original rules.
camp={id:'legacy',car:'works',stages:legacyStages.map(s=>s.id),results:{}};storage.set(key,JSON.stringify(camp));location.search='?champ=legacy';
assert.equal(P.reset(mk(stage),false).compound,'stud');assert.equal(saved().allocation,undefined);
location.search='';assert.equal(P.reset(mk(stage),false).compound,'stud');
assert.equal(P.reset(mk(stage),true),null);
// Forecast actual authored 180-second weather ranges: each tier encloses sampled range and narrows precision.
let comparisons=0;for(const st of S.all){
 const actual=W.forecast(st,0,180),bands=[];
 for(let j=0;j<3;j++){c.forecastUI(st);const caption=node('career-forecast').textContent,match=caption.match(/Rain (\d+)–(\d+)% · Snow (\d+)–(\d+)%/);assert.ok(match,caption);
 const a=match.slice(1).map(Number);for(const [k,i] of [['rain',0],['snow',2]]){assert.ok(a[i]<=actual.range[k].min*100+.001);assert.ok(a[i+1]>=actual.range[k].max*100-.001)}
 bands.push([node('career-forecast-tier').textContent,a[1]-a[0]+a[3]-a[2]]);comparisons++;c.cycleForecast(st);
 }
 const b=Object.fromEntries(bands);assert.ok(b['Forecast: Clerk']>=b['Forecast: Scout']&&b['Forecast: Scout']>=b['Forecast: Meteorologist']);
}
console.log('PASS: eight-stage campaign reserves and spends 8 of 11 sets, restarts and duplicate outcomes consume none, manual next-stage reservation persists, exhausted compound falls back, DNF consumes one, Standard and legacy saves remain unrestricted, '+comparisons+' real stage/tier forecast comparisons.');
