"""V139 real 35m visual elevation pilot. Pass V138 worker/runtime; output candidate.
Inputs: source DEM sidecar separate from 80m fallback. No road/physics modifications.
"""
from pathlib import Path
import sys
src,dst,base,out=map(Path,sys.argv[1:])
r=src.read_text();old=base.read_text();b=old
def rep(s,a,z):
 assert s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,z)
b=rep(b,"""const visualDEM=data.visualTerrain?openDEM({terrain:data.visualTerrain},course.baseElevation):null;""","""const visualFallback=data.visualTerrain?openDEM({terrain:data.visualTerrain},course.baseElevation):null;
 const fine=data.visualTerrainHighRes;
 let highDEM=null;
 if(fine?.sourceProduct?.startsWith('COP-DEM_GLO-30-DGED')&&fine.resolutionM<=40&&fine.width>1&&fine.height>1&&fine.width*fine.height<=1200000&&fine.coverage>.99){
  try{highDEM=openDEM({terrain:fine},course.baseElevation);}catch(error){highDEM=null;}
 }
 const visualDEM=highDEM||visualFallback;""")
b=rep(b,"""let h=(visualDEM||dem)?.detail(x,y);if(!Number.isFinite(h))return null;
  const warp=""","""let h=(visualDEM||dem)?.detail(x,y);if(!Number.isFinite(h))return null;
  // The verified 35m WorldDEM grid contains actual ravines and crests.
  // Do not add the old invented hillside ridge/fractal displacement on it.
  if(highDEM)return h;
  const warp=""")
b=rep(b,"""return {height,renderHeight,detailHeight,snowBerm,nearest:sp.nearest,sp,dem:!!dem};""","""return {height,renderHeight,detailHeight,snowBerm,nearest:sp.nearest,sp,dem:!!dem,highRes:!!highDEM};""")
# Improve sampling density of the most rugged patches, only with measured
# high-res source. Refuse adjacent 64m inner terrain boundaries, preserve
# stitched edges. Existing 80m path uses unchanged V138 decisions.
b=rep(b,"""const outerN=(a,b)=>{if(nearParents.has(key(a,b)))return 4;const q=parents.get(key(a,b));return q?(q.d<2300||refinedOuter.has(key(a,b))?4:2):1;};""","""const fineOuter=new Set();
 if(terrain.highRes&&mountain){
  const candidates=[];
  for(const p of outer){if(p.d>2300||p.d<900)continue;
   if([[1,0],[-1,0],[0,1],[0,-1]].some(([x,y])=>nearParents.has(key(p.a+x,p.b+y))))continue;
   const X=p.a*256,Y=p.b*256;
   // Measure deviation at 32m midpoints from the existing 64m triangle
   // lattice. Prefer true narrow breaklines, not a synthetic noise score.
   let peak=0,mean=0,n=0;
   for(let j=0;j<4;j++)for(let i=0;i<4;i++){
    const x=X+i*64,y=Y+j*64,h=[terrain.detailHeight(x,y),terrain.detailHeight(x+64,y),terrain.detailHeight(x,y+64),terrain.detailHeight(x+64,y+64)],v=terrain.detailHeight(x+32,y+32);
    if(!h.every(Number.isFinite)||!Number.isFinite(v))continue;
    const dev=Math.abs(v-(h[0]+h[3])*.5);peak=Math.max(peak,dev);mean+=dev;n++;
   }
   const score=peak*.65+mean/Math.max(1,n)*.35;
   if(score>4.2)candidates.push([key(p.a,p.b),score]);
  }
  candidates.sort((a,b)=>b[1]-a[1]);
  // Hard stage length and cell caps hold extra quads to a small budget.
  for(const p of candidates.slice(0,Math.min(96,Math.ceil(N/240),Math.ceil(outer.length*.06))))fineOuter.add(p[0]);
 }
 const outerN=(a,b)=>{if(nearParents.has(key(a,b)))return 4;const q=parents.get(key(a,b));return q?(fineOuter.has(key(a,b))?8:q.d<2300||refinedOuter.has(key(a,b))?4:2):1;};""")
# Diagnostics in renderer statistics only; course metadata remains exact.
b=rep(b,"""dem:terrain.dem,mappedSettlementsV138""","""dem:terrain.dem,highResVisualDEM:terrain.highRes,refinedDSMCells:fineOuter.size,mappedSettlementsV138""")
r=rep(r,old,b)
r=rep(r,"""const cover=sidecarV137(stage,'assets/full-wrc-v136/manifest.json','Land-cover classification');
  const results=await Promise.allSettled([route,houses,visuals,cover]);""","""const cover=sidecarV137(stage,'assets/full-wrc-v136/manifest.json','Land-cover classification');
  const finer=(stage.rallyId==='monte-carlo'||stage.rallyId==='corsica')?sidecarV137(stage,'assets/full-wrc-v139/manifest.json','WorldDEM-30 visual elevation'):null;
  const results=await Promise.allSettled([route,houses,visuals,cover,finer]);""")
r=rep(r,"""const [payload,house,visualTerrain,landCover]=results.map""","""const [payload,house,visualTerrain,landCover,visualTerrainHighRes]=results.map""")
r=rep(r,"""if(visualTerrain)payload.visualTerrain=visualTerrain;
  if(landCover)""","""if(visualTerrain)payload.visualTerrain=visualTerrain;
  if(visualTerrainHighRes)payload.visualTerrainHighRes=visualTerrainHighRes;
  if(landCover)""")
dst.write_text(r,newline='\n');out.write_text(b,newline='\n')
print('V139 pilot generated',len(b))
