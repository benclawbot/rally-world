'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict'),{performance}=require('node:perf_hooks'),zlib=require('node:zlib');
const root=process.argv[2]||path.resolve(__dirname,'../..'),s=fs.readFileSync(path.join(root,'dist/rally.js'),'utf8');
const store=new Map(),nodes=new Map(),location={search:'',href:'https://rally.example/?stage=fafe'};
const node=id=>{if(!nodes.has(id))nodes.set(id,{setAttribute(){},addEventListener(){},hidden:true});return nodes.get(id)};
const ctx={console,TextDecoder,URLSearchParams,URL,location,matchMedia:()=>({matches:false}),document:{getElementById:node},localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,String(v))},Di:n=>n.toFixed(2),Se:false,rallyReplay:null};
vm.createContext(ctx);
vm.runInContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={WorldGeography:globalThis.WorldGeography,rallyRoute,RallyRegionalTrials:globalThis.RallyRegionalTrials,RallyStage,RallyDamagePrototype,Sn,ie,Mt};})();',ctx);
Object.assign(ctx,ctx.q);
vm.runInContext(s.slice(s.indexOf('const RallyWRCRecordsV88='),s.indexOf('function vlWrcResultV88()'))+';globalThis.career=RallyCareerV124;',ctx);
const {career:c,RallyStage:S,RallyRegionalTrials:api,RallyDamagePrototype:D}=ctx,w=ctx.WorldGeography.create(61),routes=api.routes(w);
assert.equal(routes.length,11);
let gates=0;
const rules={car:'works',mode:'solo',difficulty:'club',damage:'surface',condition:'clear',gearbox:'auto',brakeAssist:true,steering:0,balance:0};
for(const t of routes.filter(a=>a.endurance)){
 assert.ok(t.length>=10000&&t.length<=20000);
 assert.ok(t.gates.length>200);
 const grid=api.grid(w,t,'solo');assert.ok(w.nearestRoad(grid.player.x,grid.player.z).distance<1);assert.throws(()=>api.grid(w,t,'duel'));
 const ses=api.createSession(ctx.localStorage);ses.arm(t,rules);ses.start();ses.countdown(3);
 for(let i=0;i<t.gates.length;i++){
  const g=t.gates[i];
  assert.ok(w.nearestRoad(g.x,g.z).distance<3.5,t.id+' gate '+i);
  assert.ok(Math.abs(Math.hypot(g.fx,g.fz)-1)<1e-8);
  const a={x:g.x-.1*g.fx,z:g.z-.1*g.fz},b={x:g.x+.1*g.fx,z:g.z+.1*g.fz};
  assert.equal(api.crossing(g,b,a),null);assert.ok(Math.abs(api.crossing(g,a,b)-.5)<1e-6);
  // Route timing fixture advances between gate crossings at 24 m/s.
  if(i){for(let j=0;j<Math.floor((g.m-t.gates[i-1].m)/24*120);j++)ses.tick(a,a,1/120,1/120)}
  ses.tick(a,b,1/120,1/120);gates++;
 }
 assert.equal(ses.state.next,t.gates.length);ses.finish('finished');assert.ok(ses.state.valid&&ses.state.record);
 console.log(t.id,t.length.toFixed(2)+'m',t.gates.length+' gates',ses.state.elapsed.toFixed(1)+'s timed');
}
const stage=S.find('fafe'),car={c:{stage,length:stage.length},d:0,lat:0,yaw:0,vel:26,side:0,clock:0,running:true,done:false,demo:false,damageDNF:false,recoveries:0};
S.activateVehicle(S.describeVehicle('works'));D.setMode('surface');D.reset(car,false,'surface');
function finish(seconds,invalid=false){Object.assign(car,{d:0,clock:0,done:false,recoveries:0,timingLimitedV85:false});c.begin(car);for(let i=0;i<=seconds*120;i++){car.clock=i/120;car.d=stage.length*i/(seconds*120);c.tick(car)}car.done=true;car.timingLimitedV85=invalid;assert.equal(c.finish(car),false)}
finish(80);const own=[...store].find(([k])=>k.includes('.ghost.'));
assert.ok(own);const g=JSON.parse(own[1]);assert.ok(c.validTrace(g,'fafe','works',stage.length));assert.equal(g.time,80);
finish(82);assert.equal(store.get(own[0]),own[1]);finish(65,true);assert.equal(store.get(own[0]),own[1]);finish(75);assert.equal(JSON.parse(store.get(own[0])).time,75);
assert.equal(c.validTrace({...g,rows:[[0,0,0,0],[1,1,0,0]]},'fafe','works',stage.length),false);
assert.equal(c.validTrace(g,'ouninpohja','works',stage.length),false);assert.ok(c.interpolate(g.rows,40)[0]>900);
const splits=JSON.parse([...store].find(([k])=>k.includes('.splits.'))[1]);assert.equal(splits.splits.length,3);assert.ok(Math.abs(splits.splits[0]-25)<.015);
location.search='?recce=1&stage=fafe';car.done=false;car.d=300;car.clock=0;c.begin(car);assert.ok(c.isRecce(car));assert.ok(c.input(car,{gas:1,brake:0}).gas===0);assert.ok(c.note(car,false,'Tightens'));assert.ok(c.note(car,true));assert.ok(c.note(car,false,'Crest'));car.done=true;assert.equal(c.finish(car),true);assert.match(JSON.stringify([...store]),/Crest/);
const legacyStages=S.all.filter(s=>!s.fullWrc);location.search='';const next=c.startChamp(legacyStages);assert.match(next,/champ=/);const champ=JSON.parse(store.get('rallyWorld.career.v124.champ'));location.search='?champ='+champ.id;
for(const ss of legacyStages)c.champScore(champ,ss,ss.length/34,true);
assert.equal(c.standing(champ)[0][0],'YOU');assert.equal(c.standing(champ)[0][1],203);
c.champScore(champ,S.all[0],999,false);assert.equal(c.standing(champ)[0][1],203);
const bad={stages:legacyStages.map(s=>s.id),results:{}};c.champScore(bad,S.all[0],0,false);assert.equal(c.standing(bad).find(a=>a[0]==='YOU')[1],0);
location.search='';car.done=false;car.d=car.clock=0;c.begin(car);const n=120000,start=performance.now();for(let i=0;i<n;i++){car.clock=i/120;car.d=stage.length*((i%7000)/7000);c.tick(car)}const elapsed=performance.now()-start;
console.log('PASS',gates,'endurance gates; ghost PB/reject interrupted/import format/splits; recce notes/no ranked writes; championship 8-stage/Power Stage/no duplicate/DNF; '+(elapsed/n*2).toFixed(5)+' ms career tick per 60Hz frame (Node CPU fixture; no hardware FPS claim)');

// Actual stage geometry and actual shipped dynamics, with navigator-style steering.
const raw=zlib.gunzipSync(fs.readFileSync(path.join(root,'dist/assets/stage-tour',stage.pack))),data=S.parse(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),stage);
S.prepareBackdrop(data);
const course=data['course.json'],drive=new ctx.Sn(course),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function simulate(practice){
 location.search=practice?'?recce=1&stage=fafe':'?stage=fafe';drive.reset(false);c.begin(drive);let ticks=0,max=0;
 while(!drive.done&&ticks++<300*120){
  const tyre=S.surface(course.stage,drive.d);let maxCurve=.006;
  for(let off=0;off<=Math.max(20,drive.vel*1.45);off+=4)maxCurve=Math.max(maxCurve,Math.abs((ctx.ie(course,drive.d+off+2)[3]-ctx.ie(course,drive.d+off-2)[3])/4));
  const target=Math.max(5.8,Math.min(18,Math.sqrt(2.5*tyre.grip/maxCurve)));
  const here=ctx.ie(course,drive.d),ahead=ctx.ie(course,drive.d+Math.max(3.5,2.5+drive.vel*.27)),hd=here[3]+drive.yaw;
  const dx=ahead[0]-here[0]-Math.cos(here[3])*drive.lat,dy=ahead[1]-here[1]+Math.sin(here[3])*drive.lat;
  const demand=2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(25,dx*dx+dy*dy),limit=.465/(1+Math.abs(drive.vel)**2*.0047);
  const turn=clamp(Math.atan(demand*2.45)/limit,-1,1);
  drive.tick(1/120,c.input(drive,{turn,gas:clamp((target-drive.vel)*.45,0,1),brake:clamp((drive.vel-target)*.34,0,1),slide:0,back:0,auto:true}));c.tick(drive);
  max=Math.max(max,drive.vel);assert.ok(Number.isFinite(drive.d)&&Number.isFinite(drive.lat));
 }
 assert.ok(drive.done,'actual course finish');assert.equal(c.finish(drive),practice);console.log('Fafe actual',practice?'recce':'race',ticks,'physics ticks',drive.clock.toFixed(2)+'s', (max*3.6).toFixed(1)+'km/h max',drive.hits+' contacts');
}
simulate(true);
for(const k of store.keys())if(k.includes(".ghost.")||k.includes(".splits.")||k.includes(".classSplits."))store.delete(k);
simulate(false);
const recorded=JSON.parse([...store].find(([k])=>k.includes(".ghost."))[1]);assert.ok(c.validTrace(recorded,stage.id,"works",course.length));assert.ok(Math.abs(recorded.time-drive.clock)<.01);
console.log("Actual Fafe clean replay ghost has",recorded.rows.length,"sampled physical poses");
