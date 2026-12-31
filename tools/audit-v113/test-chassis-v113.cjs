'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),A=require('node:assert/strict'),crypto=require('node:crypto'),{performance}=require('node:perf_hooks');
const [candidate,baseline,assets]=process.argv.slice(2),src=fs.readFileSync(candidate,'utf8'),old=fs.readFileSync(baseline,'utf8'),base=JSON.parse(fs.readFileSync(path.join(assets,'course.json'))),ids=['works','a3','gr','i20','bmw','ferrari'];
const dt=1/120,R=n=>+n.toFixed(5),rad=180/Math.PI;
const out={hash:crypto.createHash('sha256').update(src).digest('hex'),profiles:[],uniform:[],sliders:[],split:[],local:[],perf:[],note:'Actual JavaScript solver and packed terrain geography. Synthetic flat fixture for controlled comparison. No GPU or actual physical-car tests.'};
const boot=(str,id='works')=>{const ctx={console,TextDecoder,URLSearchParams,URL,location:{search:'?mode=world&car='+id},performance,matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1};const at=str.indexOf(';function Es(r,e,t)');vm.runInNewContext(str.slice(0,at)+';globalThis.q={Sn,RallyStage,RallyWorld,ie,Mt,RallyDamagePrototype,rallySkidStep,Chassis:typeof RallyChassisV90==="undefined"?null:RallyChassisV90};})();',ctx);return ctx.q};
const q=boot(src),b=boot(old),w=q.RallyWorld.get();
const road=Array.from({length:3500},(_,i)=>[0,i-50,0,0,0,30]);
function select(kit,id){kit.RallyStage.activateVehicle(kit.RallyStage.describeVehicle(id))}
function flat(grip=.99,kind='ger'){return {...base,stage:{id:'v90-uniform',world:true,typ:kind,worldMaterial:{grip,rough:kind==='ger'?.06:.24,typ:kind}},road,length:3000,solid:[]}}
function start(kit,c,kmh=100){const v=new kit.Sn(c);v.reset(false);Object.assign(v,{d:130,lat:0,yaw:0,gear:3,vel:kmh/3.6});v.rev=kit.Mt(v.vel,v.gear);return v}
function stop(kit,id,grip,assist){select(kit,id);const v=start(kit,flat(grip,grip>.9?'ger':'swe')),s=v.d;for(let i=0;i<1000;i++){v.tick(dt,{brake:1,auto:false,brakeAssist:assist});if(v.vel<.15)return {m:v.d-s,t:(i+1)*dt,yaw:v.yaw,damage:v.hits}}throw new Error('stop did not finish')}
function turn(kit,id,grip,turn,level,balance,brake=.13){select(kit,id);const v=start(kit,flat(grip));for(let i=0;i<120;i++)v.tick(dt,{brake,turn,auto:true,steeringSensitivity:level,handlingBalance:balance});return {yaw:v.yaw*rad,rate:v.slip*rad,speed:v.vel*3.6,side:v.side,grip:v._wheelMaterialV90?.average,split:v.skid?.splitMomentV90}}
for(const id of ids){select(q,id);const spec=q.RallyStage.sedan,p=q.Chassis.profile();
 A.equal(p.wb,2*spec.half);A(Math.abs(p.af+p.ar-p.wb)<1e-10&&Math.abs(p.ar/p.wb-p.front)<1e-10);out.profiles.push(p);
 const row={id,braking:[],steering:[]};
 for(const grip of [.99,.47])for(const assist of [true,false]){
  const original=stop(b,id,grip,assist),test=stop(q,id,grip,assist);A(Math.abs(test.yaw)<1e-8,id+' uniform no yaw');A(test.m<original.m*1.12&&test.m>original.m*.84,id+' braking envelope '+original.m+' → '+test.m);
  row.braking.push({grip,assist,old:R(original.m),new:R(test.m),percent:R((test.m/original.m-1)*100)});
 }
 for(const grip of [.99,.47]){
  const left=turn(q,id,grip,-.5,0,0),right=turn(q,id,grip,.5,0,0),before=turn(b,id,grip,.5,0,0);
  A(Math.abs(left.yaw+right.yaw)<1e-7,id+' uniform steering symmetry');A(right.yaw>0&&right.rate>0);A(Number.isFinite(right.split));A(Math.abs(right.yaw/before.yaw-1)<.27,id+' steering envelope '+before.yaw+'→'+right.yaw);
  row.steering.push({grip,old:R(before.yaw),new:R(right.yaw),mirror:R(left.yaw)});
 }
 const low=turn(q,id,.99,.45,-2,0),normal=turn(q,id,.99,.45,0,0),high=turn(q,id,.99,.45,2,0);A(low.yaw<normal.yaw&&normal.yaw<high.yaw,id+' steering slider');
 const under=turn(q,id,.99,.50,0,-2),over=turn(q,id,.99,.50,0,2);A(over.yaw>under.yaw,id+' balance slider');out.sliders.push({id,low:R(low.yaw),normal:R(normal.yaw),high:R(high.yaw),under:R(under.yaw),over:R(over.yaw)});
 out.uniform.push(row);
}
out.handbrake=[];
for(const id of ids){
 function lever(kit){select(kit,id);const v=start(kit,flat(.77,'fin'),75);v.gear=3;let lock=0,frontLock=0;for(let i=0;i<60;i++){v.tick(dt,{slide:1,turn:.6,auto:false});lock=Math.max(lock,v.rearLock);if(v.skid)frontLock=Math.max(frontLock,1-Math.abs(v.skid.frontWheel)/Math.max(.01,Math.abs(v.skid.frontContact)));}
  const during={speed:v.vel*3.6,yaw:v.yaw*rad,beta:Math.atan2(v.side,v.vel)*rad,rearLock:lock,frontLock};
  for(let i=0;i<180;i++)v.tick(dt,{slide:0,turn:i<55?-Math.min(.6,Math.abs(v.side*.13)):0,gas:.55,auto:false});
  return {during,end:{yaw:v.yaw*rad,beta:Math.atan2(v.side,v.vel)*rad,speed:v.vel*3.6,lock:v.rearLock,hits:v.hits}};
 }
 const original=lever(b),candidate=lever(q);A(candidate.during.rearLock>.99&&candidate.during.frontLock<.15&&candidate.during.yaw>4&&candidate.during.speed>45,id+' rear-only lever');A(Math.abs(candidate.end.beta)<.1&&candidate.end.lock<.01&&candidate.end.speed>60&&candidate.end.hits===0,id+' drift catch');A(Math.abs(candidate.during.speed/original.during.speed-1)<.05,id+' lever speed envelope');out.handbrake.push({id,original,candidate});
}
select(q,'works');
function site(x,z,heading,material=null){
 const c=q.RallyWorld.createCourse(),v=new q.Sn(c);v.reset(false);c.pose={x,y:z,heading};v._wheelMaterialV90=null;
 q.RallyWorld.updateMaterial(v);if(material){c.stage.worldMaterial=material}
 return v;
}
const x=1114.78,z=-6338.6614,heading=1.4428;
for(const sign of [1,-1]){
 const h=heading+(sign===-1?Math.PI:0),v=site(x,z,h),m=v.c.stage.worldMaterial,l=q.ie(v.c,0),s=q.Chassis.sample(v,l,m);
 const exact=[...s.grip].map((g,i)=>{const a=w.sample(s.x[i],s.z[i]);return a.grip*m.grip/v.c.sample.grip});
 for(let i=0;i<4;i++)A(Math.abs(exact[i]-s.grip[i])<1e-6,'real four material samples '+i);
 v.vel=100/3.6;v.skid={wheel:v.vel,frontWheel:v.vel,accel:0,settle:0};v.steer=0;let dyaw=0;
 for(let k=0;k<36;k++)dyaw+=q.rallySkidStep(v,dt,v.vel,{steer:0,drive:0,pedal:1,pressure:0,grip:s.average*q.RallyStage.sedan.adhesion,rough:0,grade:0,resist:0,assist:true,wheels:s});
 A(Math.abs(dyaw)>1e-4,'visible split-grip moment');A.equal(Math.sign(dyaw),Math.sign((s.grip[1]+s.grip[3])-(s.grip[0]+s.grip[2])));
 const forces=[...v.skid.wheelForcesV90];A(Math.abs(forces[0]+forces[1]-v.skid.frontForce)<1e-9);A(Math.abs(forces[2]+forces[3]-v.skid.rearForce)<1e-9);const lat=[...v.skid.wheelLateralV90],loads=[...v.skid.wheelLoadsV90],caps=[...v.skid.wheelCapsV90];
 A(Math.abs(loads.reduce((a,b)=>a+b)-1)<1e-9);for(let i=0;i<4;i++)A(Math.hypot(forces[i],lat[i])<=caps[i]+1e-6,'per-contact friction ellipse');
 A(Math.abs(lat[0]+lat[1]-v.skid.frontLateral)<1e-9&&Math.abs(lat[2]+lat[3]-v.skid.rearLateral)<1e-9);
 const row={sign,grips:[...s.grip],frontRatio:s.frontRatio,rearRatio:s.rearRatio,dyaw:R(dyaw*rad),moment:R(v.skid.splitMomentV90),force:forces,lateral:lat,loads,caps,pavement:s.pavement};out.split.push(row);
}
A(out.split[0].dyaw*out.split[1].dyaw<0,'mirrored actual ground produces opposite yaw');
// Actual chassis ticks with material samples refreshed from the real world,
// not just frozen contact-patch force math. Keep the two directions and both
// brake-assist modes separate; no steering or collision impulse is supplied.
out.liveSplit=[];
for(const assist of [true,false])for(const direction of [1,-1]){
 const h=heading+(direction===-1?Math.PI:0),v=site(x,z,h);v.vel=80/3.6;v.gear=3;v.rev=q.Mt(v.vel,v.gear);
 const start=v.c.pose.heading;
 for(let k=0;k<36;k++)v.tick(dt,{brake:1,auto:false,brakeAssist:assist,turn:0});
 const delta=Math.atan2(Math.sin(v.c.pose.heading-start),Math.cos(v.c.pose.heading-start))*rad;
 A(Math.sign(delta)===-direction&&Math.abs(delta)>.05,'live split-grip chassis direction '+delta);A.equal(v.hits,0);
 out.liveSplit.push({assist,direction,initialKmh:80,endKmh:R(v.vel*3.6),headingDelta:R(delta),sampleRefreshes:v._wheelMaterialV90.refreshes,clock:v.clock});
}
// Check the pure-road shortcut and normal blended path against full
// WorldGeography.sample at 160 four-wheel positions across real road cores,
// shoulders, snow/tarmac transition and junction disks. Force refresh;
// exact query parity is distinct from the bounded position cache.
out.queryParity={checks:0,maxGripDifference:0,maxPavementDifference:0};
for(let n=0;n<160;n++){
 const edge=w.edges[(17+n*137)%w.edges.length],i=Math.max(0,Math.min(edge.points.length-2,Math.floor((n%4===0?.025:n%4===1?.5:n%4===2?.96:.63)*(edge.points.length-1)))),a=edge.points[i],b=edge.points[i+1],h=Math.atan2(b.x-a.x,b.z-a.z),side=(n%5-2)*edge.width*.23;
 const v=site(a.x+Math.cos(h)*side,a.z-Math.sin(h)*side,h),m=v.c.stage.worldMaterial,p=q.Chassis.sample(v,q.ie(v.c,0),m);
 for(let k=0;k<4;k++){const a=w.sample(p.x[k],p.z[k]),expected=a.grip*m.grip/v.c.sample.grip,pave=a.surfaceWeights.tarmac||0;
  out.queryParity.checks++;out.queryParity.maxGripDifference=Math.max(out.queryParity.maxGripDifference,Math.abs(expected-p.grip[k]));out.queryParity.maxPavementDifference=Math.max(out.queryParity.maxPavementDifference,Math.abs(pave-p.paved[k]));
 }
}
// Additional far terrain, actual inside/outside lake shores and offroad
// climate blends validate the exact no-road shortcut and shoreline guard.
{
 const v=site(0,0,0);function check(x,z,h){v.c.pose={x,y:z,heading:h};v._wheelMaterialV90=null;q.RallyWorld.updateMaterial(v);const m=v.c.stage.worldMaterial,p=q.Chassis.sample(v,q.ie(v.c,0),m);
  for(let k=0;k<4;k++){const a=w.sample(p.x[k],p.z[k]),expected=a.grip*m.grip/v.c.sample.grip,pave=a.surfaceWeights.tarmac||0;
   out.queryParity.checks++;out.queryParity.maxGripDifference=Math.max(out.queryParity.maxGripDifference,Math.abs(expected-p.grip[k]));out.queryParity.maxPavementDifference=Math.max(out.queryParity.maxPavementDifference,Math.abs(pave-p.paved[k]));}
 }
 for(let k=0;k<160;k++)check(-15500+31000*((k*.61803398875)%1),-8500+17000*((k*.41421356237)%1),k*.31);
 for(const lake of w.lakes)for(let k=0;k<4;k++){const b=lake.shoreline[Math.floor(k*lake.shoreline.length/4)];for(const off of [-3,-.25,.25,3,18])check(b.x+b.nx*off,b.z+b.nz*off,k*Math.PI/2+.63);}
}
A(out.queryParity.maxGripDifference<1e-8&&out.queryParity.maxPavementDifference<1e-8,'material shortcut canonical parity');
// Actual WRC gravel-to-asphalt and snow/ice transitions: each axle reads
// the station its physical wheels are at, not the body-centre station.
const zip=require('node:zlib');out.stageFootprints=[];
for(const [id,d] of [['fafe',738],['vargasen',402],['turini-entrevaux',127]]){
 const st=q.RallyStage.find(id),b=zip.gunzipSync(fs.readFileSync(path.join(assets,'stage-tour',st.pack))),a=q.RallyStage.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),st);q.RallyStage.prepareBackdrop(a);const c=a['course.json'],v=new q.Sn(c);v.reset(false);v.d=d;const road=q.ie(c,d),m=q.RallyStage.surface(c.stage,d),p=q.Chassis.sample(v,road,m);
 const front=(p.grip[0]+p.grip[1])/2,rear=(p.grip[2]+p.grip[3])/2;A(Math.abs(front-rear)>.005,id+' distinct longitudinal patch');
 v._wheelMaterialV90=null;v.lat=road[5]-.25;const sh=q.Chassis.sample(v,road,m);A(Math.abs(sh.grip[0]-sh.grip[1])>.005,id+' shoulder straddle');out.stageFootprints.push({id,d,front,rear,shoulder:[...sh.grip],roadWeights:[...sh.roadWeight]});
}
// A real full-width dry tarmac and snow region: local bias follows sampled
// material, not Open World's historical Finland metadata.
for(const kind of ['tarmac','snow','gravel']){
 const edge=w.edges.find(e=>e.surface===kind&&e.length>120&&e.width>4),p=edge.points[Math.floor(edge.points.length/2)],v=site(p.x,p.z,Math.atan2(edge.points[1].x-edge.points[0].x,edge.points[1].z-edge.points[0].z)),s=q.Chassis.sample(v,q.ie(v.c,0),v.c.stage.worldMaterial);
 v.vel=20;v.skid={wheel:20,frontWheel:20,accel:0,settle:0};q.rallySkidStep(v,dt,v.vel,{steer:0,drive:0,pedal:1,pressure:0,grip:s.average,rough:0,grade:0,resist:0,assist:false,wheels:s});
 out.local.push({kind,pavement:R(s.pavement),bias:R(v.skid.configuredBrakeBiasV90),cg:R(v.skid.cgHeightV90),tag:v.c.stage.typ});if(kind==='tarmac')A(s.pavement>.9&&v.skid.configuredBrakeBiasV90>.668);
 else A(s.pavement<.1&&v.skid.configuredBrakeBiasV90<.652)
}
// Measure actual moving player footprint query with same current centre
// sample the world tick already has. Timed region excludes the existing
// centre sample/terrain work and reports new sampler CPU only. Track core,
// shoulders and terrain separately, plus worst-case detached stress above.
for(const kind of ['tarmac','snow','gravel']){
 const edge=w.edges.find(e=>e.surface===kind&&e.length>500&&e.width>4)||w.edges.find(e=>e.surface===kind&&e.length>120),i=Math.floor(edge.points.length*.4),p=edge.points[i],next=edge.points[i+1],h=Math.atan2(next.x-p.x,next.z-p.z),v=site(p.x,p.z,h);
 const cases=['core','shoulder','offroad'];
 for(const cse of cases){const values=[];v._wheelMaterialV90=null;const startD=edge.points[i].distance;
 for(let k=0;k<1400;k++){v.t+=dt;
  const station=Math.min(edge.length-1,startD+k*.24),at=edge.points.findIndex(p=>p.distance>=station),a=edge.points[Math.max(0,at-1)],b=edge.points[Math.max(1,at)],f=Math.max(0,Math.min(1,(station-a.distance)/Math.max(.0001,b.distance-a.distance))),heading=Math.atan2(b.x-a.x,b.z-a.z),off=cse==='core'?0:cse==='shoulder'?edge.width*.5-.25:edge.width*.5+14;
  v.c.pose={x:a.x+(b.x-a.x)*f+Math.cos(heading)*off,y:a.z+(b.z-a.z)*f-Math.sin(heading)*off,heading};q.RallyWorld.updateMaterial(v);const road=q.ie(v.c,0),m=v.c.stage.worldMaterial,t=performance.now();q.Chassis.sample(v,road,m);if(k>=100)values.push(performance.now()-t)}
 values.sort((a,b)=>a-b);out.perf.push({kind,cse,p50:R(values[Math.floor(values.length*.5)]),p95:R(values[Math.floor(values.length*.95)]),p99:R(values[Math.floor(values.length*.99)]),samples:values.length,refreshes:v._wheelMaterialV90.refreshes});}
}
console.log(JSON.stringify(out,null,2))
