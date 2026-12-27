'use strict';
// Maintained V88 regression from V87 event-compatible fixture. Keep actual
// production exports and all old physics/clock threshold assertions. A named
// WRC clock-only course avoids an accidental undefined stage ID in storage.
// Seed both legacy namespaces; require strict preservation and newly qualified
// clean car/class/overall records for a valid run. Normal assists are allowed.
// Real shipped Ks, Sn, RallyWorld.contact/traffic, result writer and tape logic.
// Test doubles represent DOM/render/audio and input sources only; not a GPU/frame-rate claim.
const fs=require('fs'),path=require('path'),vm=require('vm'),A=require('assert/strict'),crypto=require('crypto'),zlib=require('zlib');
const [, , game,baseline,assets]=process.argv,read=x=>fs.readFileSync(x,'utf8'),S=read(game),B=read(baseline),ids=['works','a3','gr','i20','bmw','ferrari'];
const proof={entrySHA256:crypto.createHash('sha256').update(S).digest('hex'),clock:[],brake:[],collisions:[],drives:[],sprint:[]};
const dom=new Map(),saved=new Map(),el=id=>dom.get(id)||dom.set(id,{style:{},hidden:false,open:false,textContent:''}).get(id),storage={getItem:k=>saved.get(k),setItem:(k,v)=>saved.set(k,v)};
const base=JSON.parse(read(path.join(assets,'course.json'))),road=Array.from({length:3500},(_,i)=>[0,i-50,0,0,0,90]);
function box(src,id='works',mode=''){
 const u=new URL('https://example.test/?car='+id+mode),ctx={TextDecoder,URL,URLSearchParams,console,performance,localStorage:storage,location:{search:u.search,href:u.href},matchMedia:()=>({matches:false}),document:{hidden:false},requestAnimationFrame(){},innerWidth:1100,innerHeight:720};vm.createContext(ctx);
 const cut=src.indexOf(';function Es(r,e,t)');const exports=';globalThis.q={Sn,ie,RallyStage,RallyWorld,Greenvale,D:RallyDamagePrototype,Traffic:RallyWorldTraffic,RallyRunTape,RegionalTrialsUI:typeof RegionalTrialsUI==="undefined"?null:RegionalTrialsUI};})();';
 vm.runInContext(src.slice(0,cut)+exports,ctx);return ctx;
}
function flat(s=1){return {...base,stage:{id:"clock-fixture",world:true,worldMaterial:{grip:s,rough:s===1?.06:.24}},road,length:3100,solid:[]}}
function car(q,stage,start=100,speed=100){
 const c=new q.Sn(stage);c.reset(false);c.d=start;c.vel=speed/3.6;c.gear=3;return c;
}
const near=(actual,value,eps,message)=>A(Math.abs(actual-value)<eps,message+': '+actual+' ≠ '+value);
function frameLoop(src,hz,seconds,extras={}){
 const legacy='firPass.tour.v1.clock-fixture';saved.set(legacy,'0.15');saved.set(legacy+'.clock-v85','0.30');
 const ctx=box(src);const q=ctx.q,c=car(q,flat(),100,15);
 const tape=new q.RallyRunTape(c),noop=()=>{};
 const ks=src.slice(src.indexOf(src.includes('/* RALLY_V85_FIXED_CLOCK */')?'/* RALLY_V85_FIXED_CLOCK */':'function Ks(r){'),src.indexOf('async function Gl(){'));
 const vl=src.slice(src.indexOf('function rallyDamageRecordKey(course,mode'),src.indexOf('/* HANDLING_SETTINGS */'));
 Object.assign(ctx,{T:c,Et:{observe:noop,paint:()=>true},Zs:()=>({gas:1,auto:true}),RallyPerfV64:{enabled:false},RallyFPSIndicator:{tick:noop,hide:noop},RallyDamagePrototype:q.D,RallyStage:q.RallyStage,RegionalTrialsUI:q.RegionalTrialsUI||{loading:()=>false},V:el,Ui:el,Di:x=>x.toFixed(2),Ce:noop,ee:{update:noop},Ln:noop,Y:(n,l,h)=>Math.max(l,Math.min(h,n)),updateRoad:noop,updateDamageMeter:noop,RallyNav:{tick:noop},pollChaseCamera:noop,WorldMenu:{},rallyReplay:null,rallyTape:tape,Oe:null,Tt:0,Se:false,Xt:false,ze:'chase',ke:false,Pn:false,cameraTunings:{},Es:()=>[],se:noop,Cn:[]});
 vm.runInContext(vl+ks,ctx);
 let wall=0,ticks=0;const tick=c.tick.bind(c);c.tick=(...a)=>{ticks++;return tick(...a)};
 for(let j=1;j<=Math.round(hz*seconds);j++){wall=j*1000/hz;ctx.Ks(wall);}
 const atEnd=c.clock,atT=c.t;
 // Paused, garage and hidden time should not leak into the clock.
 for(const [kind,setting] of [['pause',()=>{ctx.Se=true}],['garage',()=>{ctx.Se=false;el('garage').open=true}],['hidden',()=>{el('garage').open=false;ctx.document.hidden=true}]]){
  setting();ctx.Ks(wall+=500);if(src===S)near(c.clock,atEnd,1e-7,kind);
 }
 ctx.document.hidden=false;ctx.Se=false;el('garage').open=false;
 const res={hz,wall:seconds,clock:atEnd,sim:atT,distance:c.d-100,pbBlocked:!!c.timingLimitedV85,ticks};
 if(src===S){
  near(atEnd,seconds,1e-6,'wall race clock');
  const before=new Map(saved);c.done=true;ctx.Vl();A(c.t>0&&tape.playable);near(tape.duration,seconds,1e-6,'real-time replay duration');near(tape.sample(tape.duration).clock,c.clock,1e-6,'replay end clock');near(tape.sample(seconds*.6).clock,seconds*.6,1e-5,'mid replay timestamp');
  if(hz<4){A(c.timingLimitedV85&&el('best').textContent.includes('No personal best'));A.deepEqual(saved,before);}
  else {
   A(!c.timingLimitedV85);
   for(const suffix of ['car.works.clean','class.classic.clean','overall.clean'])near(Number(saved.get(legacy+'.clock-v85.v88.'+suffix)),4,1e-6,'qualified clock record '+suffix);
   A.equal(saved.get(legacy),'0.15');A.equal(saved.get(legacy+'.clock-v85'),'0.30');
   A(!saved.has(legacy+'.clock-v85.v88.car.works.recovery'));
  }
  c.reset(false);A(!c.timingLimitedV85&&c._simCarryV85===0,'reset timed status');
 }return res;
}
const baseline5=frameLoop(B,5,4),normal=[1,2,5,15,30,60,90,120,144].map(h=>frameLoop(S,h,4));
proof.clock={before5:baseline5,after:normal};
for(const s of normal.filter(x=>x.hz>=4)){near(s.sim,4,1e-6,'fixed-step phase');near(s.distance,normal.find(x=>x.hz===60).distance,1e-7,'render-rate independent distance');}
for(const s of normal.filter(x=>x.hz<4))A(s.ticks<=s.hz*4*30+1);
const nums=[0,.003,.006,.01,.02,.03,.035,.039,.04,.041,.045,.05,.06,.10,.15,.20,.22,.25,.42,.75,1];
function yaw(q,surface,n,side){const c=car(q,flat(surface));for(let i=0;i<120;i++)c.tick(1/120,{brake:n,turn:side,auto:true,brakeAssist:true});A([c.yaw,c.vel,c.side,c.slip].every(Number.isFinite));return c.yaw*180/Math.PI;}
for(const id of ids){const q=box(S,id,'&mode=world').q,old=box(B,id,'&mode=world').q;
 for(const surf of [1,.47]){for(const turn of [-1,1]){
  const out=nums.map(n=>yaw(q,surf,n,turn)),b30=yaw(old,surf,.03,turn),b45=yaw(old,surf,.045,turn);
  const oldJump=100*Math.abs(b30-b45)/Math.abs(b30),jump=100*Math.abs(out[5]-out[10])/Math.abs(out[5]);
  A(jump<5,id+' feather brake seam '+jump);A(Math.abs(out[7]-out[9])<.5,id+' adjacent pedal angle jump');
  proof.brake.push({id,surf,turn,oldJumpPct:oldJump,jumpPct:jump,out});
 }}
 const qid=q.RallyStage.sedan.id;A.equal(qid,id);
 const c=car(q,flat(.8));let drive,lever;
 for(let i=0;i<120;i++){c.tick(1/120,{turn:.72,gas:1,auto:true});if(c.skid?.rearDriveTorqueV85>0)drive=[c.skid.frontDriveTorqueV85,c.skid.rearDriveTorqueV85];}
 A(drive?.[1]>0,id+' rear torque');A(id==='bmw'||id==='ferrari'?drive[0]===0:drive[0]>0,id+' front torque distribution');
 for(let i=0;i<60;i++){c.tick(1/120,{turn:.72,gas:1,slide:1,auto:true});if(c.skid)lever=[c.skid.frontDriveTorqueV85,c.skid.rearDriveTorqueV85];}
 A(id==='bmw'||id==='ferrari'?lever[0]===0:true,id+' lever rerouted torque to front');proof.drives.push({id,drive,lever});
}
const worldBoxes=new Map();
function worldCase(src,id,kind,air,obstacle={}){const key=(src===S?'new:':'old:')+id,ctx=worldBoxes.get(key)||worldBoxes.set(key,box(src,id,'&mode=world')).get(key),q=ctx.q,w=q.RallyWorld.get();const model=q.D.profiles[id],g=0;
 const course=q.RallyWorld.createCourse(),c=new q.Sn(course);c.running=true;c.d=c.lat=0;c.yaw=0;c.vel=20;c.side=c.slip=0;c.airborne=air>0;c.air=air;c.airWorld=air;c.airV=0;
 const heading=obstacle.heading||0,shape=obstacle.bounds||[[-3,-2,0],[3,2,9.09]],playerZ=obstacle.playerZ??0,side=obstacle.playerX??0;
 course.pose={x:side,y:playerZ,heading:0};course.heightAt=()=>0;
 // Prime native point cache for the chosen flat sample instead of clock/geography boot noise.
 course._pointsPose=course.pose;course._points=new Map([['0:0',[side,playerZ,0,0,0,10000]]]);
 const o={kind,x:0,z:4.0,y:obstacle.y??0,r:3,heading,scale:obstacle.scale??1,bounds:shape,...obstacle};course._contactCache={x:side,y:playerZ,objects:kind==='traffic'?[]:[o]};
 const tr=q.Traffic.active(w);tr.contacts=()=>kind==='traffic'?[{kind,id:123,vehicleKind:'bmw',x:0,z:3.4,y:0,length:4.67,width:1.88,r:.94,heading:0,trafficHeading:0,speed:0}]:[];tr.impact=()=>{};
 if(kind==='traffic')tr.cars=()=>[];
 q.RallyWorld.contact(c,1/120);return {hit:c.impactSerial||0,vel:c.vel,d:c.d,lat:c.lat,model:model.dims};
}
for(const air of [0,1.79,1.81,3,8.95,9.3,12]){
 const b=worldCase(B,'ferrari','house',air),c=worldCase(S,'ferrari','house',air);if(air<=8.95)A(c.hit>0,'house at '+air);else A.equal(c.hit,0,'cleared roof');
 proof.collisions.push({kind:'9.09m house',air,before:b.hit,after:c.hit});
}
for(const air of [.78,.91]){const c=worldCase(S,'ferrari','guardrail',air,{bounds:[[-3,-2,0],[3,2,.84]]});A.equal(c.hit>0,air<.84);proof.collisions.push({kind:'.84m rail',air,after:c.hit});}
// A real overhead solid must not impede the road below it.
A(!worldCase(S,'bmw','prop-solid',0,{bounds:[[-3,-2,4],[3,2,5]]}).hit);
A(worldCase(S,'bmw','prop-solid',3.2,{bounds:[[-3,-2,4],[3,2,5]]}).hit);
// Width late-side contact test from a point before the barrier: narrower model fits.
const sf=worldCase(S,'ferrari','house',0,{bounds:[[-2,-2,0],[2,2,9]],playerX:3.03,playerZ:2.4});
const sb=worldCase(S,'bmw','house',0,{bounds:[[-2,-2,0],[2,2,9]],playerX:3.03,playerZ:2.4});
A(Math.abs(sf.lat)>.05&&Math.abs(sb.lat)<1e-6,'per-car half width');
function sprint(skipAt){const ctx=box(S,'works','&mode=world&event=greenvale'),q=ctx.q,w=q.RallyWorld.get(),points=w.edges[310].points,car={c:{world:w},_wallStepV85:1/120,_droppedFrameV85:0};q.Greenvale.reset();
 for(const [i,d] of [205,390,570,755,940,1090,1245,1410,1580,1745].entries()){const at=points.findIndex(p=>p.distance>=d),a=points[at-1],b=points[at],u=(d-a.distance)/(b.distance-a.distance),ux=b.x-a.x,uz=b.z-a.z,len=Math.hypot(ux,uz),x=a.x+u*ux,z=a.z+u*uz;
 car._wallStepV85=i===skipAt?.5:1/120;car._droppedFrameV85=i===skipAt?.25:0;
 q.Greenvale.tick(car,{x:x-ux/len,y:z-uz/len},x+ux/len,z+uz/len,1/120);}
 return q.Greenvale.state;}
const good=sprint(-1),bad=sprint(4);A(good.next===10&&good.record);A(bad.next===10&&!bad.record&&bad.elapsed>good.elapsed+.4);proof.sprint=[good,bad];
console.log(JSON.stringify(proof,null,2));
