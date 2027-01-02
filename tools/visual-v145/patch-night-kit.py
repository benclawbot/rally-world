#!/usr/bin/env python3
"""Stage/World night materials; one existing scenery shader only."""
import sys,hashlib
from pathlib import Path
p,o=map(Path,sys.argv[1:3]);s=p.read_text()
anchor='E=RallyAtmosphereV144.shade(x,E);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
// RW_NIGHT_MATERIALS_V145: night response is keyed to live dusk/daylight,
// never to the stage's initial climate. Reuse existing geometry and lamp
// uniforms, and existing texture. No additional render pass or sampler.
if(E.includes('c=phMaterialResponse(c,normal,-normalize(ray),direct);')&&
   E.includes('vec3 headlamps(vec3 point)')&&
   E.includes('}else if(tag==37){')){
 const day=worldMode?'worldSky.x':'rwStageWx.y',power=worldMode?'worldWeather.w':'rwStageWx.z';
 const playerBeam=E.includes('vec3 rwPlayerBeam(vec3 point)')?'rwPlayerBeam(P)':'headlamps(P)';
 E=E.replace('c=C*(.76+.35*texture(grit,uv).r)+headlamps(P)*C*.74;',
             'c=C*(.76+.35*texture(grit,uv).r);')
    .replace('if(tag==25)c+=C*vec3(5.6,2.18,.65)*(.72+.18*texture(grit,P.xy).g);','')
    .replace('if(tag==37)c+=C*headlamps(P)*.68;','')
    .replace('c=phMaterialResponse(c,normal,-normalize(ray),direct);', `c=phMaterialResponse(c,normal,-normalize(ray),direct);
     if(tag==25){
      float ww=1.-smoothstep(.08,.34,${day});
      if(ww>.001){
       // Recessed window panes are interior emitters behind their existing
       // glass, softly patterned by the same grit sample, no fake light points.
       float occupancy=.70+.16*sin(P.x*.113+P.y*.079);
       float pane=texture(grit,P.xy*.20).g;
       c+=vec3(.63,.43,.23)*ww*occupancy*(.77+.23*pane);
      }
     }
     if((tag==37||tag==34)&&${power}>.001){
      // Retroreflection returns energy toward the emitting lamps rather
      // than glowing from all directions. Actual normal and lamp/eye
      // directions matter; the reverse-facing side retains its diffuse paint.
      vec3 emitter=normalize(beamOrigin.xyz-P),viewer=normalize(eye.xyz-P);
      float incidence=smoothstep(.02,.65,dot(normal,emitter));
      float alignment=smoothstep(.970,.9993,dot(emitter,viewer));
      vec3 pigment=C;
      if(tag==34){
       float signMark=step(.5,fract(uv.x*3.+.66*abs(uv.y-.5)));
       pigment=mix(C,vec3(.914,.912,.87),signMark)*mix(.44,1.,signMark);
      }
      vec3 retro=min(${playerBeam},vec3(2.2))*.30*incidence*alignment;
      c+=pigment*retro;
     }`);
}
''',1)
o.write_text(s);print('candidate',hashlib.sha256(o.read_bytes()).hexdigest())
