'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2]||'dist/rally.js','utf8'),storage=new Map(),nodes=new Map(),location={search:'',href:'https://rally.example/'};
const node=id=>{if(!nodes.has(id))nodes.set(id,{setAttribute(){},addEventListener(){}});return nodes.get(id)};
const ctx={console,TextDecoder,URLSearchParams,URL,location,matchMedia:()=>({matches:false}),document:{getElementById:node},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,String(v))},Di:n=>n.toFixed(2),st(){},Se:false,rallyReplay:null};
vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={RallyStage,RallyDamagePrototype,RallyCompetitionV124,RallyStageWeatherV124,Sn};})();',ctx);
Object.assign(ctx,ctx.q);
vm.runInContext(s.slice(s.indexOf('const RallyWRCRecordsV88='),s.indexOf('function vlWrcResultV88()'))+';globalThis.career=RallyCareerV124;',ctx);ctx.RallyCareerV124=ctx.career;
const {career:c,RallyStage:S,RallyDamagePrototype:D,RallyCompetitionV124:P}=ctx;
S.activateVehicle(S.describeVehicle('works'));D.setMode('surface');
const stage=S.find('corsica-ss09'),l=stage.length;assert(l>47000);
const mk=(s)=>({c:{stage:s,length:s.length},d:0,clock:0,lat:0,yaw:0,vel:25,side:0,demo:false,done:false,running:true,recoveries:0});
function drive(st,time,invalid=false){
 const car=mk(st);D.reset(car,false,'surface');P.reset(car,false);c.begin(car);
 const ticks=Math.ceil(time/.1);for(let i=0;i<=ticks;i++){car.clock=time*i/ticks;car.d=st.length*i/ticks;car.lat=Math.sin(car.clock/21)*.7;car.yaw=Math.sin(car.clock/18)*.3;c.tick(car);}
 car.done=true;car.timingLimitedV85=invalid;c.finish(car);return car;
}
function own(id){const pair=[...storage].find(([k])=>k.includes('.ghost.'+id+'.'));return pair&&JSON.parse(pair[1])}
drive(stage,4700);let g=own(stage.id);assert(g,'long-stage ghost must be saved');assert(g.rows.length<=10000);assert(c.validTrace(g,stage.id,'works',l));assert.equal(g.time,4700);assert.equal(g.rows[0][0],0);assert.equal(g.rows.at(-1)[0],470000);
for(const t of [0,19.3,1996,2100,3899.2,4699,4700]){const r=c.interpolate(g.rows,t);assert(Math.abs(r[0]-l*t/4700)<.16,'interp '+t+' '+r[0]);}
drive(stage,4800);assert.equal(own(stage.id).time,4700);drive(stage,2005,true);assert.equal(own(stage.id).time,4700);
drive(stage,2300);g=own(stage.id);assert.equal(g.time,2300);assert(c.validTrace(g,stage.id,'works',l));assert(g.rows.length<=10000);
assert(!c.validTrace({...g,time:50000},stage.id,'works',l));assert(!c.validTrace(g,'germany-ss13','works',l));
const small=S.find('fafe');drive(small,80);const short=own(small.id);assert.equal(short.time,80);assert(short.rows.length>=395&&short.rows.length<=405);assert(c.validTrace(short,small.id,'works',small.length));
console.log('PASS: 47.096km stage ghost 4700s & 2300s, PB/reject invalid, bounded recording, interpolated positions, short ghost compatibility');
const groups=new Map();for(const st of S.all){const p=st.fullWrc?st.rallyId:'practice';if(!groups.has(p))groups.set(p,[]);groups.get(p).push(st)}
const key='rallyWorld.career.v124.champ';let checks=0;
for(const [name,stages] of groups){
 location.search='';P.configure({enabled:true,compound:'auto'});assert(c.startChamp(stages));let camp=JSON.parse(storage.get(key));location.search='?champ='+camp.id;assert.equal(camp.stages.length,stages.length);
 for(const st of stages){const car=mk(st);let state=P.reset(car,false);assert(state?.compound,name+' missing tyre');c.begin(car);car.clock=st.length/28;car.d=st.length;car.done=true;c.tick(car);c.finish(car);camp=JSON.parse(storage.get(key));assert(camp.results[st.id],st.id);assert.equal(camp.results[st.id].find(x=>x.name==='YOU').time,car.clock);checks++}
 assert.equal(Object.keys(camp.results).length,stages.length);assert.equal(Object.values(camp.allocation).reduce((a,b)=>a+b,0),11-stages.length);
}
console.log('PASS',groups.size,'actual route groups',checks,'campaign stage tyre reservations and results; no unfinishable country campaign');
