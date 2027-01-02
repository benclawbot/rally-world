#!/usr/bin/env python3
"""V140 physically motivated dry-tarmac irradiance and air-light correction.
No runtime shared source writes unless explicit output supplied."""
from pathlib import Path
import sys
src,dst=list(map(Path,sys.argv[1:3]))
s=src.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:100])
 s=s.replace(a,b)
one('  const phase=alt<-.22?\'Night\':alt<-.045?\'Blue hour\':alt<.2?(hour<12?\'Sunrise\':\'Sunset\'):\'Daylight\';', '''  // V140 clear gaps in the broken cloud layer on dry WRC tarmac redistribute
  // light into a directional solar lobe. Keep the existing stage clock,
  // cover, rain/snow, surface history, daylight, sun vector and fog.
  if(stage?.fullWrc&&k==='ger'){
   const beam=smooth(.35,.82,daylight)*(1-smooth(.56,.92,cover))*(1-smooth(.025,.25,rain+snow));
   if(beam>0){
    for(let j=0;j<3;j++){
     const redirected=ambient[j]*.44*beam;
     ambient[j]-=redirected;
     sunKey[j]+=redirected*[1.79,1.60,1.31][j];
    }
   }
  }
  const phase=alt<-.22?'Night':alt<-.045?'Blue hour':alt<.2?(hour<12?'Sunrise':'Sunset'):'Daylight';''')
if '--light-only' not in sys.argv:
 one("""   for(const field of ['air','ambientLight','keyLight'])src=src.replace(new RegExp('const vec3 '+field+'=vec3\\\\([^;]+;','g'),'uniform vec3 '+field+';');""", """   for(const field of ['air','ambientLight','keyLight'])src=src.replace(new RegExp('const vec3 '+field+'=vec3\\\\([^;]+;','g'),'uniform vec3 '+field+';');
   // V140: a monotone dry-air Beer-Lambert ramp replaces the inherited
   // German hazy-distance ramp only while these WRC routes are dry and lit.
   // No special-case view/camera distance, new samplers or extra exp calls.
   if(stage?.fullWrc&&k==='ger'&&src.includes('float airAmount=.49*f*(1.-.30*smoothstep(220.,1500.,dist));')){
    const tau=/float f=1\\.-exp\\(-([0-9.]+)\\*dist\\*factorV111-([0-9.]+)\\*far\\*far\\*mix\\(\\.75,1\\.,layerV111\\)\\);/;
    if(!tau.test(src))throw Error('V140 dry-air optical depth anchor');
    src=src.replace(tau,(_,ext,curve)=>`float dryAirV140=smoothstep(.35,.82,rwStageWx.y)*(1.-smoothstep(.025,.25,rwStageClock.x+rwStageClock.y))*(1.-smoothstep(.10,.45,rwStageWx.w));
     float f=1.-exp(-mix(${ext},.00044,dryAirV140)*dist*factorV111-mix(${curve},.00000010,dryAirV140)*far*far*mix(.75,1.,layerV111));`);
    src=src.replace('float airAmount=.49*f*(1.-.30*smoothstep(220.,1500.,dist));',
     'float airAmount=mix(.49*(1.-.30*smoothstep(220.,1500.,dist)),.415,dryAirV140)*f;');
   }""")
dst.write_text(s)
