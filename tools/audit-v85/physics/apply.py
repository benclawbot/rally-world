#!/usr/bin/env python3
"""Rally World V85 physics. Guarded, composable source transform; unchanged on failure."""
from pathlib import Path
import sys, hashlib
def apply(s):
 def one(old,new):
  nonlocal s
  if s.count(old)!=1: raise ValueError('expected exactly one anchor, found '+str(s.count(old))+': '+old[:140])
  s=s.replace(old,new,1)
 def within(start,end,old,new):
  nonlocal s
  a=s.index(start);b=s.index(end,a+len(start));part=s[a:b]
  if part.count(old)!=1: raise ValueError('scoped anchor mismatch: '+old[:95])
  s=s[:a]+part.replace(old,new,1)+s[b:]
 if '/* RALLY_V85_FIXED_CLOCK */' in s: raise ValueError('physics already present')
 one('function Ks(r){','''/* RALLY_V85_FIXED_CLOCK */
function rallyStepCountV85(car,elapsed){
 // Accumulate fractional steps across RAF. Up to 250 ms can be simulated exactly;
 // on severe overload discard whole excess steps, NEVER discard the unpaused clock.
 const h=1/120,available=(car._simCarryV85||0)+(Number.isFinite(elapsed)?Math.max(0,elapsed):0);
 const whole=Math.floor(available*120+1e-8),steps=Math.min(30,whole);
 car._simCarryV85=Math.max(0,available-whole*h);
 car._droppedFrameV85=(whole-steps)*h;
 car._wallStepV85=steps?h+car._droppedFrameV85/steps:0;
 return steps;
}
function Ks(r){''')
 one('if(Tt=r,!Se&&!T.done&&!V("garage").open){','if(Tt=r,!document.hidden&&!Se&&!T.done&&!V("garage").open){')
 one('i=Math.max(1,Math.ceil(t*120)),contact=0,','i=rallyStepCountV85(T,elapsed),contact=0,')
 one('const serial=T.impactSerial||0;T.tick(t/i,e);','const serial=T.impactSerial||0;T._replayOffsetV85=(T._replayOffsetV85||0)+T._droppedFrameV85/Math.max(1,i);T.tick(1/120,e);if(T._droppedFrameV85>0&&T.running&&!T.demo)T.timingLimitedV85=true;')
 one('rallyTape?.capture(T)}if(RallyPerfV64.enabled)RallyPerfV64.physics','rallyTape?.capture(T)}T._wallStepV85=undefined;T._droppedFrameV85=0;if(RallyPerfV64.enabled)RallyPerfV64.physics')
 one('reset(e=!1){if(this.c.world)e=false;RallyBarriers.reset(this);','reset(e=!1){this._simCarryV85=0;this._replayOffsetV85=0;this._droppedFrameV85=0;this._wallStepV85=undefined;this.timingLimitedV85=false;if(this.c.world)e=false;RallyBarriers.reset(this);')
 if s.count('if(this.running)this.clock+=r;')!=2: raise ValueError('clock paths changed')
 s=s.replace('if(this.running)this.clock+=r;','if(this.running)this.clock+=this._wallStepV85??r;')
 one('return {t:car.t,clock:car.clock||0,v};','return {t:car.t+(car._replayOffsetV85||0),clock:car.clock||0,v};')
 one('this.damageTimeline.push({t:car.t,state:RallyDamagePrototype.snapshot(car)});','this.damageTimeline.push({t:next.t,state:RallyDamagePrototype.snapshot(car)});')
 one(' let r=rallyDamageRecordKey(T.c,full?"full":"surface"),e=0;', ''' if(T.timingLimitedV85){V("result").textContent=Di(T.clock);V("best").textContent="No personal best: long frame interruption   /   "+T.hits+" barrier contacts   /   Press Enter or A to retry";Ce();ee.update(T,!0);Ln(.48,165);return;}
 let r=rallyDamageRecordKey(T.c,full?"full":"surface"),e=0;''')
 one("let route,owner,elapsed=0,next=0,best=0,record=false,element,summary='';","let route,owner,elapsed=0,next=0,best=0,record=false,timingLimitedV85=false,element,summary='';")
 one("next=0;elapsed=0;record=false;summary='';","next=0;elapsed=0;record=false;timingLimitedV85=false;summary='';")
 one('if(next>=distances.length)return;\n   const g=gates','if(next>=distances.length)return;\n   dt=car._wallStepV85??dt;if(next>0&&car._droppedFrameV85>0)timingLimitedV85=true;\n   const g=gates')
 one('if(!next)elapsed=dt*(1-f);','if(!next){elapsed=dt*(1-f);timingLimitedV85=car._droppedFrameV85>0;}')
 one('elapsed-=dt*(1-f);record=!best||elapsed<best;','elapsed-=dt*(1-f);record=!timingLimitedV85&&(!best||elapsed<best);')
 one("(record?'New best':'Best '+Di(best))","(timingLimitedV85?'No best: long frame interruption':record?'New best':'Best '+Di(best))")
 # Simulation-only brake interpolation and drivetrain; no rendering, assets or input remaps.
 one('if(!this.skid && this.vel>2 && (powerRequest>.12 || this.handPressure>.015 || (n>.04 || (this.vel>7 && Math.abs(i)>.27 && this.gas>.55 && t<.14))))\n  this.skid={wheel:this.vel,frontWheel:this.vel,accel:-this.pitch/.0028,settle:0};','''const liftTurnV85=this.vel>7&&Math.abs(i)>.27&&this.gas>.55&&t<.14;
 if(!this.skid&&this.vel>2&&(powerRequest>.12||this.handPressure>.015||n>.003||liftTurnV85)){
  this.skid={wheel:this.vel,frontWheel:this.vel,accel:-this.pitch/.0028,settle:0,serviceOnlyV85:powerRequest<=.12&&this.handPressure<=.015&&!liftTurnV85};
 }
 if(this.skid&&(powerRequest>.12||this.handPressure>.015||liftTurnV85))this.skid.serviceOnlyV85=false;''')
 one('const frontDrive=drive*(.54+.46*pressure-torqueTransfer*(1-pressure)),rearDrive=drive*(.46+torqueTransfer)*(1-pressure);','''// The street BMW M4 / LaFerrari power only the rear axle. The lever can
  // disconnect rear drive, but cannot transfer it to a nonexistent front driveshaft.
  const rwd=RallyStage.sedan.id==="bmw"||RallyStage.sedan.id==="ferrari";
  const frontDrive=rwd?0:drive*(.54+.46*pressure-torqueTransfer*(1-pressure)),rearDrive=rwd?drive*(1-pressure):drive*(.46+torqueTransfer)*(1-pressure);
  state.frontDriveTorqueV85=frontDrive;state.rearDriveTorqueV85=rearDrive;''')
 one('  yawStep=rallySkidStep(this,r,S,','  const beforeSlipV85=this.slip,beforeSideV85=this.side;\n  yawStep=rallySkidStep(this,r,S,')
 one('  this.pitch=ne(this.pitch,Y(-this.skid.accel*.0028', '''  // Match the rolling-contact endpoint continuously to the service-brake
  // solver. Never blend a hydraulic lever, wheelspin or an existing loss of grip.
  if(this.skid.serviceOnlyV85&&n<.22&&pressure<.015){
   const raw=Y((n-.003)/.217,0,1),weight=raw*raw*(3-2*raw);
   const setup=balance*Y((c-2)/12,0,1),loss=resistance+n*13.8*grip*contact*rallyBrakeLongGrip(this.c,n)*(damage.affected?.65*damage.frontGrip+.35*damage.rearGrip:1);
   const candidate=S+r*(p-grade),v=vi(candidate)*ge(0,_e(candidate)-r*loss);
   const cap=(15.8-h*7)*grip/ge(2,c)*(1+.10*setup)*(damage.affected?Math.min(damage.frontGrip,damage.rearGrip):1);
   const rate=ne(beforeSlipV85,Y(v*Math.tan(w)/2.45/(1-.20*setup),-cap,cap),1-yt(-(9-h*2.6)*r*(.50+.50*grip)*contact));
   const side=ne(beforeSideV85,-(.019+.12*(1-grip)+.072*h)*rate*v*(1+.42*setup)*(damage.affected?1+.55*(1-damage.rearGrip):1),1-yt(-r*(12.5-6.3*h)*grip));
   this.vel=ne(v,this.vel,weight);this.side=ne(side,this.side,weight);this.slip=ne(rate,this.slip,weight);yawStep=ne(rate*r,yawStep,weight);
  }
  this.pitch=ne(this.pitch,Y(-this.skid.accel*.0028''')
 # Share actual damage model dimensions (half-width, nose, tail, height) without touching mesh transforms.
 one('function contact(car,dt){if(!dt||car.airborne&&car.air>1.8)return;', '''function carDimsV85(){return (RallyDamagePrototype.profiles[RallyStage.sedan.id]||RallyDamagePrototype.profiles.works).dims;}
 function overlapsHeightV85(car,ground,o,dt){
  const scale=o.scale??1,base=Number.isFinite(o.y)?o.y:ground;
  const low=o.bounds?.[0]?.[2]??0,high=o.bounds?.[1]?.[2]??(o.kind==="tree"?15:o.kind==="rock"?Math.max(.45,(o.r||.7)*1.45)/(scale||1):o.kind==="pole"?6:.95);
  const floor=car.airborne&&Number.isFinite(car.airWorld)?car.airWorld:ground+(car.airborne?(car.air||0):0);
  const end=car.airborne?floor+(car.airV||0)*dt-.5*9.81*dt*dt:floor;
  return Math.min(floor,end)<=base+Math.max(low*scale,high*scale)+.015&&Math.max(floor,end)+carDimsV85()[3]>=base+Math.min(low*scale,high*scale)-.015;
 }
 function contact(car,dt){if(!dt)return;''')
 one('speed:Math.max(0,car.vel),length:4.7,width:1.85','speed:Math.max(0,car.vel),length:carDimsV85()[1]+carDimsV85()[2],width:carDimsV85()[0]*2')
 one("vehicleKind:c.kind,trafficHeading:c.heading,x:c.x,z:c.z,heading:c.heading,r:c.width*.5","vehicleKind:c.kind,trafficHeading:c.heading,x:c.x,z:c.z,y:c.y,heading:c.heading,r:c.width*.5")
 one('bounds:[[-o.r,-o.length*.5,0],[o.r,o.length*.5,1.8]],scale:1}));','bounds:[[-o.r,-o.length*.5,0],[o.r,o.length*.5,(RallyDamagePrototype.profiles[o.vehicleKind]||RallyDamagePrototype.profiles.bmw).dims[3]]],scale:1})).filter(o=>overlapsHeightV85(car,origin[2],o,dt));')
 one('const objects=cache.objects||[];','const objects=(cache.objects||[]).filter(o=>overlapsHeightV85(car,origin[2],o,dt));')
 one('if(!contacts.length||!(dt>0)||car.airborne&&car.air>1.8)return false;','if(!contacts.length||!(dt>0))return false;')
 one('if(Math.hypot(o.x-x,o.z-z)<radius+o.r&&(o.kind!==\'plant\'))out.push(o);','if(Math.hypot(o.x-x,o.z-z)<radius+o.r&&o.kind!==\'plant\')out.push(!o.bounds&&assets[o.asset]?.bounds?{...o,bounds:assets[o.asset].bounds}:o);')
 one('function staticContacts(car,c,p,origin,objects){\n for', 'function staticContacts(car,c,p,origin,objects){\n const dims=carDimsV85(),width=dims[0],fore=Math.max(0,dims[1]-width),aft=Math.max(0,dims[2]-width);\n for')
 a='function staticContacts(car,c,p,origin,objects)';b=' function roadFeel(car,speed)'
 for old,new in [('[-1.30,0,1.30]','[-aft,0,fore]'),('if(d>=.91)','if(d>=width)'),('pen=.91-d','pen=width-d'),('pen+=.91','pen+=width'),('-1.25,1.25','-aft,fore'),('min=.91+o.r','min=width+o.r')]:within(a,b,old,new)
 one('const s=Math.sin(heading),c=Math.cos(heading),pad=.91+.25;', 'const dims=(profiles[RallyStage.sedan.id]||profile).dims,width=dims[0],fore=Math.max(0,dims[1]-width),aft=Math.max(0,dims[2]-width);const s=Math.sin(heading),c=Math.cos(heading),pad=width+.25;')
 within('function worldNear(o,p,heading)','function worldObserve(car,p,contacts,heading)','[-1.30,0,1.30]','[-aft,0,fore]')
 within('function worldNear(o,p,heading)','function worldObserve(car,p,contacts,heading)','-1.25,1.25','-aft,fore')
 one('const s=Math.sin(heading),c=Math.cos(heading),ax=along*s-.91*nx,ay=along*c-.91*ny;', 'const w=(profiles[RallyStage.sedan.id]||profile).dims[0],s=Math.sin(heading),c=Math.cos(heading),ax=along*s-w*nx,ay=along*c-w*ny;')
 # Keep legacy records visible as history; never let V82 slow-clock entries rank in the new category.
 one('function rallyDamageRecordKey(course,mode){return (course.stage?"firPass.tour.v1."+course.stage.id:"firPass.v1")+(mode==="full"?".full":"")}', 'function rallyDamageRecordKey(course,mode,legacy=false){return (course.stage&&course.stage.id!=="fir-pass"?"firPass.tour.v1."+course.stage.id:"firPass.v1")+(mode==="full"?".full":"")+(legacy?"":".clock-v85")}')
 one('(e&&e<=T.clock?"Best  "+Di(e):"Personal best")','(e&&e<=T.clock?"Best  "+Di(e):"Personal best")+" · fixed clock"')
 one('  const pb=(()=>{try{return Number(localStorage.getItem((it.id==="fir-pass"?"firPass.v1":"firPass.tour.v1."+it.id)+(RallyDamagePrototype.getMode()==="full"?".full":"")))||0}catch{return 0}})();', '  const recordCourse={stage:it},recordMode=RallyDamagePrototype.getMode(),readPB=legacy=>{try{return Number(localStorage.getItem(rallyDamageRecordKey(recordCourse,recordMode,legacy)))||0}catch{return 0}},pb=readPB(false),legacyPB=readPB(true);')
 one('V("stage-pb").textContent=pb>0?Di(pb):"Not set";','V("stage-pb").textContent=(pb>0?Di(pb)+" (fixed clock)":"Not set")+(legacyPB>0?" · legacy "+Di(legacyPB):"");')
 one("let recordKey=key;", "let recordKey=key,legacyBestV85=0;")
 one("recordKey=key+(RallyDamagePrototype.getMode()==='full'?'.full':'');try{best=Number(localStorage.getItem(recordKey))||0}catch{}", "const legacyKey=key+(RallyDamagePrototype.getMode()==='full'?'.full':'');recordKey=legacyKey+'.clock-v85';best=0;legacyBestV85=0;try{best=Number(localStorage.getItem(recordKey))||0;legacyBestV85=Number(localStorage.getItem(legacyKey))||0}catch{}")
 one("(timingLimitedV85?'No best: long frame interruption':record?'New best':'Best '+Di(best))+'   ·   R to retry'", "(timingLimitedV85?'No best: long frame interruption':record?'New best · fixed clock':'Best '+Di(best)+' · fixed clock')+(legacyBestV85?' · legacy '+Di(legacyBestV85):'')+'   ·   R to retry'")
 # No per-substep static collider array allocation. Only the collider query is spatially cached.
 one('const objects=(cache.objects||[]).filter(o=>overlapsHeightV85(car,origin[2],o,dt));','const objects=c._verticalSolidsV85||(c._verticalSolidsV85=[]);objects.length=0;for(const o of cache.objects||[])if(overlapsHeightV85(car,origin[2],o,dt))objects.push(o);')
 one('traffic.contacts(origin[0],origin[1],origin[2],10).map', 'traffic.contacts(origin[0],origin[1],car.airborne?(Number.isFinite(car.airWorld)?car.airWorld:origin[2]+(car.air||0)):origin[2],10).map')
 return s
if __name__=='__main__':
 i,o=map(Path,sys.argv[1:3])
 s=apply(i.read_text());o.write_text(s)
 print(hashlib.sha256(s.encode()).hexdigest())
