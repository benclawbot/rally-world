#!/usr/bin/env python3
"""Visual-only load transfer; exact anchor counts on V120 and sibling patches."""
from pathlib import Path
import sys
p,q=map(Path,sys.argv[1:3]);s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:120],s.count(old))
 s=s.replace(old,new)
replace('pitchV113:0,frontDiffV113:0',
 'pitchV113:0,exteriorPitchV121:0,exteriorPitchRateV121:0,exteriorAirOffsetV121:null,frontDiffV113:0')
replace('function rallyLoadShareV113(chassis,frontShare,ay,pavement,rear=false){', '''// V121: exterior only, forward is +Y and pitch about +X lifts the nose.
// Leave legacy car.pitch intact: it also seeds axle acceleration and controls
// cockpit motion, spray/wiper response and launch trim. The visual load is
// based on the measured signed acceleration, not the accelerator/brake pedal.
function rallyExteriorLoadV121(car,ax,dt,chassis,pavement){
 if(!(dt>0))return;
 car.exteriorAirOffsetV121=null;
 // Normalized contact load transfer; a street setup is stiffer, and a
 // loose-surface rally setup has more travel than its paved counterpart.
 const street=["bmw","ferrari","supra"].includes(chassis.id);
 const compliance=street?.64:.96-.18*pavement;
 const share=Y((chassis.cg-.03*pavement)/chassis.wb*Y(ax,-17,17)/9.81,
   chassis.front-.79,chassis.front-.32);
 const target=Y(Math.atan(compliance*share/chassis.wb),-.065,.065);
 const omega=street?16.4:12.9+1.8*pavement;
 const x=(car.exteriorPitchV121||0)-target,v=car.exteriorPitchRateV121||0;
 const b=v+omega*x,k=Math.exp(-omega*dt);
 car.exteriorPitchV121=target+(x+b*dt)*k;
 car.exteriorPitchRateV121=(v-omega*b*dt)*k;
}
function rallyLoadShareV113(chassis,frontShare,ay,pavement,rear=false){''')
replace('  cl(this,r);RallyStage.suspension(this,r);return;',
 '  rallyExteriorLoadV121(this,0,r,chassisV90,pavedV113);\n  cl(this,r);RallyStage.suspension(this,r);return;')
replace(' const m=ie(this.c,this.d+1.25),prev=ie(this.c,this.d-1.25),curve=', ''' // Preserve the corrected launch attitude relative to the legacy ballistic
 // trim. No pedal-driven load transfer is possible with free wheels in air.
 if(this.exteriorAirOffsetV121==null)this.exteriorAirOffsetV121=(this.exteriorPitchV121||0)-this.pitch*.92;
 const m=ie(this.c,this.d+1.25),prev=ie(this.c,this.d-1.25),curve=''')
replace('cl(this,r);RallyStage.suspension(this,r);\n if(this.d>=this.c.length)',
 '''cl(this,r);RallyStage.suspension(this,r);
 this.exteriorPitchV121=this.pitch*.92+this.exteriorAirOffsetV121;
 this.exteriorPitchRateV121=0;
 if(this.d>=this.c.length)''')
replace('  rallySpringV113(this,"pitch",Y(-this.skid.accel*.0028,-.025,.053),r,pavedV113);',
 '''  // Compare the same inertial velocity in the new body frame. Do not
  // mistake the change of axes in a drift for a force on the springs.
  const exteriorAx=(this.vel-(S*Math.cos(yawStep)+oldSideV113*Math.sin(yawStep)))/ge(.001,r);
  rallyExteriorLoadV121(this,exteriorAx,r,chassisV90,pavedV113);
  rallySpringV113(this,"pitch",Y(-this.skid.accel*.0028,-.025,.053),r,pavedV113);''')
replace('  const M=(this.vel-S)/ge(.001,r);\n  rallySpringV113',
 '  const M=(this.vel-S)/ge(.001,r);\n  rallyExteriorLoadV121(this,M,r,chassisV90,pavedV113);\n  rallySpringV113')
replace('const pitch=grade+car.grade+car.pitch*.92+(car.airTrim||0);',
 '''const pitch=grade+car.grade+(Number.isFinite(car.exteriorPitchV121)?car.exteriorPitchV121:-car.pitch*.92)+(car.airTrim||0);''')
replace('const dz=car.airborne?-Math.min(.097,.046+air*.21):clamp(ground+(wheelR??r)-world.z,-.116,.14);',
 '''// The travel is in the chassis' local Z direction, not world Z.
  // Account for both pitch and roll, so compression really keeps the
  // tyre hub at ground height whenever the suspension has enough travel.
  const dz=car.airborne?-Math.min(.097,.046+air*.21):clamp((ground+(wheelR??r)-world.z)/Math.max(.60,model.elements[10]),-.116,.14);''')
replace('pivots.push([world.x,world.y,world.z+dz-(wheelR??r)]);',
 '''pivots.push([world.x+model.elements[8]*dz,world.y+model.elements[9]*dz,world.z+model.elements[10]*dz-(wheelR??r)]);''')
replace(' "roll","pitch","gear","shift","dir","rev",',
 ' "roll","pitch","exteriorPitchV121","gear","shift","dir","rev",')
q.write_text(s)
