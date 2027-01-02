"""V143 relocation worker reuse. Exact existing geometry reuse, no LOD or physics changes."""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3]);s=a.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,old[:120]
 s=s.replace(old,new)
# Keep scheduler's exact original geometry tier flags. Only omit data already
# present in the renderer retained tile or PC decoration cache.
rep('needTerrain:true,needRoad:true}})),byKey=new Map(tasks.map', 'needTerrain:q[4]?.needTerrain!==false,needRoad:q[4]?.needRoad!==false,...(q[4]?.decor===false?{decor:false}:{}),...(q[4]?.decorOnly===true?{decorOnly:true}:{})}})),byKey=new Map(tasks.map')
rep('canonicalV97=pending.slice(),pool=bootWorkerV95=globalThis.WorldGeometryWorkersV64?.start(canonicalV97,{', '''canonicalV97=pending.slice(),reuseV143={terrain:0,road:0,objects:0,decor:0},requestsV143=canonicalV97.map(q=>{
   const [distance,ix,iz,detail]=q,key=tileKey(ix,iz),old=tiles.get(key);
   if(!old)return q;
   const full=distance<1450,fine=distance<630,flora=distance<(small?1775:2180);
   const needTerrain=old.step!==detail,needRoad=false,decor=!(pcActive&&pcReady.has(key));
   // Existing loadSteps only rebuilds object buffers when these exact worker
   // flags change; terrain-only promotions do not consume objectPack/features.
   const decorOnly=old.full===full&&old.fine===fine&&old.flora===flora;
   if(!needTerrain)reuseV143.terrain++;reuseV143.road++;if(decorOnly)reuseV143.objects++;if(!decor)reuseV143.decor++;
   return [...q,{needTerrain,needRoad,decor,decorOnly}];
  }),pool=bootWorkerV95=globalThis.WorldGeometryWorkersV64?.start(requestsV143,{''')
rep('residentRadius:baseResident+370,guardBeyondBucket:(baseResident+370)-(farRadius+TILE+9)};', 'residentRadius:baseResident+370,guardBeyondBucket:(baseResident+370)-(farRadius+TILE+9),reusedV143:reuseV143};')
b.write_text(s)
