#!/usr/bin/env python3
"""V137 Open World visual-only slope shading and continuous geological facies.
Usage: python openworld-v137-patch.py INPUT.js OUTPUT.js
Only changes existing visual shader anchors. No geometry, physics, maps or
samplers; avoids changing any WRC authored-stage program.
"""
from pathlib import Path
import sys

TAG="RW_OPENWORLD_CONTINUOUS_RELIEF_V137"
REPLACEMENTS=[
 ("n=normalize(mix(n,face,smoothstep(385.,540.,length(P.xy-eye.xy))))", 
  "n=normalize(mix(n,face,.14*smoothstep(385.,620.,length(P.xy-eye.xy))))"),
 ("float stone=smoothstep(.18,.62,slopeV110+.19*uv.x+.25*(mask-.5));",
  """// RW_OPENWORLD_CONTINUOUS_RELIEF_V137: high-resolution baked vertex normals
 // drive hillside surfacing, rather than entirely flat LOD triangles.
 float stone=smoothstep(.22,.72,slopeV110+.16*uv.x+.18*(mask-.5));"""),
 ("float forestV110=clamp(C.b,0.,1.);",
  """float forestV110=clamp(C.b,0.,1.);
 float v137Facies=worldRoadB.z>1.5?clamp(worldRoadB.z-2.,0.,1.):0.;
 float v137Cover=worldRoadB.y>=0.?clamp(worldRoadB.y,0.,1.):forestV110;
 float v137Mid=smoothstep(40.,160.,d);
 forestV110=mix(forestV110,v137Cover,v137Facies*.62);
 float v137Wet=clamp(worldRoadA.x,0.,1.);
 float v137Rock=clamp(worldRoadA.z,0.,1.);
 float v137Flow=clamp(worldRoadA.y,0.,1.);"""),
 ("vec3 cliff=rwNaturalGround(landTurn*q*.047+P.z*vec2(.052,.027)+bend*.4,2);",
  "vec3 cliff=rwNaturalGround(landTurn*q*.017+P.z*vec2(.022,.013)+bend*.4,2);"),
 ("float soilBand=smoothstep(.38,.64,.36*mask+.29*mottling+.35*microSite);",
  """float soilBand=smoothstep(.27,.75,.36*mask+.29*mottling+.35*microSite);"""),
 ("soilBand=max(soilBand,.35*erosionV110*smoothstep(.30,.77,worldRoadA.z));",
  """soilBand=max(soilBand,.35*erosionV110*smoothstep(.30,.77,worldRoadA.z));
 float v137Pasture=smoothstep(.25,.76,.44*v137Wet+.30*v137Cover+.26*mottling);
 green*=mix(vec3(1.),mix(vec3(1.08,1.025,.92),vec3(.90,1.05,.82),v137Pasture),v137Facies*.53*(1.-C.g));
 soilBand*=mix(1.,1.-.24*v137Cover,v137Facies*v137Mid);"""),
 ("float woodland=smoothstep(.15,.72,forestV110)*(.37+.42*mottling);",
  """float woodland=smoothstep(.15,.72,forestV110)*(.32+.36*mottling);"""),
 ("float rw104LeanBand=smoothstep(.26,.70,.58*mottling+.26*mask+.16*worldRoadA.z);",
  """float v137Pixel=max(length(dFdx(P)),length(dFdy(P)));
 // Layered outcrop and watershed contrast remain anchored in world space.
 // Medium-frequency bedding rises with actual elevation, not screen y;
 // derivative filtering removes subpixel streaks and shimmering.
 float v137Bed=worldNoise(vec2(P.z*.044+dot(q,vec2(.0023,-.0039)),
                                 dot(q,vec2(.0047,.0068)))+bend*.8);
 v137Bed=mix(v137Bed,.5,smoothstep(3.8,18.,v137Pixel));
 float rw104LeanBand=smoothstep(.19,.80,.38*mottling+.20*mask+.17*v137Rock+.25*v137Bed);"""),
 ("c*=1.-.17*rw104LeanDrain*(1.-.50*snow);",
  """c*=1.-.17*rw104LeanDrain*(1.-.50*snow);
 // Subtle shaded rills and raised mineral layers: reuse existing baked
 // hydraulic mask, one world-space noise already evaluated above. Bump
 // modifies only shading normals; no displaced physics or visual seams.
 float v137BedWeight=v137Mid*(.56+.44*v137Facies)*(1.-.90*snow)*smoothstep(.09,.50,stone);
 float v137Rill=worldNoise(vec2(dot(q,vec2(.83,.557))*.042+bend.x*.9,
                P.z*.013+dot(q,vec2(-.557,.83))*.005)+bend.y*.46);
 v137Rill=mix(v137Rill,.5,smoothstep(3.5,15.,v137Pixel));
 float v137Seam=(1.-smoothstep(.035,.15,abs(v137Rill-.48)))*smoothstep(.16,.67,v137Flow);
 c*=1.+v137BedWeight*(.34*(v137Bed-.5)+.23*(v137Rill-.5)-.15*v137Seam*rw104LeanDrain);
 // The open sky still lights the back face of a large rock escarpment;
 // add gentle reflected terrain fill rather than globally lifting blacks.
 c*=1.+.16*v137BedWeight*(1.-smoothstep(.03,.44,max(0.,dot(n,sunlight))));
 vec3 v137Dx=dFdx(P),v137Dy=dFdy(P);
 float v137Det=v137Dx.x*v137Dy.y-v137Dx.y*v137Dy.x;
 float v137H=2.5*v137Bed+2.15*v137Rill+1.05*mottling-.8*v137Seam;
 float v137Hx=dFdx(v137H),v137Hy=dFdy(v137H);
 if(v137BedWeight>.001&&abs(v137Det)>.0002){
  vec2 v137Grad=vec2(v137Hx*v137Dy.y-v137Hy*v137Dx.y,v137Hy*v137Dx.x-v137Hx*v137Dy.x)/v137Det;
  n=normalize(n-vec3(clamp(v137Grad,vec2(-.22),vec2(.22)),0.)*v137BedWeight*.82);
 }""")
]

def apply(text, normal_only=False, primary_shader=False):
    if TAG in text: raise ValueError("already patched")
    replacements=REPLACEMENTS[:1] if normal_only else REPLACEMENTS
    for a,b in replacements:
        if text.count(a)!=1: raise ValueError(f"missing or duplicate anchor {a}: {text.count(a)}")
        text=text.replace(a,b,1)
    return text
def main():
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    i,o=map(Path,sys.argv[1:])
    if i.resolve()==o.resolve(): raise SystemExit("input and output must differ")
    s=i.read_text(encoding="utf8")
    o.write_text(apply(s),encoding="utf8",newline="\n")
    print("Patched existing Open World shading only; no geometry/physics/texture/sampler edits")
if __name__=="__main__":main()
