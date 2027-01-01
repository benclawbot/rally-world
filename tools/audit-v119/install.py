from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
base=Path(sys.argv[1]) if len(sys.argv)>1 else R/'dist/rally-v118-base.js';target=Path(sys.argv[2]) if len(sys.argv)>2 else R/'dist/rally.js';s=base.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a));s=s.replace(a,b)
module=(R/'tools/audit-v119/forest-hlod.js').read_text()
replace('var RallyProcTrees=(()=>{',module+'\nvar RallyProcTrees=(()=>{')
replace('[L,E]=RallyProcTrees.shader(x,L,E,worldMode,e["course.json"]?.stage?.typ);[L,E]=RallyAirBudgetV111.shade', '[L,E]=RallyProcTrees.shader(x,L,E,worldMode,e["course.json"]?.stage?.typ);if(RallyProcTrees.enabled)[L,E]=RallyForestHLOD.shader(x,L,E);[L,E]=RallyAirBudgetV111.shade')
# Additional coarse parent bins reduce per-bin frustum work for all view
# modes, even when no aggregate geometry is appropriate.
replace('function foliageTreePackets(source){let t=foliageTreeCache.get(source);if(t)return t;const bins=new Map,rows=[],all=foliageBox();','function foliageTreePackets(source){let t=foliageTreeCache.get(source);if(t)return t;const bins=new Map,parents=new Map,rows=[],all=foliageBox();')
replace('if(!b){b=foliageBox();bins.set(key,b);}foliageAdd(b,p.x,p.z,p.y,12,2,35);foliageAdd(all,p.x,p.z,p.y,12,2,35);const rec={p,b,data:null};','if(!b){b=foliageBox();bins.set(key,b);const pk=Math.floor(p.x/128)+":"+Math.floor(p.z/128);let parent=parents.get(pk);if(!parent){parent=foliageBox();parents.set(pk,parent);}b.parent=parent;}foliageAdd(b,p.x,p.z,p.y,12,2,35);foliageAdd(b.parent,p.x,p.z,p.y,12,2,35);foliageAdd(all,p.x,p.z,p.y,12,2,35);const rec={p,b,data:null};')
replace('t={bins:[...bins.values()],rows,all};foliageTreeCache.set(source,t);return t;}','t={bins:[...bins.values()],parents:[...parents.values()],rows,all};foliageTreeCache.set(source,t);return t;}')
# Exact existing data assembly factors (positions, dimensions, material colors).
a='''     let v=rec.data;if(!v){const crown=eco?(p.crown??=eco.canopy(p,p.biome)):null,g=crown?.group??p.group,a=p.heading,s=p.scale,wide=s*(crown?.width??1),high=s*(crown?.height??1),tint=p.tint*(crown?.tint??1);const near=globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g;
      v=rec.data={g,cs:wide*Math.cos(a),sn:wide*Math.sin(a),high,tint,near,
       hi:RallyProcTrees.highGroup(near,p,0,leanWorld),profile:globalThis.RallyFoliageV66.profile(g,p.biome,null),
       card:RallyProcTrees.worldCard(g,p.biome,cfg.cardMeta[g])};}'''
assert s.count(a)==1
replace(a,'''     const v=worldTreeDataV119(rec,cfg,eco);''')
replace(' const configuredPlantVAOs=new Set;', ''' const configuredPlantVAOs=new Set;
 function worldTreeDataV119(rec,cfg,eco){if(rec.data)return rec.data;const p=rec.p,crown=eco?(p.crown??=eco.canopy(p,p.biome)):null,g=crown?.group??p.group,a=p.heading,s=p.scale,wide=s*(crown?.width??1),high=s*(crown?.height??1),tint=p.tint*(crown?.tint??1),near=globalThis.RallyNaturalTrees?.nearGroup(g,p.biome)??g;
  return rec.data={g,cs:wide*Math.cos(a),sn:wide*Math.sin(a),high,tint,near,hi:RallyProcTrees.highGroup(near,p,0,leanWorld),profile:globalThis.RallyFoliageV66.profile(g,p.biome,null),card:RallyProcTrees.worldCard(g,p.biome,cfg.cardMeta[g])};}
 function* worldForestV119(packet,cfg,eco){const roots=[];let scanned=0;
  for(const rec of packet.rows){if(scanned++&&scanned%64===0)yield;const p=rec.p,v=worldTreeDataV119(rec,cfg,eco),c=v.card;if(!c||v.g>=10||p.biome==='desert'||p.biome==='canyon')continue;const r=c[0]*Math.hypot(v.cs,v.sn),h=c[1]*v.high,z=c[2]*v.high;if(r<.5||h<2)continue;
   const q=rec.hlod=RallyForestHLOD.record(p.x,p.z,p.y,r,h,z,v.g,[v.tint,v.tint,v.tint]);q.rank=rec.rank??0;q.keeper=rec===rec.b.keeper;roots.push(q);}
  // Entire proxy AABB must clear every road/shoulder. The exact nearest
  // road query is the same as existing ecological placement. No canopy
  // volume can bridge a drivable lane or fill an actual lake.
  const clear=(b,x,z)=>{const r=.5*Math.hypot(b[3]-b[0],b[4]-b[1]),road=world.nearestRoad(x,z,r+25);
   if(road&&road.distance<r+(road.width||road.edge?.width||8)*.5+7)return false;
   for(const [u,v] of [[x,z],[b[0],b[1]],[b[0],b[4]],[b[3],b[1]],[b[3],b[4]],[x,b[1]],[x,b[4]],[b[0],z],[b[3],z]])if(world.lakeAt?.(u,v)?.water)return false;return true;};
  return yield* RallyForestHLOD.buildSteps(roots,clear,64,128);
 }''')
replace('crowns:stream(16),brush:stream(16),blades:stream(16),cpu:', 'crowns:stream(16),brush:stream(16),blades:stream(16),proxy:stream(16),cpu:')
replace('const groups=plantStreams.groups,cards=plantStreams.crowns,shrubs=plantStreams.brush,vergeCards=plantStreams.blades;', 'const groups=plantStreams.groups,cards=plantStreams.crowns,shrubs=plantStreams.brush,vergeCards=plantStreams.blades,proxies=plantStreams.proxy;')
replace('cards.length=shrubs.length=vergeCards.length=0;', 'cards.length=shrubs.length=vergeCards.length=proxies.length=0;let hlodBuilds=0;const hlodStats={proxies:0,roots:0,fullRoots:0,proxyTriangles:0,candidates:0,parents:0,leaves:0,coarseParentTests:0,coarseBinTests:0,coarseBinSaved:0};')
replace('''   if(status){for(const b of packet.bins)b.status=RallyRootRangeV108(cx,cz,b.lo[0],b.lo[1],b.hi[0],b.hi[1],treeLimit)?0:status===2?2:foliageBounds(b,planes);
    for(const rec of packet.rows){''','''   if(status){let useHLOD=null;
    if(pass===0&&RallyProcTrees.enabled&&td>380&&td<treeLimit+182){
     // Bounded one-time work: at most one streamed root packet built per
     // main frame. Until it is ready, the original individual trees remain.
     if(!packet.hlod&&hlodBuilds<1&&td>=500){packet.hlodTask??=worldForestV119(packet,cfg,eco);hlodBuilds++;
      const deadline=foliageClock()+1.5;for(let step=0;step<4;step++){const next=packet.hlodTask.next();if(next.done){packet.hlod=next.value;packet.hlod.age=0;packet.hlodTask=null;break;}if(foliageClock()>deadline)break;}}
     if(packet.hlod){useHLOD=packet.hlod;useHLOD.age=Math.min(16,(useHLOD.age||0)+1);
      const st=RallyForestHLOD.select(useHLOD,{matrix,planes,eye:[cx,cz,frame.eye[2]],height:(Number.isFinite(gl.drawingBufferHeight)&&gl.drawingBufferHeight>0?gl.drawingBufferHeight:Number(globalThis.innerHeight)||1080),limit:treeLimit,fade:small?170:200,ramp:useHLOD.age/16,canUse:n=>{if(!leanWorld)return true;let survivors=0;for(const q of n.rows){const d=Math.hypot(q.x-cx,q.y-cz);if(d>=treeLimit)continue;if(q.keeper||q.rank<=.15||1-ease((d-(134+670*((1-q.rank)/.85)**2))/58)>.025)survivors++;}return survivors>=12;},draw:a=>proxies.push(...a)});for(const k in hlodStats)hlodStats[k]+=st[k]||0;}
    }
    for(const parent of packet.parents){hlodStats.coarseParentTests++;parent.status=RallyRootRangeV108(cx,cz,parent.lo[0],parent.lo[1],parent.hi[0],parent.hi[1],treeLimit)?0:status===2?2:foliageBounds(parent,planes);}
    for(const b of packet.bins){const ps=b.parent.status;if(!ps||RallyRootRangeV108(cx,cz,b.lo[0],b.lo[1],b.hi[0],b.hi[1],treeLimit)){b.status=0;hlodStats.coarseBinSaved++;}else if(ps===2){b.status=2;hlodStats.coarseBinSaved++;}else{hlodStats.coarseBinTests++;b.status=foliageBounds(b,planes);}}
    for(const rec of packet.rows){''')
replace('const {p,b}=rec;if(!b.status)continue;', 'const {p,b}=rec;if(!b.status)continue;const hlodMin=useHLOD?RallyForestHLOD.threshold(useHLOD,rec.hlod):0;if(hlodMin>=16)continue;')
replace('cards.push(p.x,p.z,base,0,cs,sn,high,1,tint,tint,tint,v.profile,c[0],c[1],c[2],g+.25*cover*lowCover);','cards.push(p.x,p.z,base,hlodMin?-10000-hlodMin:0,cs,sn,high,1,tint,tint,tint,v.profile,c[0],c[1],c[2],g+.25*cover*lowCover);')
replace('const streams=plantStreams.streams;streams[0]=cards;streams[1]=shrubs;streams[2]=vergeCards;', 'const streams=plantStreams.streams;streams[0]=cards;streams[1]=shrubs;streams[2]=vergeCards;streams[3]=proxies;')
replace('let floatCount=cards.length+shrubs.length+vergeCards.length;', 'let floatCount=cards.length+shrubs.length+vergeCards.length+proxies.length;')
replace('streams[i+3]=groups[i];floatCount', 'streams[i+4]=groups[i];floatCount')
replace('streams.length=groups.length+3;', 'streams.length=groups.length+4;')
replace('if(card&&(cards.length||shrubs.length||vergeCards.length)){','if(card&&(cards.length||shrubs.length||vergeCards.length||proxies.length)){')
replace('for(let i=0;i<3;i++){const a=streams[i];if(!a.length)continue;attributes(cfg.cardVAO,4,64,offsets[i]);gl.drawArraysInstanced(i===0||i===1&&RallyProcTrees.enabled?gl.TRIANGLES:gl.TRIANGLE_STRIP,0,i===0?(RallyProcTrees.enabled?6:leanWorld?12:pass===0?(small?36:48):24):i===1?(RallyProcTrees.enabled?6:10):4,a.length/16);drawCount++;}', 'for(let i=0;i<4;i++){const a=streams[i];if(!a.length)continue;attributes(cfg.cardVAO,4,64,offsets[i]);gl.drawArraysInstanced(i===3||i===0||i===1&&RallyProcTrees.enabled?gl.TRIANGLES:gl.TRIANGLE_STRIP,0,i===3?RallyForestHLOD.VERTICES:i===0?(RallyProcTrees.enabled?6:leanWorld?12:pass===0?(small?36:48):24):i===1?(RallyProcTrees.enabled?6:10):4,a.length/16);drawCount++;}')
replace('attributes(cfg.plantVAO,3,48,offsets[i+3]);','attributes(cfg.plantVAO,3,48,offsets[i+4]);')
replace('horizonRadius:occlusion?horizonRadius:0};','horizonRadius:occlusion?horizonRadius:0,hlod:hlodStats};')
replace('const {g,cs,sn,high,tint}=v,model=pass===3?1:pass===1?0:leanWorld?1-ease((d-35)/16):1-ease((d-(small?71:90))/(small?69:84));', 'const {g,cs,sn,high,tint}=v,oldModel=pass===3?1:pass===1?0:leanWorld?1-ease((d-35)/16):1-ease((d-(small?71:90))/(small?69:84)),model=pass===0&&!leanWorld&&v.card?Math.min(oldModel,RallyForestHLOD.modelWeight(p.x,p.z,base,v.card[0]*Math.hypot(cs,sn),v.card[1]*high,matrix,(Number.isFinite(gl.drawingBufferHeight)&&gl.drawingBufferHeight>0?gl.drawingBufferHeight:Number(globalThis.innerHeight)||1080),d)):oldModel;')
# Stage: actual static rooted trees; shadows/reflection passes unmodified.
replace('const plantBounds=Je.map((W,A)=>{', '''const stageForestV119=!worldMode&&RallyProcTrees.enabled?RallyForestHLOD.stage(Je,fixedTrees,Ke,e["course.json"],["swe","alp"].includes(e["course.json"]?.stage?.typ)?"cold":["por","sar"].includes(e["course.json"]?.stage?.typ)?"dry":"warm"):null;
const stageExtendV119=lowOptics&&GraphicsSettings.level()===3;let stageProxyRowsV119=new Float32Array(1024),stageProxyLengthV119=0;const stageMeshBandsV119=new Uint8Array(3000);
const plantBounds=Je.map((W,A)=>{''')
replace('let R=0,P=0,treeCards=0,crownCards=0;\n for(let A=0;A<Je.length;A++){','''let R=0,P=0,treeCards=0,crownCards=0;
 stageProxyLengthV119=0;
 const stageHierarchy=E===0&&stageForestV119?.h;
 if(stageHierarchy){const st=RallyForestHLOD.select(stageHierarchy,{matrix:L,planes:visible,eye:x.eye,height:renderH||lt||1080,limit:lowOptics?(stageExtendV119?1200:320):Infinity,fade:lowOptics?(stageExtendV119?170:61):0,draw:a=>{if(stageProxyLengthV119+16>stageProxyRowsV119.length){const n=new Float32Array(stageProxyRowsV119.length*2);n.set(stageProxyRowsV119);stageProxyRowsV119=n;}stageProxyRowsV119.set(a,stageProxyLengthV119);stageProxyLengthV119+=16;}});
 globalThis.rallyStageForestHLODV119=st;}
 const hStats=stageHierarchy?globalThis.rallyStageForestHLODV119:null;if(hStats)Object.assign(hStats,{pageTests:0,fineTests:0,fineSkipped:0,projectedMeshCards:0,projectedMeshSaved:0});
 for(let A=0;A<Je.length;A++){''')
replace('const range=RallyProcTrees.isCover(A)?far:limited&&(!stable||!fixed||lowOptics)?(stable&&fixed&&lowOptics?Math.max(far,115):far):Infinity;','const range=stageHierarchy&&A<10&&stageExtendV119?1200:RallyProcTrees.isCover(A)?far:limited&&(!stable||!fixed||lowOptics)?(stable&&fixed&&lowOptics?Math.max(far,115):far):Infinity;')
replace('if(!RallyStage.insideLandscape(page,visible))continue;\n   e:for(let K=begin;K<end;K+=12){','const pageState=RallyForestHLOD.pageClass(page,visible);if(hStats)hStats.pageTests++;if(!pageState)continue;\n   e:for(let K=begin;K<end;K+=12){')
replace('if(!RallyStage.insidePlant(visible,jt,ut,nr,sizes[j],sizes[j+2],sizes[j+1]))continue e;','if(pageState===1){if(hStats)hStats.fineTests++;if(!RallyStage.insidePlant(visible,jt,ut,nr,sizes[j],sizes[j+2],sizes[j+1]))continue e;}else if(hStats)hStats.fineSkipped++;')
replace('if(E===1||Gn>=far*far||!RallyStage.insidePlant(visible,jt,ut,nr,sizes[K/4],sizes[K/4+2],sizes[K/4+1]))continue;','if(E===1||Gn>=far*far)continue;if(pageState===1){if(hStats)hStats.fineTests++;if(!RallyStage.insidePlant(visible,jt,ut,nr,sizes[K/4],sizes[K/4+2],sizes[K/4+1]))continue;}else if(hStats)hStats.fineSkipped++;')
replace('if(limited&&model===0&&Gn>=far*far)continue;','const patchRange=stageHierarchy&&stageExtendV119&&A<10&&RallyForestHLOD.hasProxy(stageForestV119.look[A]?.[K/12])?1200:far;\n    if(limited&&model===0&&Gn>=patchRange*patchRange)continue;')
replace('const alpha=limited?RallyStage.coverage(Math.sqrt(Gn),fadeStart,far):1;','const alpha=limited?RallyStage.coverage(Math.sqrt(Gn),patchRange===far?fadeStart:patchRange-170,patchRange):1;')
replace('''    const model=stable&&(!lowOptics||Gn<115*115)?fixedTrees[A][K/12]:0;
    if(RallyProcTrees.isCover(A)){''','''    const originalModel=stable&&(!lowOptics||Gn<115*115)?fixedTrees[A][K/12]:0;
    let model=originalModel,meshBand=16;
    if(stable&&A<10&&RallyProcTrees.enabled&&originalModel){
     const d=Math.sqrt(Gn),r=card[0]*Math.hypot(W[K+4],W[K+5]),h=card[1]*W[K+6],w=RallyForestHLOD.modelWeight(jt,ut,nr,r,h,L,renderH||lt||1080,d);
     // Preserve low-tier's existing last mesh distance with a fade before
     // the boundary rather than a discontinuous 115m model/card swap.
     meshBand=Math.round(16*Math.min(w,lowOptics?RallyStage.coverage(d,95,115):1));if(!meshBand){model=0;if(hStats)hStats.projectedMeshSaved++;}if(meshBand<16&&hStats)hStats.projectedMeshCards++;
    }
    const hMin=stageHierarchy&&A<10&&!originalModel?RallyForestHLOD.threshold(stageHierarchy,stageForestV119.look[A]?.[K/12]):0;
    if(hMin>=16)continue;
    if(RallyProcTrees.isCover(A)){''')
replace('''     for(let re=0;re<12;re++)Pe[P++]=W[K+re];
     if(A<10)Pe[P-1]=''', '''     for(let re=0;re<12;re++)Pe[P++]=re===3&&(hMin||meshBand<16)?-10000-Math.max(hMin,meshBand<16?meshBand:0):W[K+re];
     if(A<10)Pe[P-1]=''')
replace('if(stable?model===0:true){','if(stable?model===0||meshBand<16:true){')
replace('if(A<19)treeCards++;if(A<10)crownCards++;continue;','if(A<19)treeCards++;if(A<10)crownCards++;if(!stable||model===0)continue;')
replace('if(model<2){Oi[zi++]=K;continue}\n    for(let re=0;re<12;re++)we[R++]=W[K+re];','if(model<2){Oi[zi]=K;stageMeshBandsV119[zi++]=meshBand;continue}\n    for(let re=0;re<12;re++)we[R++]=re===3&&meshBand<16?-10000-meshBand:W[K+re];')
replace('for(let K=0;K<zi;K++)for(let jt=Oi[K],ut=0;ut<12;ut++)we[R++]=W[jt+ut];','for(let K=0;K<zi;K++)for(let jt=Oi[K],ut=0;ut<12;ut++)we[R++]=ut===3&&stageMeshBandsV119[K]<16?-10000-stageMeshBandsV119[K]:W[jt+ut];')
replace(''' if(P>0&&(t.useProgram(b.p),M(b.u.vp,L),t.uniform1i(b.u.passKind,E),t.bindVertexArray(qt),t.bindBuffer(w,Yt),t.bufferSubData(w,0,Pe,0,P),(()=>{''',''' const originalCardFloats=P;
 if(stageProxyLengthV119){if(P+stageProxyLengthV119>Pe.length){const n=new Float32Array((P+stageProxyLengthV119)*2);n.set(Pe);Pe=n;t.bindBuffer(w,Yt);t.bufferData(w,Pe.byteLength,t.DYNAMIC_DRAW);}Pe.set(stageProxyRowsV119.subarray(0,stageProxyLengthV119),P);P+=stageProxyLengthV119;}
 if(P>0&&(t.useProgram(b.p),M(b.u.vp,L),t.uniform1i(b.u.passKind,E),t.bindVertexArray(qt),t.bindBuffer(w,Yt),t.bufferSubData(w,0,Pe,0,P),(()=>{''')
replace('if(P/16>treeCards){bindCard(treeCards*64);t.drawArraysInstanced(t.TRIANGLE_STRIP,0,4,P/16-treeCards);}', 'if(originalCardFloats/16>treeCards){bindCard(treeCards*64);t.drawArraysInstanced(t.TRIANGLE_STRIP,0,4,originalCardFloats/16-treeCards);}if(stageProxyLengthV119){bindCard(originalCardFloats*4);t.drawArraysInstanced(t.TRIANGLES,0,RallyForestHLOD.VERTICES,stageProxyLengthV119/16);}')
target.write_text(s)
