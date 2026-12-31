"""Use actual signed erosion residuals in the existing terrain vertex facies.
No runtime shader texture fetch/slots/pass or vertex-format changes."""
from pathlib import Path
import sys
src=Path(sys.argv[1]); out=Path(sys.argv[2]); s=src.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b)
rep(' const copy=raw.slice(0),v=new Float32Array(copy),eco=globalThis.WorldEcology;', ''' const copy=raw.slice(0),v=new Float32Array(copy),eco=globalThis.WorldEcology,erosion114=globalThis.RWErosionV114;
 // The once-per-stage copied GPU stream uses the actual signed elevation
 // change, so runoff-darkened incision and sediment fans follow the bake.''')
rep('  v[i+9]=2+at(o,u,t)/255;v[i+10]=2+at(o+1,u,t)/255;v[i+11]=2+.42*rwLocalProbeV111.sample(k,v[i],v[i+1]);','''  let wet=at(o,u,t)/255,rock=at(o+1,u,t)/255;
  const delta=erosion114?.sample(k,v[i],v[i+1])||0;
  const scale=({fir:.55,fin:.70,por:.95,sar:1.10,alp:1.10,swe:.45,ger:.75,wal:.90})[k]||.85;
  const cut=Math.max(0,Math.min(1,-delta/scale)),fan=Math.max(0,Math.min(1,delta/(scale*.65)));
  // Incision: increased exposed mineral and concentrated runoff. Deposition:
  // finer sheltered sediment, reduced exposed rock; snow differs at shader.
  wet=Math.max(0,Math.min(1,wet+(1-wet)*(.60*cut+.16*fan)));
  rock=Math.max(0,Math.min(1,rock+(1-rock)*.84*cut-rock*.30*fan));
  v[i+9]=2+wet;v[i+10]=2+rock;v[i+11]=2+.42*rwLocalProbeV111.sample(k,v[i],v[i+1]);''')
# Real scanned source color reused. Existing V110 wide grass tint overrode much
# of runoff/rock variation; place the rain/dry/snow erosion response after that
# blend so new slope geometry will read from a distance.
rep('  // RW113_WRC_VERGE: the plough/tyre line is a broken physical-width mixture,','''  // V114: use baked (vertex) runoff/mineral classes on the actual eroded slope.
  // The previously blended meadow blanket muted exposed rills at distance.
  // Physical-distance masks keep the authored roadway and close verge clear.
  float rw114Scour=faciesBank*smoothstep(.49,.88,fr)*smoothstep(.50,.88,fw);
  float rw114Fan=faciesBank*smoothstep(.53,.80,fw)*(1.-smoothstep(.16,.62,fr))*(1.-.55*steep);
  ${k==="swe"?`
   vec3 rw114Creek=mix(vec3(.54,.59,.61),vec3(.85,.88,.91),detailLum)*(.89+.20*grain.g);
   c=mix(c,rw114Creek,rw114Scour*.43);
   c=mix(c,vec3(.89,.925,.95)*(.91+.16*coarse),rw114Fan*.24);
  `:k==="alp"||k==="sar"||k==="por"?`
   vec3 rw114Creek=mix(clods*vec3(.86,.84,.78),earth,.40)*(.86+.29*detailLum);
   c=mix(c,rw114Creek,rw114Scour*.58);
   vec3 rw114Silt=mix(earth,soilDetail*vec3(1.04,.91,.72),.54)*(.85+.30*detailLum);
   c=mix(c,rw114Silt,rw114Fan*.41);
  `:`
   vec3 rw114Creek=mix(earth*.73,soilDetail*vec3(.71,.65,.54),.64)*(.84+.28*detailLum);
   c=mix(c,rw114Creek,rw114Scour*.63);
   vec3 rw114Silt=mix(earth,landSample*vec3(.84,.93,.70),.54)*(.88+.24*detailLum);
   c=mix(c,rw114Silt,rw114Fan*.32);
  `}
  // RW113_WRC_VERGE: the plough/tyre line is a broken physical-width mixture,''')
out.write_text(s)
