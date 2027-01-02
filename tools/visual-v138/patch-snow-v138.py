#!/usr/bin/env python3
"""Rally World vehicle-weather material correction. Preserves V113 simulation."""
from pathlib import Path
import sys
def patch(s):
    def rep(a,b):
        nonlocal s
        if s.count(a)!=1: raise RuntimeError("Weather material anchor changed: "+a[:120])
        s=s.replace(a,b)
    rep(""" vec3 dirt=mix(${vec(splatter)},vec3(.76,.82,.87),soilState.w)*(.78+.42*fine.r);
 vec3 albedo=linearColour(mix(tint,dirt,mud));""",""" vec3 dirt=mix(${vec(splatter)},vec3(.76,.82,.87),soilState.w)*(.78+.42*fine.r);
 // V138: the same retained road deposits now distinguish wet dirty slush
 // close to the contact patch from faint, pale powder on higher panels.
 // No change to tyre transport/snow state or the original rain-only paint.
 if(soilState.w>.005){
   float dirtySlush=clamp(.28+.34*low+.23*wake+.15*(1.-cloud.g),0.,1.);
   vec3 frozenGrit=mix(vec3(.79,.82,.85),vec3(.49,.47,.43),dirtySlush);
   frozenGrit*=.81+.27*fine.g+.13*cloud.r;
   dirt=mix(dirt,frozenGrit,soilState.w);
 }
 vec3 albedo=linearColour(mix(tint,dirt,mud));""")
    rep("""  float up=smoothstep(.50,.90,normalize(N).z);
  float nose=smoothstep(-.40,1.60,rest.y),bonnet=smoothstep(.70,1.20,rest.y);
  float cover=rwSnowCar.x*(1.-.65*rwSnowCar.y*nose)*(1.-.75*rwSnowCar.z*bonnet);
  float clump=.68*rwSnowNoise(rest.xy*5.3)+.32*rwSnowNoise(rest.xy*19.);
  rwSnowM=up*smoothstep(-.05,.09,cover*1.15-clump);
  albedo=mix(albedo,vec3(.90,.94,1.0)*(.88+.20*rwSnowNoise(rest.xy*63.)),rwSnowM);
  rough=mix(rough,.90,rwSnowM);metalness*=1.-rwSnowM;blueBody*=1.-rwSnowM;""","""  // Body-local upward normals retain the snow deposit on the same panel
  // through suspension pitch/roll. V113's accumulation, speed scouring and
  // thermal melting remain unchanged; only the rendered deposit is refined.
  vec3 snowNormal=normalize(transpose(mat3(body))*normalize(N));
  float up=smoothstep(.50,.90,snowNormal.z);
  float nose=smoothstep(-.40,1.60,rest.y),bonnet=smoothstep(.70,1.20,rest.y);
  float cover=rwSnowCar.x*(1.-.65*rwSnowCar.y*nose)*(1.-.75*rwSnowCar.z*bonnet);
  // Wind smooths the leading edges and leaves irregular downwind grains.
  // Work at metres in the original body coordinates, not camera pixels.
  float coarse=rwSnowNoise(rest.xy*vec2(6.1,4.3)+vec2(.15,.91));
  float broken=rwSnowNoise(rest.xy*vec2(24.,18.));
  float grains=rwSnowNoise(rest.xy*63.);
  float clump=.63*coarse+.29*broken+.08*grains;
  float signal=cover*1.15-clump;
  float edgeAA=clamp(fwidth(signal)*.75,.0,.09);
  float deposit=smoothstep(-.18-edgeAA,.19+edgeAA,signal);
  float powder=smoothstep(-.21,.08,signal)*(.13+.22*grains)*smoothstep(.005,.22,cover);
  // Dense clumps acquire a soft powder fringe and resolved crystal texture;
  // the paint still reads through a thin deposit rather than a white sticker.
  rwSnowM=up*clamp(deposit*.89+powder*(1.-deposit),0.,1.);
  float dense=smoothstep(.04,.26,signal);
  vec3 snowTint=mix(vec3(.57,.63,.68),vec3(.77,.80,.84),dense);
  snowTint*=.89+.09*grains+.10*fine.g;
  albedo=mix(albedo,snowTint,rwSnowM);
  rough=mix(rough,mix(.73,.92,dense),rwSnowM);metalness*=1.-rwSnowM;blueBody*=1.-rwSnowM;""")
    return s
if __name__=="__main__":
    s=Path(sys.argv[1]).read_text();Path(sys.argv[2]).write_text(patch(s));print("V138 weather material patched")
