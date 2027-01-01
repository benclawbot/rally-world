/* V118 production steering/braking regression. Real player tick and axle
   solver, real stage material profiles and road assets; flat road isolates
   tire response so walls, altitude and camera do not fake a gain. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {course,car}=require('../test_handbrake_rotation.cjs');
const baseline=fs.readFileSync('dist/rally-5df07c16e8b69a63.js','utf8'),current=fs.readFileSync(process.env.RALLY_TEST_SOURCE||'dist/rally.js','utf8');
const profiles=[['wet','fir-pass',100],['gravel','ouninpohja',100],['Fafe','fafe',1500],['Sardinia','monte-lerno',100],['asphalt','turini-entrevaux',217],['snow','vargasen',150],['concrete','panzerplatte',220],['Welsh gravel','sweet-lamb',525],['ice','turini-entrevaux',737]];
const ids=['works','a3','gr','i20','bmw','ferrari','supra'],round=x=>Number(x.toFixed(3)),mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
function boot(src,id){const c={TextDecoder,URLSearchParams,location:{search:'?mode=world&car='+id},console};vm.runInNewContext(src.slice(0,src.indexOf(';function Es(r,e,t)'))+';globalThis.qa={Sn,ie,RallyStage};})();',c);c.qa.cache=new Map;assert.equal(c.qa.RallyStage.sedan.id,id);return c.qa;}
let forceChecks=0,straightChecks=0,leverChecks=0,mirrorChecks=0,sliderChecks=0,dtChecks=0,directChecks=0,sprintChecks=0;
function budgets(g){
 const s=g.skid;if(!s?.frontCapacity)return;
 assert(Math.hypot(s.frontForce/s.longGripScale,s.frontLateral)<=s.frontCapacity+1e-7);
 assert(Math.hypot(s.rearForce/s.longGripScale,s.rearLateral)<=s.rearCapacity+1e-7);
 assert(Math.abs(s.wheelLoadsV90.reduce((a,b)=>a+b,0)-1)<1e-7);
 for(let i=0;i<4;i++)assert(Math.hypot(s.wheelForcesV90[i]/s.longGripScale,s.wheelLateralV90[i])<=s.wheelCapsV90[i]+1e-7);
 forceChecks++;
}
function maneuver(q,stage,d,{kph=95,pedal=1,steer=1,assist=true,trail=false,hz=120,balance=0,sense=0,seconds=.9,slide=0,drive=0,record=false}={}){
 let g=car(q,course(q,stage,true),d,kph);g.gear=kph>=125?5:kph>95?4:3;
 let early=0,earlyRack=0,avgFy=0,beta=0,maxSlip=0,distance=0,maxRearLock=0,prev=kph/3.6,trace=[],lock=0;
 for(let i=0;i<Math.round(seconds*hz);i++){
  const brake=trail?pedal*Math.max(.05,1-i/(seconds*hz)):pedal,gas=drive;
  g.tick(1/hz,{turn:steer,brake,gas,slide,auto:false,brakeAssist:assist,handlingBalance:balance,steeringSensitivity:sense});
  const speed=Math.hypot(g.vel,g.side);if(!gas&&prev>4)assert(speed<=prev+1e-6,'flat braking gained momentum');distance+=(speed+prev)*.5/hz;prev=speed;const s=g.skid;
  assert(Number.isFinite(g.vel+g.side+g.slip+g.yaw+g.roadWheelAngle));assert.equal(g.hits,0);
  if(i===Math.floor(.2*hz)-1){early=g.yaw*180/Math.PI;earlyRack=g.roadWheelAngle*180/Math.PI}
  if(speed>4){beta=Math.max(beta,Math.abs(Math.atan2(g.side,g.vel))*180/Math.PI);maxRearLock=Math.max(maxRearLock,g.rearLock);if(s){const slip=Math.abs(s.frontContact-s.frontWheel)/Math.max(3.8,Math.abs(s.frontContact));maxSlip=Math.max(maxSlip,slip);lock+=slip>.9;avgFy+=Math.abs(s.frontLateral);}}
  budgets(g);
  if(record)trace.push([g.vel,g.side,g.slip,g.yaw,g.d,g.lat,g.rev,g.gear,g.steer,g.roadWheelAngle,g.rearLock,g.skid?.wheel,g.skid?.frontWheel,g.skid?.frontBrakeTorque,g.skid?.rearBrakeTorque]);
 }
 return {yaw:g.yaw*180/Math.PI,early,earlyRack,beta,maxSlip,exit:prev*3.6,distance,avgFy:avgFy/(seconds*hz),maxRearLock,rate:g.slip*180/Math.PI,lock,trace};
}
function stop(q,stage,d,brake,assist,hz=120){
 const g=car(q,course(q,stage,true),d,100);g.gear=4;let frames=[],distance=0,i=0;
 for(;i<20*hz&&Math.hypot(g.vel,g.side)>.28;i++){
  const before=Math.hypot(g.vel,g.side);g.tick(1/hz,{brake,turn:0,auto:false,brakeAssist:assist});
  const speed=Math.hypot(g.vel,g.side);distance+=(before+speed)*.5/hz;
  assert.equal(g.yaw,0);assert.equal(g.side,0);assert(speed<=before+1e-7);budgets(g);frames.push([g.vel,g.d,g.gear,g.skid?.frontWheel,g.skid?.wheel,g.skid?.frontBrakeTorque,g.skid?.rearBrakeTorque]);
 }
 assert(i<20*hz);return {distance,frames};
}
function sprint(q,stage,d,seconds=28){
 const g=car(q,course(q,stage,true),d,0);g.gear=1;
 const a=[];for(let i=0;i<seconds*120;i++){g.tick(1/120,{gas:1,turn:0,auto:true});if(i%12===0)a.push([g.vel,g.d,g.gear,g.rev,g.frontSpin,g.rearSpin]);}
 return a;
}
const rows=[],curves=[],direct=[];const sprintRows=[];
for(const id of ids){
 const a=boot(baseline,id),b=boot(current,id);
 for(const [surface,stage,d] of profiles){
  // Same fixed-step commands on every surface and all 7 car setups.
  for(const kph of [70,95,125])for(const pedal of [.45,.75,1]){
   const steer=kph===70?.65:1,cmd={kph,pedal,steer};
   const old=maneuver(a,stage,d,cmd),now=maneuver(b,stage,d,cmd);
   assert(now.lock===0&&now.maxSlip<.38&&now.beta<10,id+' '+surface+' lock/sliding '+JSON.stringify(now));
   rows.push({id,surface,stage,kph,pedal,steer,trail:false,old,now});
  }
  for(const kph of [70,95,125]){
   const cmd={kph,pedal:1,steer:.75,trail:true},old=maneuver(a,stage,d,cmd),now=maneuver(b,stage,d,cmd);
   assert(now.lock===0&&now.maxSlip<.38&&now.beta<10);
   rows.push({id,surface,stage,kph,pedal:1,steer:.75,trail:true,old,now});
  }
  // Pure straight stopping and throttle remain bit-for-bit identical.
  for(const pedal of [.55,1])for(const assist of [true,false]){
   assert.deepEqual(stop(b,stage,d,pedal,assist),stop(a,stage,d,pedal,assist),id+' '+surface+' straight braking changed');straightChecks++;
  }
  // Mirror the actual trajectory under service braking.
  const cmd={kph:95,pedal:.85,steer:1},left=maneuver(b,stage,d,{...cmd,steer:-1}),right=maneuver(b,stage,d,cmd);
  assert(Math.abs(left.yaw+right.yaw)<1e-7&&Math.abs(left.exit-right.exit)<1e-7&&Math.abs(left.beta-right.beta)<1e-7);mirrorChecks++;
  // The actual lever path is outside this adjustment.
  const lever={kph:65,pedal:0,steer:.65,slide:1,seconds:.55,record:true};
  assert.deepEqual(maneuver(b,stage,d,lever),maneuver(a,stage,d,lever),id+' '+surface+' hydraulic lever changed');leverChecks++;
  const manual=maneuver(b,stage,d,{kph:100,pedal:1,steer:.8,assist:false,record:true}),manualOld=maneuver(a,stage,d,{kph:100,pedal:1,steer:.8,assist:false,record:true});
  assert.deepEqual(manual,manualOld,id+' '+surface+' direct-pressure deliberate lock changed');direct.push({id,surface,manualOld,manual});directChecks++;
  const values=[-2,-1,0,1,2],level=values.map(sense=>maneuver(b,stage,d,{kph:85,pedal:.7,steer:.60,sense}));
  const handling=values.map(balance=>maneuver(b,stage,d,{kph:85,pedal:.7,steer:.60,balance}));
  assert(level.every((x,i)=>!i||x.earlyRack>level[i-1].earlyRack&&x.yaw>level[i-1].yaw),'sensitivity order '+id+' '+surface);
  assert(handling.every((x,i)=>!i||x.yaw>handling[i-1].yaw),'handling order '+id+' '+surface);sliderChecks+=2;
  curves.push({id,surface,sensitivity:level.map(x=>round(x.yaw)),balance:handling.map(x=>round(x.yaw))});
  for(const hz of [30,60]){const other=maneuver(b,stage,d,{...cmd,hz});assert(Math.abs(other.yaw-right.yaw)<2.7&&Math.abs(other.exit-right.exit)<1.5);dtChecks++;}
 }
 for(const [name,stage,d] of [profiles[1],profiles[4],profiles[5]]){
  const x=sprint(a,stage,d),y=sprint(b,stage,d);assert.deepEqual(x,y,id+' '+name+' drivetrain changes');sprintChecks++;
  sprintRows.push({id,surface:name,finalKmh:round(y.at(-1)[0]*3.6)});
 }
 console.error(id,'done');
}
const groups=[];
for(const pedal of [.45,.75,1])for(const trail of [false,true]){
 const r=rows.filter(x=>x.pedal===pedal&&x.trail===trail);if(!r.length)continue;
 const summary={pedal,trail,count:r.length,yawBefore:round(mean(r.map(x=>x.old.yaw))),yawAfter:round(mean(r.map(x=>x.now.yaw))),earlyBefore:round(mean(r.map(x=>x.old.early))),earlyAfter:round(mean(r.map(x=>x.now.early))),speedBefore:round(mean(r.map(x=>x.old.exit))),speedAfter:round(mean(r.map(x=>x.now.exit))),frontSlipMax:round(Math.max(...r.map(x=>x.now.maxSlip))),maxBeta:round(Math.max(...r.map(x=>x.now.beta))),regression:r.filter(x=>x.now.yaw<x.old.yaw*.999).length};
 assert(summary.yawAfter>summary.yawBefore*1.10&&summary.earlyAfter>summary.earlyBefore*1.12);assert(summary.speedAfter-summary.speedBefore<4.5);assert(summary.regression===0,JSON.stringify(summary));groups.push(summary);
}
const report={sourceSHA:crypto.createHash('sha256').update(current).digest('hex'),cases:rows.length,forceChecks,straightChecks,leverChecks,mirrorChecks,sliderChecks,dtChecks,directChecks,sprintChecks,groups,sprintRows,curves,rows};
console.log(JSON.stringify(report,null,2));console.error('PASS all brake/turn, trail braking, tire budget, straight stop, acceleration, lever, sliders and timestep checks.');
