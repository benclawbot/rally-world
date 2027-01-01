/* RALLY_CAMERA_TRANSITION_V128
 * Camera-only presentation state. All poses follow the current suspension/car,
 * never interpolate across world-space ticks or feed camera state into physics.
 * A single physical camera and one normal render pipeline per presented frame.
 */
const RallyCameraTransitionV128=(()=>{
 const manual=new Set(['chase','driver','behind','roof']);
 const inside=v=>v==='driver'||v==='behind';
 const mode=v=>v===true?'driver':v===false?'behind':v;
 const smooth=t=>{t=Y(t,0,1);return t*t*(3-2*t)};
 const raw=v=>v==='driver'?true:v==='behind'?false:v;
 const duration=(a,b)=>inside(a)!==inside(b)?1.12:inside(a)?.48:.76;
 const projection=(aspect,q,near)=>new O().makePerspective(-q*aspect*near,q*aspect*near,q*near,-q*near,near,4096);
 function pose(f,aspect){
  const a=f.world,q=1/Math.hypot(a[1],a[5],a[9]),near=f.chase?(f.roof?.035:.086):.043;
  const local=new O().fromArray(f.chassis).invert().multiply(new O().fromArray(a).invert()).multiply(projection(aspect,q,near));
  return {p:new C().setFromMatrixPosition(local),r:new Me().setFromRotationMatrix(local),q,near};
 }
 function mix(a,b,t,arc=0){
  const k=smooth(t),p=a.p.clone().lerp(b.p,k);
  // Boom travels over the vehicle rather than through the tailgate/roof.
  p.z+=arc*4*k*(1-k);
  return {p,r:a.r.clone().slerp(b.r,k),q:ne(a.q,b.q,k),near:ne(a.near,b.near,k)};
 }
 function passage(a,b){
  // Both renderers look forward just beyond the windshield/bonnet at
  // their handoff; neither an interior body nor exterior bonnet blocks it.
  const p=new C(0,3.22,.56),target=new C(0,13,.23);
  return {p,r:new Me().setFromRotationMatrix(new O().lookAt(p,target,new C(0,0,1))),q:(a.q+b.q)*.5,near:.043};
 }
 function apply(f,v,aspect,p,car){
  const local=new O().makeRotationFromQuaternion(p.r).setPosition(p.p);
  const camera=new O().fromArray(f.chassis).multiply(local),P=projection(aspect,p.q,p.near);
  const world=P.clone().multiply(camera.clone().invert()),iv=P.clone().multiply(local.clone().invert());
  f.world=world.elements;f.eye=[...new C().setFromMatrixPosition(camera).toArray(),f.vel];
  if(inside(v)){
   f.cam=local.elements;f.view=iv.elements;f.inv=iv.clone().invert().elements;
   f.local=[...p.p.toArray(),f.local[3]];
   // The head is omitted only once the camera is physically beside/in front
   // of it; behind-driver renders the same cabin and animated driver.
   if(v==='driver'||v==='behind')f.fp=p.p.y>.345;
   const a=new C(0,1000,0).applyMatrix4(iv),b=new C(1000,1000,0).applyMatrix4(iv);
   const slope=(b.y-a.y)/(b.x-a.x);
   if(Number.isFinite(slope)){f.info=[f.info[0],f.info[1],(1+a.y-a.x*slope)*.5,slope];}
   f.drive=[a.x*.5+.5,a.y*.5+.5,f.drive[2],f.drive[3]];
  }else{f.view=world.elements;f.inv=world.clone().invert().elements;}
  f.cameraTransitionV128=true;
  // Recompute the view-dependent mirror matrix from this very same lens.
  return Object.assign(f,cs(f,car.c,car.d,car.yaw,car.lat));
 }
 class Transition {
  constructor(){this.clear();}
  clear(){this.last=null;this.flight=null;}
  get active(){return !!this.flight;}
  frame(car,view,aspect,now,target=car.frame(aspect,raw(mode(view))),owner=car){
   view=mode(view);const old=this.last;
   const reset=!old||old.owner!==owner||old.car!==RallyStage.sedan.id||
    old.recovery!==car.recoveries||old.seek!==car.replaySeekSerial||
    car.t<old.time||Math.hypot(...target.chassis.slice(12,15).map((x,i)=>x-old.origin[i]))>30||
    !manual.has(view)||!manual.has(old.view)||!Number.isFinite(now);
   let dest=pose(target,aspect),presented=dest,pipeline=view;
   if(reset)this.flight=null;
   else if(view!==old.view){
    this.flight={from:old.pose,source:old.pipeline,to:view,elapsed:0,duration:duration(old.pipeline,view),now};
   }
   const f=this.flight;
   if(f){
    f.elapsed+=Y((now-f.now)/1000,0,.115);f.now=now;
    const t=Y(f.elapsed/f.duration,0,1);
    if(t>=1)this.flight=null;
    else{
     const mixed=inside(f.source)!==inside(view);
     if(mixed){
      const bridge=passage(f.from,dest),first=t<.5;
      pipeline=first?f.source:view;
      presented=first?mix(f.from,bridge,2*t,inside(f.source)?0:.72):mix(bridge,dest,2*t-1,inside(view)?0:.72);
     }else{
      pipeline=inside(view)?view:f.source;
      // For interior-to-interior, both seats use the same cabin model.
      presented=mix(f.from,dest,t,inside(view)?0:.38);
     }
     const base=pipeline===view?target:car.frame(aspect,raw(pipeline));
     base.replay=target.replay;base.replayTime=target.replayTime;base.replayReset=!!target.replayReset||pipeline!==old.pipeline;
     target=apply(base,pipeline,aspect,presented,car);
    }
   }
   this.last={owner,car:RallyStage.sedan.id,recovery:car.recoveries,seek:car.replaySeekSerial,time:car.t,origin:target.chassis.slice(12,15),pose:presented,view,pipeline};
   return target;
  }
 }
 return {Transition,pose,projection,mode};
})();
