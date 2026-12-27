/* V87 regional head-to-head. One actual car using the production traffic
 * mesh/contact pipeline. A deterministic, bounded vehicle controller with an
 * authored road line. Skill changes throttle/braking/lateral precision only.
 * Never reads player race progress, position rank, best time or lead to set pace.
 */
globalThis.RallyTrialRival=(()=>{
"use strict";
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),angle=a=>Math.atan2(Math.sin(a),Math.cos(a));
const lerp=(a,b,t)=>a+(b-a)*t,approach=(v,t,d)=>v+clamp(t-v,-d,d);
const LEVELS=Object.freeze({
 rookie:{label:"Rookie",throttle:.67,turn:.40,brake:.52,reaction:.65,line:.32},
 club:{label:"Club",throttle:.78,turn:.52,brake:.64,reaction:.48,line:.23},
 sport:{label:"Sport",throttle:.88,turn:.64,brake:.75,reaction:.34,line:.15},
 pro:{label:"Pro",throttle:.96,turn:.76,brake:.85,reaction:.22,line:.08},
 elite:{label:"Elite",throttle:1,turn:.84,brake:.92,reaction:.12,line:.025}
});
const IDS=Object.keys(LEVELS);
let run=null,closed=null;
const EMPTY=Object.freeze([]);
function vehicle(kind){
 const d=RallyDamagePrototype.profiles[kind].dims;
 return {kind,name:kind==="ferrari"?"LaFerrari":"BMW M4",length:d[1]+d[2],width:d[0]*2,
  launch:kind==="ferrari"?10.4:7.75,power:kind==="ferrari"?370:175,
  aero:kind==="ferrari"?.0003907:.000302,max:kind==="ferrari"?350/3.6:250/3.6,
  radius:kind==="ferrari"?.345:.337,wheelbase:kind==="ferrari"?2.65:2.81};
}
function at(e,s){
 s=clamp(s,0,e.length);let lo=0,hi=e.points.length-1;
 while(hi-lo>1){let i=lo+hi>>1;if(e.points[i].distance<=s)lo=i;else hi=i}
 const a=e.points[lo],b=e.points[hi],t=(s-a.distance)/Math.max(.00001,b.distance-a.distance);
 return {x:lerp(a.x,b.x,t),z:lerp(a.z,b.z,t),y:lerp(a.y,b.y,t)};
}
function track(q,m,lane=0){
 const e=q.edge,d=q.trial.from+q.dir*m,p=at(e,d);
 const a=at(e,d-2.7*q.dir),b=at(e,d+2.7*q.dir);
 const h=Math.atan2(b.x-a.x,b.z-a.z);
 return {x:p.x+lane*Math.cos(h),z:p.z-lane*Math.sin(h),y:p.y,h,pitch:Math.atan2(b.y-a.y,Math.max(.1,Math.hypot(b.x-a.x,b.z-a.z)))};
}
function project(q,x,z,initial){
 const from=q.trial.from,dir=q.dir;

 // Use only the admitted race edge. A crossing must not jump progress to
 // an unrelated edge or shortcut a bend. Search a forward/backward window.
 let best=q.m??0,d2=Infinity,bestSide=0;
 const e=q.edge,t=q.dir*(q.m??0)+from;
 let lo=0,hi=e.points.length-1;
 const start=clamp(t-24,0,e.length),end=clamp(t+30,0,e.length);
 while(hi-lo>1){const i=lo+hi>>1;if(e.points[i].distance<=start)lo=i;else hi=i;}
 for(let i=lo+1;i<e.points.length&&e.points[i-1].distance<=end;i++){
   const a=e.points[i-1],b=e.points[i],dx=b.x-a.x,dz=b.z-a.z;
   const f=clamp(((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz||1),0,1),ax=a.x+f*dx,az=a.z+f*dz;
   const dd=(x-ax)**2+(z-az)**2;
   if(dd<d2){d2=dd;best=dir*(lerp(a.distance,b.distance,f)-from);bestSide=((x-ax)*dz-(z-az)*dx)*dir/Math.max(.0001,Math.hypot(dx,dz));}
 }
 return {m:best,distance:Math.sqrt(d2),side:bestSide};
}
function roadGrip(q,x,z,w){
 const s=q.world.sample(x,z),g=clamp(s.grip??.74,.22,1.14);
 return (s.grip??g)*(1-.21*(w?.wetness||0)-.31*(w?.snowCover||0))*(1-.19*(w?.extreme?.sandstorm?.local||0)-.10*(w?.extreme?.tornado?.local||0));
}
function makePlan(q){
 // Dry reference envelope sampled ahead, then adjusted for the same local
 // wet/snow grip used by player physics. Back-propagate braking energy.
 q.step=2;q.offset=-22;q.plan=new Float32Array(Math.ceil((q.trial.length+48-q.offset)/q.step)+1);
 q.grip=new Float32Array(q.plan.length);
 for(let i=0;i<q.plan.length;i++){
  const m=q.offset+i*q.step,a=track(q,m-5),p=track(q,m),b=track(q,m+5);
  const k=Math.abs(angle(b.h-a.h))/10;
  const g=clamp(q.world.sample(p.x,p.z).grip??.74,.25,1.1);q.grip[i]=g;
  // Reserve lateral force through tighter bends: pure-pursuit line correction
  // plus finite steering/longitudinal braking consumes the same grip circle.
  // All difficulty tiers retain strictly ordered grip utilization.
  const bendReserve=1-.12*clamp((k-.009)/.038,0,1);
  q.plan[i]=Math.min(q.spec.max, Math.sqrt(9.81*g*q.level.turn*bendReserve/Math.max(.00002,k)));
  // Progressive braking after the finish, not an instant frozen pose.
  if(m>q.trial.length+7)q.plan[i]=Math.min(q.plan[i],Math.sqrt(Math.max(0,2*5.0*(q.trial.length+42-m))));
 }
 for(let i=q.plan.length-2;i>=0;i--){
  const decel=9.81*q.grip[i]*q.level.brake;
  q.plan[i]=Math.min(q.plan[i],Math.sqrt(q.plan[i+1]**2+2*q.step*decel));
 }
}
function targetAt(q,m){
 const d=clamp((m-q.offset)/q.step,0,q.plan.length-1),i=Math.floor(d);
 return lerp(q.plan[i],q.plan[Math.min(q.plan.length-1,i+1)],d-i);
}
function start(car,trial,difficulty,grid){
 const key=Number.isInteger(difficulty)?IDS[clamp(difficulty,0,4)]:String(difficulty??"sport").toLowerCase();
 const difficultyKey=Object.hasOwn(LEVELS,key)?key:"sport",level=LEVELS[difficultyKey];
 const world=car?.c?.world,edge=world?.authoredEdge?.(trial?.edge)||world?.edges[trial?.edge],g=grid?.rival;
 if(!world||!edge||!g||!trial.gates?.length||![g.x,g.z,g.heading].every(Number.isFinite))throw Error("Invalid head-to-head grid");
 const spec=vehicle(RallyStage.sedan.id==="ferrari"?"ferrari":"bmw"),dir=Math.sign(trial.to-trial.from);
 const model={id:-87001,kind:spec.kind,tint:spec.kind==="ferrari"?[.12,.52,.86]:[.91,.54,.07],edge,dir,s:trial.from-dir*8,
  x:g.x,z:g.z,y:world.terrainHeight(g.x,g.z),heading:g.heading,pitch:0,speed:0,length:spec.length,width:spec.width,roll:0,turn:0,brake:true,vx:0,vz:0,omega:0};
 const q={world,player:car,trial,edge,dir,spec,level,difficulty:difficultyKey,model,elapsed:0,clock:0,m:-8,progress:0,next:0,finished:false,reason:null,
  policyTime:0,driveLane:-1.45,targetSpeed:0,damage:0,steer:0,obstacles:null,stall:0};
 const pr=project(q,g.x,g.z,false);q.m=pr.m; q.driveLane=pr.side; model.s=trial.from+dir*q.m;
 model.y=ground(q,g.x,g.z);model.pitch=track(q,q.m).pitch;
 makePlan(q);run=q;closed={world,player:car};return status();
}
function ground(q,x,z){return typeof globalThis.WorldRender?.driveHeight==="function"?globalThis.WorldRender.driveHeight(q.world,x,z):q.world.terrainHeight(x,z);}
function closeCourse(car){if(!car?.c?.world)throw Error("Invalid closed course");run=null;closed={world:car.c.world,player:car};}
function stop(car){const q=closed??run;if(!q)return;run=null;closed=null;const p=(car??q.player)?.c?.pose;if(p)RallyWorldTraffic.active(q.world).releaseTrial?.({x:p.x,z:p.y});}
function carsFor(w){return run?.world===w?[run.model]:closed?.world===w?EMPTY:null;}
function status(){const q=run;if(!q)return {active:false,finished:false,elapsed:null,progress:0,next:0};const n=q.model;
 return {active:true,finished:q.finished,elapsed:q.elapsed,progress:q.progress,next:q.next,reason:q.reason,name:q.spec.name,model:q.spec.kind,difficulty:q.difficulty,
  x:n.x,z:n.z,heading:n.heading,speed:n.speed,brake:n.brake,gateCount:q.trial.gates.length,collisions:q.damage};}
function gateCrossed(g,a,b){
 const dx=b.x-a.x,dz=b.z-a.z,v=dx*g.fx+dz*g.fz,behind=(a.x-g.x)*g.fx+(a.z-g.z)*g.fz;
 if(v<=1e-8||behind>0||behind+v<0)return null;
 const f=-behind/v,lat=(a.x+dx*f-g.x)*g.fz-(a.z+dz*f-g.z)*g.fx;
 return Math.abs(lat)<=g.width?f:null;
}
function collision(q,car,x,z,h,dx,dz,dh,dt){
 const n=q.model;if(!globalThis.RallyTrafficContact&&typeof RallyTrafficContact==="undefined")return null;
 const hitTest=RallyTrafficContact.sweep,rect=RallyTrafficContact.rect;
 const A=rect(x,z,h+dh*.5,n.width*.5,n.length*.5),margin=.035+Math.hypot(n.width,n.length)*.25*Math.abs(dh);
 let hit=null;const test=(B)=>{const a=hitTest(A,B,dx,dz,0,0,margin);if(a&&(!hit||a.t<hit.t))hit=a;};
 const cache=q.obstacles;if(!cache||Math.hypot(x-cache.x,z-cache.z)>3){
   q.obstacles={x,z,list:globalThis.WorldRender?.colliders(q.world,x,z,8)||[]};
 }
 for(const o of q.obstacles.list){if(Math.hypot(o.x-x,o.z-z)>(o.r??2)+4+Math.hypot(dx,dz))continue;
  if(o.bounds&&Number.isFinite(o.heading)){
   const a=o.bounds[0],b=o.bounds[1],s=o.scale??1,cs=Math.cos(o.heading),sn=Math.sin(o.heading);
   if(Number.isFinite(o.y)&&(o.y+a[2]*s>n.y+1.6||o.y+b[2]*s<n.y-.03))continue;
   const lx=(a[0]+b[0])*.5*s,lz=(a[1]+b[1])*.5*s;
   test(rect(o.x+cs*lx-sn*lz,o.z+sn*lx+cs*lz,-o.heading,(b[0]-a[0])*.5*s,(b[1]-a[1])*.5*s));
  }else if(o.r>.13)test(rect(o.x,o.z,0,o.r,o.r));
 }
 // The real player/traffic solver owns the player's collision impulse.
 // Avoid driving into the player's new pose in the second half of a step.
 const p=car.c.pose;if(p&&Math.hypot(x-p.x,z-p.y)<7){
  const d=RallyDamagePrototype.profiles[RallyStage.sedan.id].dims;
  test(rect(p.x,p.y,p.heading,d[0],d[1],d[2]));
 }
 return hit;
}
function tick(car,dt){
 const q=run;if(!q||q.world!==car?.c?.world||!(dt>0&&Number.isFinite(dt)))return null;
 dt=clamp(dt,0,.0334);const n=q.model,x=n.x,z=n.z,h=n.heading;let vx=n.vx||0,vz=n.vz||0,omega=n.omega||0;
 const wasFinished=q.finished,wallDt=car._wallStepV85??dt;q.clock+=dt;
 if(!q.finished)q.elapsed+=wallDt;
 const pr=project(q,x,z,false);q.m=pr.m;
 if(q.finished&&q.m>=q.trial.length+26&&n.speed<.45&&!n.impact){n.speed=n.vx=n.vz=n.omega=0;n.brake=true;return status();}
 const near=track(q,q.m);
 if(q.clock>=q.policyTime&&Number.isFinite(car.c.weather?.elapsed))q.weather=RallyWorldWeather.sample(car.c.weather.elapsed,{x,z,world:q.world});
 const weather=q.weather??car.c.weather,grip=clamp(roadGrip(q,x,z,weather),.16,1.1);
 if(q.clock>=q.policyTime){
  q.policyTime=q.clock+q.level.reaction;
  // Left/right passing decision uses only immediate occupied road space,
  // never race position or time deficits. All five skills use same policy.
  const p=car.c.pose,fx=Math.sin(near.h),fz=Math.cos(near.h),ahead=(p.x-x)*fx+(p.y-z)*fz,lateral=(p.x-near.x)*fz-(p.y-near.z)*fx;
  const width=q.edge.width*.5-q.spec.width*.5-.25,passing=Math.min(1.45,width);
  let desiredLane=-passing;
  if(ahead>-5&&ahead<Math.max(14,n.speed*1.9)&&Math.abs(lateral+passing)<2.05)desiredLane=passing;
  q.desiredLane=desiredLane;
  const look=q.m+n.speed*(.35+q.level.reaction*.25),i=clamp(Math.round((q.m-q.offset)/q.step),0,q.grip.length-1);
  const weatherRatio=clamp(grip/Math.max(.2,q.grip[i]),.25,1.07);
  // Precision includes road line quality and reaction distance. No magic
  // boost: max lateral/longitudinal force falls with local tyre grip.
  // Extra wet/ice corner reserve gives both braking and steering room on
  // exposed surfaces; the dry profile is bit-identical. This is a driver
  // risk budget, not changing tyre friction, power or using race rank.
  const caution=clamp(1-.27*(weather?.wetness||0)-.16*(weather?.snowCover||0),.57,1);
  let cap=Math.min(targetAt(q,q.m),targetAt(q,look))*Math.sqrt(weatherRatio)*caution;
  const roadMargin=q.edge.width*.5-q.spec.width*.5;
  if(Math.abs(pr.side)>roadMargin-.35)cap=Math.min(cap,Math.max(4,n.speed*.88));
  if(ahead>0&&ahead<Math.max(18,n.speed*1.7)&&Math.abs(lateral-pr.side)<1.9){
   const gap=ahead-(n.length*.5+2.8+2),leadSpeed=Math.max(0,car.vel||0);
   cap=Math.min(cap,leadSpeed+Math.sqrt(2*9.81*grip*q.level.brake*Math.max(0,gap)));
  }
  if(Math.abs(pr.side)>width+.1)cap=Math.min(cap,7);
  const headingError=Math.abs(angle(near.h-h));if(headingError>.60)cap=Math.min(cap,4.2);
  if(q.finished)cap=Math.min(cap,Math.sqrt(Math.max(0,2*4.8*(q.trial.length+32-q.m))));
  q.targetSpeed=cap;
 }
 q.driveLane=approach(q.driveLane,q.desiredLane??q.driveLane,dt*.85);
 const width=q.edge.width*.5-q.spec.width*.5-.23,noise=q.level.line*Math.sin(q.m*.063+.9)*Math.sin(q.m*.018+2.3);
 const lane=clamp(q.driveLane+noise,-width,width);
 const forward=vx*Math.sin(h)+vz*Math.cos(h),side=vx*Math.cos(h)-vz*Math.sin(h),v=Math.max(0,forward);
 const curve=Math.abs(angle(track(q,q.m+6).h-track(q,q.m-6).h))/12;
 const lookahead=clamp(3.5+v*.40,3.8,Math.min(18,3.8+1/Math.max(.06,3.1*curve)));
 const rp=track(q,q.m+lookahead,lane),lx=(rp.x-x)*Math.cos(h)-(rp.z-z)*Math.sin(h),D=(rp.x-x)**2+(rp.z-z)**2;
 const desiredSteer=clamp(Math.atan(q.spec.wheelbase*2*lx/Math.max(4,D)),-.60,.60);
 q.steer=approach(q.steer,desiredSteer,dt*(3.8-1.6*q.level.reaction));
 let accel=clamp((q.targetSpeed-v)*1.8,-q.level.brake*9.81*grip,
   Math.min(q.spec.launch,q.spec.power/Math.max(4,v),9.81*grip)*q.level.throttle);
 accel-=q.spec.aero*v*v+.13;accel-=near.pitch*9.81;
 if(q.finished&&q.m>q.trial.length+26)accel=Math.min(accel,-Math.min(3,1+v*1.2));
 // Friction circle: turning at speed reduces available longitudinal grip.
 const desiredYaw=Math.tan(q.steer)*v/q.spec.wheelbase,latLimit=grip*9.81,latNeed=Math.abs(desiredYaw*v);
 accel=clamp(accel,-Math.max(.25,latLimit*Math.sqrt(Math.max(0,1-Math.min(.985,latNeed/latLimit)**2))-.25),Math.max(.3,latLimit*Math.sqrt(Math.max(0,1-Math.min(.985,latNeed/latLimit)**2))-.25));
 let newV=Math.max(0,v+accel*dt),dh=clamp(desiredYaw,-latLimit/Math.max(2,newV),latLimit/Math.max(2,newV))*dt;
 let newSide=side*Math.exp(-dt*5.3*grip);
 let moveDt=dt;
 // A real player/traffic collision has already imparted linear and angular
 // momentum. Consume its remaining subframe, then rejoin via steering; no
 // teleport to a lane, no off-track progression, no hidden extra speed.
 if(n.impact){
  moveDt=Number.isFinite(n.impact.remaining)?clamp(n.impact.remaining,0,dt):dt;
  if(n.lastImpact&&n.lastImpact!==q.lastImpact){q.lastImpact=n.lastImpact;q.damage++;}
  n.impact=null;q.policyTime=q.clock+.16;q.targetSpeed=Math.min(q.targetSpeed,Math.max(2,v));
  newV=v;newSide=side;dh=omega*moveDt;
 }
 const mid=h+dh*.5;
 let dx=(newV*Math.sin(mid)+newSide*Math.cos(mid))*moveDt,dz=(newV*Math.cos(mid)-newSide*Math.sin(mid))*moveDt;
 const hit=collision(q,car,x,z,h,dx,dz,dh,moveDt);
 if(hit){
  const inward=dx*hit.nx+dz*hit.nz;
  if(inward<0||hit.depth>.02){const f=Math.max(0,hit.t-.002);dx*=f;dz*=f;dh*=f;
   if(hit.depth>.02){dx+=hit.nx*Math.min(.10,hit.depth);dz+=hit.nz*Math.min(.10,hit.depth);}
   newV*=f;newSide*=f;q.targetSpeed=Math.min(q.targetSpeed,2);q.policyTime=q.clock+.12;if(q.clock-(q.lastContact??-10)>.35){q.damage++;q.lastContact=q.clock;}
  }
 }
 n.x=x+dx;n.z=z+dz;n.heading=angle(h+dh);n.y=ground(q,n.x,n.z);n.vx=moveDt>1e-6?dx/moveDt:0;n.vz=moveDt>1e-6?dz/moveDt:0;n.omega=moveDt>1e-6?dh/moveDt:0;n.speed=Math.hypot(n.vx,n.vz);n.roll+=Math.hypot(dx,dz)/q.spec.radius;n.turn=approach(n.turn,q.steer,dt*2.9);n.brake=accel<-.8||!!hit;
 const now=project(q,n.x,n.z,false);q.m=now.m;n.s=q.trial.from+q.dir*q.m;
 n.pitch=approach(n.pitch,track(q,q.m).pitch,dt*1.6);
 // Finish is the same ordered directed checkpoint planes as the player.
 // Detect actual crossings, not just projected progress along a spline.
 if(!q.finished){
   const f=gateCrossed(q.trial.gates[q.next],{x,z},{x:n.x,z:n.z});
   if(f!=null){q.next++;if(q.next===q.trial.gates.length){q.elapsed-=wallDt*(1-f);q.finished=true;q.targetSpeed=Math.min(q.targetSpeed,12);q.policyTime=0;}}
   q.progress=q.finished?q.trial.length:clamp(q.m,0,(q.trial.gates[Math.min(q.next,q.trial.gates.length-1)]?.m??q.trial.length));
 }else q.progress=q.trial.length;
 return status();
}
return {start,tick,stop,closeCourse,status,carsFor,levels:LEVELS};
})();
