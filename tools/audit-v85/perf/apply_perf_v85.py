"""Rally World PC frame-pacing patch. Usage: python apply_perf_v85.py input.js output.js.
Anchor-count checked, idempotent rejection. May compose after unrelated patches."""
import sys
from pathlib import Path
p,q=map(Path,sys.argv[1:3]);s=p.read_text()
def rep(a,b,n=1):
 global s
 if s.count(a)!=n:raise SystemExit(f'Perf guard {s.count(a)} != {n}: {a[:135]}')
 s=s.replace(a,b)
# PERF_V85: supplemental ground flora is never a prerequisite to presenting a car/road frame.
rep('drawHolds:0,lateTiles:0,peakTiles:0','drawHolds:0,residentFallbackFrames:0,lateTiles:0,peakTiles:0')
rep('if(missing){pcStat.drawHolds++;pcStat.lateTiles+=missing;return false;}return true;', '''// Terrain, structures, trees and their original distant cards are already resident.
  // The independent detail jobs stay queued. Do not hide the entire render while they finish.
  if(missing){pcStat.residentFallbackFrames++;pcStat.lateTiles+=missing;}return true;''')
rep('if(ready){pcSameTile(t,ready);return ready.patch;}return null;', 'if(ready){pcSameTile(t,ready);return ready.patch;}return t.floraPatch||null;')
rep('const source=pcActive?pcGet(t)?.verge:', 'const source=pcActive?(pcGet(t)?.verge||t.vergeCards):')
# Cache shade/profile and static procedural species resolution per immutable tree.
rep('v=rec.data={g,cs:wide*Math.cos(a),sn:wide*Math.sin(a),high,tint};','''const near=globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g;
      v=rec.data={g,cs:wide*Math.cos(a),sn:wide*Math.sin(a),high,tint,near,
       hi:RallyProcTrees.highGroup(near,p,0,leanWorld),profile:globalThis.RallyFoliageV66.profile(g,p.biome,null),
       card:RallyProcTrees.worldCard(g,p.biome,cfg.cardMeta[g])};''')
rep('const ng=RallyProcTrees.highGroup(globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g,p,pass,leanWorld);','const ng=pass===0?v.hi:v.near;')
rep('const c=RallyProcTrees.worldCard(g,p.biome,cfg.cardMeta[g]);if(c){','const c=v.card;if(c){')
rep('tint,tint,tint,globalThis.RallyFoliageV66.profile(g,p.biome,null),','tint,tint,tint,v.profile,')
rep('const dx=p.x-cx,dz=p.z-cz;if(dx*dx+dz*dz>(treeLimit+.001)**2)continue;\n     const d=Math.hypot(dx,dz);','''const dx=p.x-cx,dz=p.z-cz,sq=dx*dx+dz*dz;if(sq>(treeLimit+.001)**2)continue;
     // Exact LOD/grip/profile predicates are constant here: no root blend above 250m,
     // no solid mesh and full cover until the final fade. Keep original hypot at every boundary.
     const middle=!leanWorld&&sq>251*251&&sq<(treeLimit-201)*(treeLimit-201),d=middle?251:Math.hypot(dx,dz);''')
# Skip the entire ground-group Map/concatenation/hypot work when the projected plant can never
# have a mesh. L1 width bounds hypot from above; keep exact original calculations near all thresholds.
def cover(group,h,w1,w2,phase):
 return f'''const possible=pass===0&&d*(leanWorld?.068:.052)<=Math.max({h}*.87,(Math.abs({w1})+Math.abs({w2}))*.59)+1e-7,
     pg=possible?RallyProcTrees.groundGroup({group},{h},{phase}):-1,pc=pg>=0?RallyProcTrees.coverWeight(d,leanWorld,{h},Math.hypot({w1},{w2})):0;'''
for group,h,a,b,phase in [('ar[j+4]-19','ar[j+6]','ar[j+8]','ar[j+9]','ar[j+13]'),('o.g-19','o.h','o.cs','o.sn','o.phase'),('source[i+11]','source[i+6]','source[i+4]','source[i+5]','source[i+7]')]:
 rep(f'const pg=RallyProcTrees.groundGroup({group},{h},{phase}),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld,{h},Math.hypot({a},{b})):0;',cover(group,h,a,b,phase))
# Centralized bin broad phase: range/frustum rejection of whole parent blocks before per-child
# work. Keep bin order and per-row order untouched for identical depth/alpha behavior.
rep('const plantPlanes=new Float64Array(24);','''const plantPlanes=new Float64Array(24);
 const coverPagesV85=new WeakMap();
 function coverHierarchyV85(p){
  let h=coverPagesV85.get(p);if(h)return h;
  const parents=new Map,ids=new Int16Array(p.bins.length);let i=0;
  for(const b of p.bins){const ix=Math.floor(b.x/128),iz=Math.floor(b.z/128),key=ix+":"+iz;let v=parents.get(key);
   if(!v){v={n:parents.size,box:foliageBox()};parents.set(key,v);}
   foliageAdd(v.box,b.x,b.z,b.lo,26,2,b.hi-b.lo+2);ids[i++]=v.n;
  }
  h={boxes:[...parents.values()].map(v=>v.box),visible:new Uint8Array(parents.size),ids};coverPagesV85.set(p,h);return h;
 }''')
rep('for(const bin of p.bins){\n   const dx=bin.x-cx,dz=bin.z-cz,bd=Math.hypot(dx,dz);\n   if(bd>(pass===3?115:leanWorld?190:pass===1||pass===2?205:small?405:565)+23||\n     planes&&!stage.insidePlant', '''const hierarchy=coverHierarchyV85(p),binDistance=(pass===3?115:leanWorld?190:pass===1||pass===2?205:small?405:565)+23;
  for(let i=0;i<hierarchy.boxes.length;i++){const b=hierarchy.boxes[i],
   xx=Math.max(0,b.lo[0]-cx,cx-b.hi[0]),zz=Math.max(0,b.lo[1]-cz,cz-b.hi[1]);
   hierarchy.visible[i]=xx*xx+zz*zz>(binDistance+.001)**2?0:foliageBounds(b,planes);}
  for(let ib=0;ib<p.bins.length;ib++){const parentStatus=hierarchy.visible[hierarchy.ids[ib]];if(!parentStatus)continue;
   const bin=p.bins[ib],dx=bin.x-cx,dz=bin.z-cz,bd2=dx*dx+dz*dz;
   if(bd2>(binDistance+.001)**2)continue;const bd=Math.hypot(dx,dz);
   if(bd>binDistance||
     parentStatus===1&&planes&&!stage.insidePlant''')
# Actual *presented* timing only: don't reinterpret RAF attempts as successful frames.
rep('const state={frame:[],cpu:[],gpu:[],physics:[],last:0,renderer:', 'const state={frame:[],cpu:[],gpu:[],physics:[],lastPresent:NaN,presented:0,held:0,last:0,renderer:')
rep('if(Number.isFinite(v)&&v>=0&&v<3000){const a=state[key];', "if(Number.isFinite(v)&&v>=0&&(key==='frame'||v<3000)){const a=state[key];")
rep('function snapshot(){const f=median(\'frame\'),s=state.stats||{};return {fps:f>0?1000/f:null,frameMs:f,', """function snapshot(){const samples=state.frame,ms=samples.length?samples.reduce((a,b)=>a+b,0)/samples.length:0,f=median('frame'),p99=pct('frame',.99),s=state.stats||{};return {fps:ms>0?1000/ms:null,frameMs:ms||null,frameMedianMs:f,onePercentLow:p99>0?1000/p99:null,presentedFrames:state.presented,heldFrames:state.held,""")
rep("'P95 '+fmt(q.p95Ms)+' ms | P99 '+fmt(q.p99Ms)+' ms · slow frames '+q.slowFrames","'P95 '+fmt(q.p95Ms)+' ms | P99 '+fmt(q.p99Ms)+' ms · 1% low '+fmt(q.onePercentLow)+' FPS · held '+q.heldFrames")
rep("return{enabled,make,frame(ms){if(enabled)add('frame',ms);},physics(ms)", """return{enabled,make,frame(){/* RAF attempts are not presentations. */},resetPresented(){state.lastPresent=NaN;},present(now,active,shown){
  if(!enabled)return;if(!active||!Number.isFinite(now)||globalThis.document?.hidden){state.lastPresent=NaN;return;}
  if(!shown){state.held++;return;}if(Number.isFinite(state.lastPresent)&&now>state.lastPresent)add('frame',now-state.lastPresent);
  state.lastPresent=now;state.presented++;
 },physics(ms)""")
rep("function hide(){if(wasActive){wasActive=false;start=NaN;", "function hide(){if(typeof RallyPerfV64!=='undefined'&&RallyPerfV64.enabled)RallyPerfV64.resetPresented();if(wasActive){wasActive=false;start=NaN;")
rep("function tick(now,active,renderer,presented=true){\n  if(!enabled", "function tick(now,active,renderer,presented=true){\n  if(typeof RallyPerfV64!=='undefined'&&RallyPerfV64.enabled)RallyPerfV64.present(now,active,presented);\n  if(!enabled")
# Remove redundant RAF reporting without changing the physics accumulator.
s=s.replace('if(RallyPerfV64.enabled)RallyPerfV64.frame(elapsed*1000);','')
# First-use warm: real driver pass including dash/mipmaps and mirror while loader still covers canvas.
rep('return{prewarmDamage,installWorldCar:worldMode?', '''function prewarmCameraV85(driver,initial,behind){
 // One interior draw warms shader variants, dashboard map and mirrors; no RAF, no gameplay ticks.
 // The boot overlay is opaque. Restore the requested camera and reset history before exposing canvas.
 if(!driver||!initial||s||o)return false;
 const oldDriver=driver.replayReset,oldInitial=initial.replayReset;
 try{if(behind&&!behind.fp&&!behind.chase)captureCabin(behind);driver.replayReset=true;js(driver);initial.replayReset=true;js(initial);return true;}
 finally{driver.replayReset=oldDriver;initial.replayReset=oldInitial;}
}
return{prewarmDamage,prewarmCameraV85,installWorldCar:worldMode?''')
rep('Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));Et.paint(bootFrame);progress(100,"Ready to drive");await yieldPaint();','''Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));progress(97,"Warming cockpit, mirrors and dashboard…");await yieldPaint();
  if(!Et.prewarmCameraV85(T.frame(innerWidth/innerHeight,"driver"),bootFrame,T.frame(innerWidth/innerHeight,false)))Et.paint(bootFrame);
  progress(100,"Ready to drive");await yieldPaint();'''.replace('frame(innerWidth/innerHeight,"driver")','frame(innerWidth/innerHeight,true)'))
rep('if(!worldBoot){progress(96,"Preparing vehicle shaders…");await yieldPaint();Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));}', '''if(!worldBoot){progress(94,"Preparing vehicle shaders…");await yieldPaint();Et.prewarmDamage(T.frame(innerWidth/innerHeight,"chase"));
  progress(98,"Warming cockpit, mirrors and dashboard…");await yieldPaint();Et.prewarmCameraV85(T.frame(innerWidth/innerHeight,true),T.frame(innerWidth/innerHeight,ze),T.frame(innerWidth/innerHeight,false));}''')
# A coherent prior six-face probe already exists; prefer deferring one optional face when a shadow
# refresh occurred on the same frame. Never delay initial capture, a hard cut or beyond a short bound.
rep('let center=null,lastSun=null;const shadowScratch=', 'let shadowGenerationV85=0,center=null,lastSun=null;const shadowScratch=')
rep('center=eye.slice(0,3);\n  // Quantise','shadowGenerationV85++;center=eye.slice(0,3);\n  // Quantise')
rep('return {update,matrix};\n}', 'return {update,matrix,get generationV85(){return shadowGenerationV85;}};\n}')
rep('let probeWorked=false,lastLakeCapture=-Infinity;', 'let probeWorked=false,lastLakeCapture=-Infinity,lastProbeFaceV85=-Infinity,shadowChangedV85=false;')
rep('solar.update(x);\n const cut=', 'const priorShadowV85=solar.generationV85;solar.update(x);shadowChangedV85=priorShadowV85!==solar.generationV85;\n const cut=')
rep('const refresh=cut||(!worldMode||!worldRender.stats.streamWork||x.t-(worldPublished??x.t)>.55)&&Bn%stride===0&&', 'const refresh=cut||(!worldMode||!shadowChangedV85||x.t-lastProbeFaceV85>.11)&&(!worldMode||!worldRender.stats.streamWork||x.t-(worldPublished??x.t)>.55)&&Bn%stride===0&&')
rep('if(refresh){\n probeWorked=true;', 'if(refresh){\n lastProbeFaceV85=x.t;probeWorked=true;')
q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s)
