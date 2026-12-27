#!/usr/bin/env python3
"""Guarded V90 vehicle traction and geometry slice. No release hash stamping.
Reads SOURCE_ROOT and writes OUTPUT_ROOT/dist/rally.js only.
"""
import sys
from pathlib import Path
src,out=(Path(x).resolve() for x in sys.argv[1:3])
p=src/'dist/rally.js';s=p.read_text()
helper=(Path(__file__).parent/'chassis-v90.js').read_text()
if '/* RALLY_CHASSIS_V90 */' in s:raise RuntimeError('Already applied')
def sub(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a));s=s.replace(a,b)
sub('function rallySkidStep(car,dt,S,cmd){',helper+'\nfunction rallySkidStep(car,dt,S,cmd){')
# Stamp the exact center pose once with its already-required world material read.
sub('c.sample=s;c.stage.worldMaterial=RallyWorldWeather.updateMaterial(c,s,m);','c.sample=s;c._wheelCenterPoseV90=p;c.stage.worldMaterial=RallyWorldWeather.updateMaterial(c,s,m);')
sub('const state=car.skid,af=1.17,ar=1.38,wb=af+ar,iz=1.98*RallyStage.sedan.inertia;', '''const state=car.skid,chassis=RallyChassisV90.profile(),{af,ar,wb,iz,track}=chassis,wheels=cmd.wheels;
 const pavement=wheels?.pavement??RallyChassisV90.localPavement(car.c,RallyStage.surface(car.c.stage,car.d));''')
sub('const tarmac=car.c.stage?.typ==="ger"||car.c.stage?.typ==="alp"&&grip>.72||car.c.stage?.typ==="por"&&grip>.88;\n  const cgHeight=tarmac?.35:.38;', 'const cgHeight=chassis.cg-.03*pavement;')
sub('if(damage.affected){cf*=damage.frontGrip;cr*=damage.rearGrip;}','cf*=wheels?.frontRatio??1;cr*=wheels?.rearRatio??1;\n  if(damage.affected){cf*=damage.frontGrip;cr*=damage.rearGrip;}')
sub('const setupBias=car.c.stage?.typ==="alp"||car.c.stage?.typ==="ger"?.67:.65;\n  const frontBias=assist?Y(.62+.10*Y((frontShare-.54)/.23,0,1),.62,.72):setupBias;', '''const setupBias=chassis.bias+.02*pavement;
  const assistBias=.62+.18*(chassis.front-.54);
  const frontBias=assist?Y(assistBias+.10*Y((frontShare-.54)/.23,0,1),.55,.76):setupBias;''')
sub('const nextRate=rate+h*((af*axleFY-ar*fyR)/iz-arrest);', '''// Per-contact force is the axle slip response times its local friction
  // budget. The two shares sum exactly to the original axle force. Use the
  // longitudinal body components at +/- the actual half-track to generate
  // the signed moment; braking pulls toward the higher grip side.
  const splitF=wheels?.frontSplit??0,splitR=wheels?.rearSplit??0;
  const frontLeft=fxF*(1+splitF)*.5,frontRight=fxF-frontLeft;
  const rearLeft=fxR*(1+splitR)*.5,rearRight=fxR-rearLeft;
  const frontYLeft=fyF*(1+splitF)*.5,frontYRight=fyF-frontYLeft;
  const rearYLeft=fyR*(1+splitR)*.5,rearYRight=fyR-rearYLeft;
  // Transform the rotated front tyre vectors into chassis coordinates
  // before calculating the half-track moment. The lateral axle moment
  // already exists as af*axleFY; this adds only the transverse lever arm.
  const splitMoment=track*((frontLeft-frontRight)*cw-(frontYLeft-frontYRight)*sw+rearLeft-rearRight);
  const nextRate=rate+h*((af*axleFY-ar*fyR+splitMoment)/iz-arrest);
  state.staticFrontV90=chassis.front;state.wheelbaseV90=wb;state.splitMomentV90=splitMoment;state.pavementV90=pavement;state.configuredBrakeBiasV90=setupBias;state.cgHeightV90=cgHeight;
  const fx=state.wheelForcesV90||(state.wheelForcesV90=new Float64Array(4)),fy=state.wheelLateralV90||(state.wheelLateralV90=new Float64Array(4)),loads=state.wheelLoadsV90||(state.wheelLoadsV90=new Float64Array(4)),caps=state.wheelCapsV90||(state.wheelCapsV90=new Float64Array(4));
  fx[0]=frontLeft;fx[1]=frontRight;fx[2]=rearLeft;fx[3]=rearRight;
  fy[0]=frontYLeft;fy[1]=frontYRight;fy[2]=rearYLeft;fy[3]=rearYRight;
  loads[0]=loads[1]=.5*frontShare;loads[2]=loads[3]=.5*(1-frontShare);
  caps[0]=cf*(1+splitF)*.5;caps[1]=cf-caps[0];caps[2]=cr*(1+splitR)*.5;caps[3]=cr-caps[2];''')
sub('let l=ie(this.c,this.d),c=_e(this.vel);','let l=ie(this.c,this.d),c=_e(this.vel);\n const chassisV90=RallyChassisV90.profile(),wheelsV90=r>0&&!this.airborne?RallyChassisV90.sample(this,l,stageTyre):null;\n if(wheelsV90)grip=wheelsV90.average*RallyStage.sedan.adhesion;')
sub('this.side+1.17*this.slip','this.side+chassisV90.af*this.slip')
# Calibrate the road-wheel rack ratio to preserve the established ordinary
# turn envelope with the measured wheelbase. Low-speed lock remains a real
# wheel angle and both rolling/skid branches use the same rack.
sub('const road=1-drift,I=.465*RallyStage.sedan.steering/(1+c*c*.0047);','const road=1-drift,I=Math.atan(Math.tan(.465*RallyStage.sedan.steering/(1+c*c*.0047))*chassisV90.wb/2.45);')
sub('balance,powerTurn,damage});','balance,powerTurn,damage,wheels:wheelsV90});')
# Keep both steady and skid-entry/exit branches on exactly the same geometry.
for a in ['Y(v*Math.tan(w)/2.45/','Y(this.vel*Math.tan(w)/2.45/','this.vel*Math.tan(w)/2.45/']:
 # second and third share substring; replacements ordered for unique anchor.
 sub(a,a.replace('/2.45/','/chassisV90.wb/'))
# Clear cached geometry at explicit reset/recovery; reset and recovery both
# run yi(), and an in-place car change changes resolved profile identity.
sub('function yi(){return{t:0,d:0,lat:0,','function yi(){return{_wheelMaterialV90:null,t:0,d:0,lat:0,')
target=out/'dist/rally.js';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(s)
print('V90 guarded chassis slice written:',target)

