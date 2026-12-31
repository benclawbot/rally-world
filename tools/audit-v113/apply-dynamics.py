from pathlib import Path
import sys
def patch(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:120],s.count(a))
  s=s.replace(a,b,1)
 rep('function yi(){return{_wheelMaterialV90:null,','function yi(){return{_wheelMaterialV90:null,latAccelV113:0,rollV113:0,pitchV113:0,frontDiffV113:0,rearDiffV113:0,')
 rep('function rallySkidStep(car,dt,S,cmd){','''/* V113 mass-normalized left/right contact load and critically damped sprung body.
 * Positive chassis lateral acceleration transfers load to left (negative X).
 * The axle's static force budget, gearbox, longitudinal grip and controls
 * retain their previous calibrated values at zero lateral acceleration.
 */
function rallySpringV113(car,key,target,dt,paved=0){
 if(!(dt>0))return;
 const vkey=key==="pitch"?"pitchV113":"rollV113",omega=13.8+1.7*paved;
 const x=car[key]-target,v=car[vkey]||0,b=v+omega*x,k=Math.exp(-omega*dt);
 car[key]=target+(x+b*dt)*k;car[vkey]=(v-omega*b*dt)*k;
}
function rallyLoadShareV113(chassis,frontShare,ay,pavement,rear=false){
 const transfer=ay*(chassis.cg-.03*pavement)/(9.81*2*chassis.track);
 // Near-neutral roll distribution proportional to axle static load. A
 // modest front anti-roll share avoids a sudden rear-biased setup change.
 const frontRoll=Y(chassis.front+.035,.42,.66);
 return rear?Y(2*transfer*(1-frontRoll)/Math.max(.05,1-frontShare),-.78,.78):Y(2*transfer*frontRoll/Math.max(.05,frontShare),-.78,.78);
}
function rallyRollingLoadV113(car,wheels,chassis,paved,dt,oldV,oldU){
 if(!(dt>0))return;
 const ax=(car.vel-oldU)/dt,ay=(car.side-oldV)/dt+car.slip*car.vel;
 car.latAccelV113=ne(car.latAccelV113||0,Y(ay,-17,17),1-yt(-dt*12));
 const frontShare=Y(chassis.front-(chassis.cg-.03*paved)/chassis.wb*ax/9.81,.32,.79);
 const front=rallyLoadShareV113(chassis,frontShare,car.latAccelV113,paved),rear=rallyLoadShareV113(chassis,frontShare,car.latAccelV113,paved,true);
 const a=car.rollingLoadsV113||(car.rollingLoadsV113=new Float64Array(4));
 a[0]=frontShare*(1+front)*.5;a[1]=frontShare-a[0];
 a[2]=(1-frontShare)*(1+rear)*.5;a[3]=1-frontShare-a[2];
}
function rallySkidStep(car,dt,S,cmd){''')
 rep('let u=S,v=car.side,rate=car.slip,omega=state.wheel,omegaF=state.frontWheel??S,dyaw=0;','let u=S,v=car.side,rate=car.slip,omega=state.wheel,omegaF=state.frontWheel??S,dyaw=0,latAccel=car.latAccelV113||0;')
 rep('cf*=wheels?.frontRatio??1;cr*=wheels?.rearRatio??1;','''cf*=wheels?.frontRatio??1;cr*=wheels?.rearRatio??1;
  // Normal-load sensitivity: overloaded outside tyres gain less traction
  // than the unloaded inside tyres lose. Material and normal load together
  // determine each contact's reserve. This mild linearized sensitivity
  // leaves the established homogeneous, straight-line brakes unchanged.
  const loadF=rallyLoadShareV113(chassis,frontShare,latAccel,pavement),loadR=rallyLoadShareV113(chassis,frontShare,latAccel,pavement,true);
  const matF=wheels?.frontSplit??0,matR=wheels?.rearSplit??0;
  const fL=(1+loadF)*.5*(1-.08*loadF)*(1+matF),fR=(1-loadF)*.5*(1+.08*loadF)*(1-matF);
  const rL=(1+loadR)*.5*(1-.08*loadR)*(1+matR),rR=(1-loadR)*.5*(1+.08*loadR)*(1-matR);
  cf*=fL+fR;cr*=rL+rR;''')
 rep('const splitF=wheels?.frontSplit??0,splitR=wheels?.rearSplit??0;','const splitF=(fL-fR)/Math.max(.0001,fL+fR),splitR=(rL-rR)/Math.max(.0001,rL+rR);')
 rep('loads[0]=loads[1]=.5*frontShare;loads[2]=loads[3]=.5*(1-frontShare);','''loads[0]=frontShare*(1+loadF)*.5;loads[1]=frontShare-loads[0];
  loads[2]=(1-frontShare)*(1+loadR)*.5;loads[3]=1-frontShare-loads[2];
  const slip=state.wheelSlipV113||(state.wheelSlipV113=new Float64Array(4));
  // Axle hubs retain their tested mean angular states, but geometric
  // differential speed yields individual contact travel and slip telemetry.
  const geoF=rate*track*cw,geoR=rate*track,spinF=geoF*(1-lockedF),spinR=geoR*(1-Y(1-Math.abs(omega)/Math.max(.01,Math.abs(u)),0,1));
  slip[0]=(omegaF+spinF-longF-geoF)/Math.max(3.8,Math.abs(longF+geoF));
  slip[1]=(omegaF-spinF-longF+geoF)/Math.max(3.8,Math.abs(longF-geoF));
  slip[2]=(omega+spinR-u-geoR)/Math.max(3.8,Math.abs(u+geoR));
  slip[3]=(omega-spinR-u+geoR)/Math.max(3.8,Math.abs(u-geoR));
  latAccel=ne(latAccel,Y(ay,-17,17),1-yt(-h*12));''')
 rep('car.vel=u;car.side=v;car.slip=rate;','car.vel=u;car.side=v;car.slip=rate;car.latAccelV113=latAccel;')
 rep('const chassisV90=RallyChassisV90.profile(),wheelsV90=r>0&&!this.airborne?RallyChassisV90.sample(this,l,stageTyre):null;','const chassisV90=RallyChassisV90.profile(),wheelsV90=r>0&&!this.airborne?RallyChassisV90.sample(this,l,stageTyre):null,oldSideV113=this.side,pavedV113=wheelsV90?.pavement??RallyChassisV90.localPavement(this.c,stageTyre);')
 rep('this.pitch=ne(this.pitch,-.009*t,1-yt(-7*r));\n  this.roll*=yt(-7*r);','rallySpringV113(this,"pitch",-.009*t,r,pavedV113);\n  rallySpringV113(this,"roll",0,r,pavedV113);')
 rep('this.pitch=ne(this.pitch,0,1-yt(-r*1.1));this.roll=ne(this.roll,0,1-yt(-r*.7));','this.latAccelV113=0;this.rollV113=this.pitchV113=0;this.pitch=ne(this.pitch,0,1-yt(-r*1.1));this.roll=ne(this.roll,0,1-yt(-r*.7));')
 rep('this.pitch=ne(this.pitch,Y(-this.skid.accel*.0028,-.025,.053),1-yt(-6*r));','rallySpringV113(this,"pitch",Y(-this.skid.accel*.0028,-.025,.053),r,pavedV113);')
 rep('this.pitch=ne(this.pitch,Y(-M*.0028,-.025,.053),1-yt(-6*r));','rallySpringV113(this,"pitch",Y(-M*.0028,-.025,.053),r,pavedV113);')
 rep('this.rearLock=s>.98&&c<.1?1:0;\n  yawStep=this.slip*r;','this.rearLock=s>.98&&c<.1?1:0;\n  rallyRollingLoadV113(this,wheelsV90,chassisV90,pavedV113,r,oldSideV113,S);\n  yawStep=this.slip*r;')
 rep('this.roll=ne(this.roll,-this.slip*this.vel*.003,1-yt(-r*6)),cl(this,r)','rallySpringV113(this,"roll",-this.slip*this.vel*.003,r,pavedV113),cl(this,r)')
 rep('const travel=e*this.vel/.339;','''const travel=e*this.vel/.339;
 // A differential lets the outside hub travel farther through a turn.
 // Mean axle velocity and lock remain the calibrated solver values.
 const halfTrack=RallyStage.sedan.track||.785,geo=e*this.slip*halfTrack/.339;
 const fLock=this.skid?Y(Math.abs(this.skid.frontWheel-(this.skid.frontContact??this.vel))/Math.max(3.8,Math.abs(this.vel)),0,1):0;
 if(!this.airborne){this.frontDiffV113=((this.frontDiffV113||0)+geo*(1-fLock))%6.283185307179586;this.rearDiffV113=((this.rearDiffV113||0)+geo*(1-this.rearLock))%6.283185307179586;}''')
 rep('tyre.push(pivot.multiply(Re(wi,row>0?car.frontSpin:car.rearSpin)).multiply(it(-x,-y,-r)).elements);','tyre.push(pivot.multiply(Re(wi,row>0?car.frontSpin+s*(car.frontDiffV113||0):car.rearSpin+s*(car.rearDiffV113||0))).multiply(it(-x,-y,-r)).elements);')
 rep('"rearLock","handPressure","brake","gas","frontSpin","rearSpin","burnSpeed"', '"rearLock","handPressure","brake","gas","frontSpin","rearSpin","frontDiffV113","rearDiffV113","burnSpeed"')
 rep('const rallyReplayAngles=new Set(["frontSpin","rearSpin"]);','const rallyReplayAngles=new Set(["frontSpin","rearSpin","frontDiffV113","rearDiffV113"]);')
 return s
if __name__=='__main__':
 Path(sys.argv[2]).write_text(patch(Path(sys.argv[1]).read_text()))
