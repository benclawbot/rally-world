from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
p=root/'dist/rally.js';s=p.read_text()
here=Path(__file__).resolve().parent
module=(here/'wildlife-v124.js').read_text().replace('__PACKED__',(here/'atlas-packed.b64').read_text())
def rep(a,b,expected=1):
 global s
 assert s.count(a)==expected,(a[:120],s.count(a));s=s.replace(a,b)
# The existing grit texture binding is saved and restored, so no new slot.
rep('const textures={...An,...extra};','let wildlifeGritV124=null;const textures={...An,...extra};')
rep('if(x==="livery")vehicleLivery=tex;', 'if(x==="grit")wildlifeGritV124=tex;if(x==="livery")vehicleLivery=tex;')
rep('const ambientBirdsV124=rallyAmbientBirdsV124(t,h,e["course.json"]);',module+'\nconst ambientAnimalsV124=RallyWildlifeV124.create(t,h,e["course.json"],e["earth.raw"],e["grove.raw"],e["grove.json"],textureUnit("grit"),wildlifeGritV124);\nconst ambientBirdsV124=rallyAmbientBirdsV124(t,h,e["course.json"]);')
rep('ambientBirdsV124(x);','ambientBirdsV124(x);ambientAnimalsV124(x);',2)
# Restrained camera flash on a tiny localized patch on a few nearby fans.
rep('c=wardrobe*C*(.91+.09*smoothstep(.006,.34,1.-local.y));','''c=wardrobe*C*(.91+.09*smoothstep(.006,.34,1.-local.y));
  if(passKind==0&&d<36.&&fanStyle.y>.91){
   float phase=mod(info.x+fanStyle.x*27.1,13.7);
   float flash=(1.-smoothstep(.0,.115,phase))*(1.-smoothstep(.018,.055,length(local-vec2(.57,.37))));
   c+=vec3(.58,.64,.72)*flash*(1.-smoothstep(20.,36.,d));
  }''')
# Max 5 flags × (12 cloth quads + pole) + 12 animal quads = 77 quads.
s=s.replace('new Float32Array(10*6*12+10*6*60)','new Float32Array(10*6*77)')
p.write_text(s)
