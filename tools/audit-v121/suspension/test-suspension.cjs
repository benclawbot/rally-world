'use strict';
// Actual release Sn tick, packed stage materials, world roads, chase matrices and tape.
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),A=require('node:assert/strict'),crypto=require('crypto');
const old=fs.readFileSync('dist/rally-v120.js','utf8'),now=fs.readFileSync(process.env.RALLY_TEST_SOURCE||'dist/rally.js','utf8');
const dt=1/120,deg=x=>x*180/Math.PI,round=x=>+x.toFixed(5),all=['works','a3','gr','i20','bmw','ferrari','supra'];
function boot(s){
 const c={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car=works'},performance,matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1};
 vm.runInNewContext(s.slice(0,s.indexOf(';function Es(r,e,t)'))+';globalThis.q={Sn,RallyStage,RallyWorld,ie,Mt,O,C,yn,RallyRunTape,RallyReplaySession};})();',c);return c.q;
}
const a=boot(old),b=boot(now);
const profiles=[['fir-pass',220],['ouninpohja',100],['fafe',1500],['monte-lerno',100],['turini-entrevaux',217],['vargasen',150],['panzerplatte',220],['sweet-lamb',525],['turini-entrevaux',737]];
function stage(q,id){if(id==='fir-pass')return JSON.parse(fs.readFileSync('dist/assets/course.json'));const st=q.RallyStage.find(id),buf=zlib.gunzipSync(fs.readFileSync('dist/assets/stage-tour/'+st.pack));return q.RallyStage.parse(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),st)['course.json'];}
const caches=new Map(),courses=(q,id)=>{if(!caches.has(id))caches.set(id,stage(b,id));return {...caches.get(id),length:3900,road:Array.from({length:4010},(_,i)=>[0,i-50,0,0,0,96]),solid:[]};};
function create(q,c,id,d,vel,gear){q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));const v=new q.Sn(c);v.reset(false);v.d=d;v.vel=vel;v.gear=gear;v.rev=q.Mt(vel,gear);return v;}
const omit=new Set(['c','cells','_wheelMaterialV90','exteriorPitchV121','exteriorPitchRateV121','exteriorAirOffsetV121']);
const state=v=>JSON.stringify(Object.fromEntries(Object.keys(v).filter(k=>!omit.has(k)).map(k=>[k,v[k]])));
let identical=0,contactChecks=0,viewChecks=0;
function equal(x,y,label){A.equal(state(x),state(y),label);identical++;}
function checkFrame(q,v){
 const F=v.frame(16/9,'chase'),m=F.vehicle.model;A(m.every(Number.isFinite));
 const model=new q.O().fromArray(m),spec=q.RallyStage.sedan;
 let front=0,rear=0,frontTravel=0,rearTravel=0;
 for(let i=0;i<4;i++){
  const row=i>=2?1:-1,side=i%2?1:-1,center=spec.wheelCenters?.[i]||[side*spec.track,row*spec.half,spec.radius],radius=spec.wheelRadii?.[i]??center[2];
  const p=new q.C(...center),neutral=p.clone().applyMatrix4(model),actual=p.clone().applyMatrix4(new q.O().fromArray(F.vehicle.tyre[i])).applyMatrix4(model);
  const travel=p.clone().applyMatrix4(new q.O().fromArray(F.vehicle.tyre[i])).z-center[2],ground=q.yn(v,center[1]*Math.cos(v.yaw)-center[0]*Math.sin(v.yaw),center[0]*Math.cos(v.yaw)+center[1]*Math.sin(v.yaw));
  A(travel>=-.116000001&&travel<=.140000001);A(Math.abs(actual.z-radius-F.vehicle.pivots[i][2])<1e-7);
  if(!v.airborne&&travel>-.115999&&travel<.139999){A(Math.abs(actual.z-radius-ground)<1e-7);contactChecks++;}
  if(row>0){front+=neutral.z;frontTravel+=travel;}else{rear+=neutral.z;rearTravel+=travel;}
 }
 for(const view of ['roof','body']){
  const f=v.frame(16/9,view);A.equal(JSON.stringify(f.vehicle.model),JSON.stringify(m));A(f.world.every(Number.isFinite));viewChecks++;
 }
 return {pitch:deg(Math.asin(m[6])),frontGap:front*.5,rearGap:rear*.5,frontTravel:frontTravel*.5,rearTravel:rearTravel*.5};
}
const rows=[];
for(const id of all)for(const [sid,d] of profiles){
 for(const [name,speed,gear,command,samples,sign] of [
 ['acceleration',11,2,{gas:1,auto:false},72,1],
 ['braking',29,4,{brake:1,auto:false},72,-1],
 ['reverse acceleration',-2,-1,{gas:1,auto:false},72,-1],
 ['reverse braking',-7,-1,{brake:1,auto:false},48,1],
 ['stationary brake',0,1,{brake:1,auto:false},72,0],
 ['staged launch',0,1,{gas:1,brake:1,auto:true},72,0],
 ['trail braking',24,3,{brake:.75,turn:.6,auto:false},72,-1],
 ]){
 const x=create(a,courses(a,sid),id,d,speed,gear),y=create(b,courses(b,sid),id,d,speed,gear);
 let prev=0;for(let n=0;n<samples;n++){x.tick(dt,command);y.tick(dt,command);equal(x,y,id+' '+sid+' '+name);A(Number.isFinite(y.exteriorPitchV121));A(Math.abs(y.exteriorPitchV121-prev)<.008);prev=y.exteriorPitchV121;}
 const n=checkFrame(b,y),o=x.frame(16/9,'chase'),legacy=deg(Math.asin(o.vehicle.model[6]));
 if(sign){A(sign*n.pitch>.1,id+' '+sid+' '+name+' '+JSON.stringify(n));A(sign*(n.frontGap-n.rearGap)>0);A(sign*(n.rearTravel-n.frontTravel)>0);}
 else A(Math.abs(n.pitch)<1e-8,name+' fabricated weight transfer');
 // Interior/cabin mount and camera remain bit-exact in actual pose.
 A.equal(JSON.stringify(x.frame(16/9,true)),JSON.stringify(y.frame(16/9,true)));
 rows.push({id,sid,name,beforeDeg:round(legacy),afterDeg:round(n.pitch),rearMinusFrontMm:round(1000*(n.rearTravel-n.frontTravel))});
 }
}
const shifts=[],flights=[],replays=[];
for(const id of all){
 const [sid,d]=profiles[1],x=create(a,courses(a,sid),id,d,0,1),y=create(b,courses(b,sid),id,d,0,1);const tape=new b.RallyRunTape(y);let maxDelta=0,gearChanges=0,prior=y.gear,angle=y.exteriorPitchV121;
 for(let i=0;i<840;i++){const cmd={gas:1,auto:true};x.tick(dt,cmd);y.tick(dt,cmd);equal(x,y,id+' sprint');tape.capture(y);maxDelta=Math.max(maxDelta,Math.abs(y.exteriorPitchV121-angle));angle=y.exteriorPitchV121;if(y.gear!==prior){gearChanges++;prior=y.gear;}}
 A(gearChanges>0);A(maxDelta<.008);shifts.push({id,gearChanges,maxDeltaDeg:round(deg(maxDelta)),speedKph:round(y.vel*3.6)});
 const mark=y.t;tape.capture(y);y.done=true;tape.seal(y);A(tape.playable);const replay=new b.RallyReplaySession(tape);
 for(const time of [.2,.9,1.4,3.1,5.9,2.3,0]){replay.seek(time);const sample=tape.sample(time);A.equal(replay.state.exteriorPitchV121,sample.exteriorPitchV121);const f=replay.frame(16/9,{});A(f.vehicle.model.every(Number.isFinite));replays.push({id,time,deg:round(deg(sample.exteriorPitchV121))});}
 const c=courses(b,sid),P=create(a,courses(a,sid),id,d,25,3),Q=create(b,c,id,d,25,3);
 for(let i=0;i<45;i++){P.tick(dt,{gas:1,auto:false});Q.tick(dt,{gas:1,auto:false});equal(P,Q,id+' runup');}
 for(const v of [P,Q]){v.airWorld=1;v.air=1;v.airV=4;v.airTime=0;v.airborne=true;v.airPitch=.12;v.airPitchV=-.18;v.lastGroundY=0;}
 const correction=Q.exteriorPitchV121-Q.pitch*.92;let landed=0;
 for(let i=0;i<180;i++){
 const cmd={gas:i%3===0?1:0,brake:i%3===0?0:1,turn:.75,auto:false};P.tick(dt,cmd);Q.tick(dt,cmd);equal(P,Q,id+' jump');
 if(Q.airborne){A(Math.abs(Q.exteriorPitchV121-Q.pitch*.92-correction)<1e-9);if(i%12===0){checkFrame(b,Q);P.frame(16/9,"chase");P.frame(16/9,"roof");P.frame(16/9,"body");}}
 else if(!landed){landed=i;A(P.lastLanding===Q.lastLanding);A(Q.bump>0);}
 }
 A(landed>0);flights.push({id,landedTick:landed,impact:round(Q.lastLanding),correctionDeg:round(deg(correction))});
 Q.recover();A.equal(Q.exteriorPitchV121,0);A.equal(Q.exteriorPitchRateV121,0);A.equal(Q.exteriorAirOffsetV121,null);
}
const sites=[],w=a.RallyWorld.get(),wrap=x=>Math.atan2(Math.sin(x),Math.cos(x)),heading=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
for(const kind of ['tarmac','gravel','sand','snow']){
 let best=null;for(const e of w.edges.filter(e=>e.surface===kind&&e.length>120&&e.width>=6).slice(0,30))for(let i=6;i<e.points.length-7;i+=5){
 const p=e.points[i],q=e.points[i+5],past=e.points[i-5],h=heading(p,q),before=heading(past,p),s=w.sample(p.x,p.z);
 if(s.roadWeight<.98||s.surface!==kind)continue;
 const score=Math.abs(wrap(before-h))*5+Math.abs(q.y-p.y)/Math.max(1,Math.hypot(p.x-q.x,p.z-q.z));
 if(!best||score<best.score)best={kind,edge:e.id,pose:{x:p.x,y:p.z,heading:h},score};
 } A(best);sites.push(best);
}
const world=[];
for(const id of all)for(const site of sites)for(const mode of ['acceleration','braking']){
 function start(q){const c=q.RallyWorld.createCourse(),v=create(q,c,id,0,mode==='acceleration'?11:24,mode==='acceleration'?2:3);c.pose={...site.pose};q.RallyWorld.updateMaterial(v);return v;}
 const x=start(a),y=start(b);const cmd={gas:mode==='acceleration'?1:0,brake:mode==='braking'?1:0,auto:false};
 for(let i=0;i<60;i++){x.tick(dt,cmd);y.tick(dt,cmd);equal(x,y,id+' world '+site.kind);A.equal(JSON.stringify(x.c.pose),JSON.stringify(y.c.pose));}
 const pitch=y.exteriorPitchV121;
 A(mode==='acceleration'?pitch>0:pitch<0,id+' '+site.kind+' '+mode+' '+pitch);
 checkFrame(b,y);world.push({id,kind:site.kind,mode,beforeDeg:round(deg(x.pitch*.92)),afterDeg:round(deg(pitch))});
}
// True packed Fafe crest, not an injected airborne initial condition.
const realJumps=[],cap=(x,l,h)=>Math.max(l,Math.min(h,x));
for(const id of all){
 const c0={...stage(a,'fafe'),length:1763+72},c1={...stage(b,'fafe'),length:1763+72};
 const x=create(a,c0,id,1763-45,100/3.6,4),y=create(b,c1,id,1763-45,100/3.6,4);
 let maxAir=0,airTicks=0,land=0,offset=null,prior=0,maxDelta=0;
 for(let i=0;i<21*120&&!y.done;i++){
  const h=b.ie(c1,y.d),ahead=b.ie(c1,y.d+6+.72*y.vel),hd=h[3]+y.yaw,dx=ahead[0]-h[0]-y.lat*Math.cos(h[3]),dy=ahead[1]-h[1]+y.lat*Math.sin(h[3]);
  const steer=cap(Math.atan(2.45*2*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(1,dx*dx+dy*dy))/(.465/(1+.0047*y.vel*y.vel)),-1,1);
  const cmd={gas:cap(.41+(100/3.6-y.vel)*.55,0,1),brake:cap((y.vel-100/3.6)*.32,0,1),turn:steer,auto:true};
  x.tick(dt,cmd);y.tick(dt,cmd);equal(x,y,id+' packed Fafe crest');
  if(y.airborne){airTicks++;maxAir=Math.max(maxAir,y.air);const k=y.exteriorPitchV121-y.pitch*.92;if(offset===null)offset=k;else A(Math.abs(k-offset)<1e-10);}
  else{if(offset!==null){land++;offset=null;}}
  maxDelta=Math.max(maxDelta,Math.abs(y.exteriorPitchV121-prior));prior=y.exteriorPitchV121;
 }
 A(y.done&&airTicks>25&&maxAir>.20&&land>0,id+' '+airTicks+' '+maxAir+' '+land);
 realJumps.push({id,airTicks,maxAir:round(maxAir),land,impact:round(y.lastLanding),maxDeltaDeg:round(deg(maxDelta)),hits:y.hits,clock:round(y.clock)});
}
const report={realJumps,sha256:crypto.createHash('sha256').update(now).digest('hex'),identicalPhysicsTicks:identical,contactChecks,viewChecks,rows,shifts,flights,replays,world,sites};
console.log(JSON.stringify(report,null,2));console.error('PASS',rows.length,'stage/vehicle maneuvers,',world.length,'real world road maneuvers;',identical,'bit-identical physics ticks;',contactChecks,'hub-ground matrix checks;',viewChecks,'roof/body poses;',shifts.length,'sprints,',flights.length,'flights,',replays.length,'replay seeks.');
