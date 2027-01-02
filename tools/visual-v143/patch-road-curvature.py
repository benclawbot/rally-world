#!/usr/bin/env python3
"""Road-wear course curvature, isolated WRC-only pilot. Reuses C.b on Asphalt
vertices: this channel is unused by roadShader. Physical route, UVs and grip
unchanged; CPU original earth.raw intact. One temporary GPU copy if full stage.
"""
from pathlib import Path
import sys,hashlib
def patch(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:80],s.count(a))
  s=s.replace(a,b,1)
 rep('globalThis.RallyWrcSurfaceBufferV65=wrcSurfaceBufferV65;','''globalThis.RallyWrcSurfaceBufferV65=wrcSurfaceBufferV65;
 // RW_PHASE0_CURVATURE_WEAR: preserve original CPU physics buffer and all
 // non-road vertex channels. C.b is not consumed in the Asphalt shader.
 // Signed centreline curvature averaged over a real 16m span, warm roads
 // only. The heading table is sampled every metre including 50m run-in.
 function rwPhase0RoadWearBuffer(raw,stage,course,ranges){
  const base=wrcSurfaceBufferV65(raw,stage);
  if(!Array.isArray(course?.road)||course.road.length<18||!Array.isArray(ranges)||["swe","alp"].includes(stage?.typ))return base;
  // Extremely long courses preserve original render if a second full GPU
  // upload staging buffer would exceed 96 MiB. No ongoing allocation.
  if(base===raw&&raw.byteLength>96*1024*1024)return base;
  const r=course.road,n=r.length,profile=new Float32Array(n);
  for(let i=0;i<n;i++){
   const lo=Math.max(0,i-8),hi=Math.min(n-1,i+8),a=r[lo][3],b=r[hi][3];
   if(!Number.isFinite(a)||!Number.isFinite(b))continue;
   const dh=Math.atan2(Math.sin(b-a),Math.cos(b-a)),curv=dh/Math.max(1,hi-lo);
   // normalize to 16m turn radius, with a dead-zone on near straights.
   profile[i]=Math.sign(curv)*Math.min(1,Math.max(0,(Math.abs(curv)-.006)/.058));
  }
  const copy=base===raw?raw.slice(0):base,v=new Float32Array(copy);
  for(const range of ranges){
   const start=Number(range[1])*12,end=start+Number(range[2])*12;
   if(!Number.isInteger(start)||!Number.isInteger(end)||start<0||end>v.length||start>end)continue;
   for(let i=start;i<end;i+=12){
    if(v[i+11]!==1)continue;
    const j=Math.max(0,Math.min(n-1,Number(v[i+7])+50));
    if(!Number.isFinite(j))continue;
    const k=Math.floor(j),a=j-k;
    v[i+10]=4+profile[k]*(1-a)+profile[Math.min(n-1,k+1)]*a;
   }
  }
  return copy;
 }
 globalThis.RallyPhase0RoadWearBuffer=rwPhase0RoadWearBuffer;''')
 rep('globalThis.RallyWrcSurfaceBufferV65(x,e["course.json"].stage)','globalThis.RallyPhase0RoadWearBuffer(x,e["course.json"].stage,e["course.json"],e["ranges.json"])')
 # Existing material/path blend shifts worn actual tire line slightly
 # toward real turn apex. No extra texture samples, no new stripe.
 rep(' float path=.32*sin(uv.y*.059)+.091*sin(uv.y*.124)+.074*(large.b-.5);',''' float rwCurv=C.b>=2.99?clamp(C.b-4.,-1.,1.):0.;
 float rwApex=.58*rwCurv;
 float path=.32*sin(uv.y*.059)+.091*sin(uv.y*.124)+.074*(large.b-.5)+rwApex;''')
 rep(' float stripe=abs(abs(p.x+.24*path+.18)-1.19+.091*(streak.r-.5));',' float stripe=abs(abs(p.x+.24*(path-rwApex)+.18-rwApex)-1.19+.091*(streak.r-.5));')
 # Existing rut/swept actual material blend: small increased compacted
 # wear where curvature increases tire stress; no extra dark painted strip.
 rep(' float rut=1.-smoothstep(.099,.37,band);\n float swept=1.-smoothstep(.25,.80,band);',''' float rut=(1.-smoothstep(.099,.37+.08*abs(rwCurv),band));
 float swept=(1.-smoothstep(.25,.80+.12*abs(rwCurv),band));''')
 return s
if __name__=='__main__':
 a,b=map(Path,sys.argv[1:]);b.parent.mkdir(parents=True,exist_ok=True);b.write_text(patch(a.read_text()),encoding='utf8',newline='\n');print(hashlib.sha256(b.read_bytes()).hexdigest())
