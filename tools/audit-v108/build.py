"""Exact V107 -> V108 visibility, draw batching and heap-churn pass."""
from pathlib import Path
import hashlib, re
root=Path(__file__).resolve().parents[2]
d=root/'dist'
base=d/'rally-9244ac61e9379782.js'
raw=base.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='9244ac61e9379782c7f1bdf68287a0e19d70e19ef1f088f57c5f91f2f1c0b3ac'
s=raw.decode()
def swap(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:100])
 s=s.replace(a,b,1)
# Source-level tree shaking of the superseded, unreferenced close-budget policy.
assert len(re.findall(r'\bplanCloseBudget\b',s))==1
a=s.index('function planCloseBudget(')
b=s.index('const CAP=[585420,348072]',a)
s=s[:a]+s[b:]
# Shared broadphase. Bounds are ROOT positions, not the expanded visible
# silhouette. Range comparisons can only reject roots rejected individually.
swap("(()=>{\nconst rallyGeometryWorkerFileV85=", """(()=>{
// V108: lower distance bound for exact root-range rejection. Non-finite
// data fails open, and the margin protects floating-point boundary cases.
const RallyRootRangeV108=(x,z,minX,minZ,maxX,maxZ,range)=>{
 const dx=Math.max(0,minX-x,x-maxX),dz=Math.max(0,minZ-z,z-maxZ);
 return dx*dx+dz*dz>(range+.002)*(range+.002);
};
const rallyGeometryWorkerFileV85=""")
# Reusable calls, original visible index ranges and primitive order.
swap("const pagesV69=new Map(),activePagesV69=[],otherMeshesV69=[];","""const pagesV69=new Map(),activePagesV69=[],otherMeshesV69=[];
 // Optional multi-draw: every terrain page still owns its original VAO and
 // only the contiguous, individually visible slots may be submitted.
 const pageMultiV108=gl.getExtension?.('WEBGL_multi_draw');
 const pageCountsV108=new Int32Array(16),pageOffsetsV108=new Int32Array(16);
 let pageRangesV108=0;""")
swap("""   let calls=0;
   for(const p of activePagesV69){
    const mask=p.visible&p.live;gl.bindVertexArray(p.vao);
    for(let i=0;i<16;){if(!(mask&(1<<i))){i++;continue;}const first=i++;while(i<16&&(mask&(1<<i)))i++;
     gl.drawElements(gl.TRIANGLES,(i-first)*p.count,p.type,first*p.count*p.ibytes);calls++;}
    p.visible=0;
   }""","""   let calls=0;pageRangesV108=0;
   for(const p of activePagesV69){
    const mask=p.visible&p.live;gl.bindVertexArray(p.vao);let n=0;
    for(let i=0;i<16;){if(!(mask&(1<<i))){i++;continue;}const first=i++;while(i<16&&(mask&(1<<i)))i++;
     pageCountsV108[n]=(i-first)*p.count;pageOffsetsV108[n++]=first*p.count*p.ibytes;}
    pageRangesV108+=n;
    if(n>1&&pageMultiV108?.multiDrawElementsWEBGL){
     pageMultiV108.multiDrawElementsWEBGL(gl.TRIANGLES,pageCountsV108,0,p.type,pageOffsetsV108,0,n);calls++;
    }else for(let i=0;i<n;i++){gl.drawElements(gl.TRIANGLES,pageCountsV108[i],p.type,pageOffsetsV108[i]);calls++;}
    p.visible=0;
   }""")
swap("if(pass===0)stats.lowPages.mainPageDraws=batches;","if(pass===0){stats.lowPages.mainPageDraws=batches;stats.lowPages.mainPageRanges=pageRangesV108;}")
# No per-tile temporary mesh-array allocation for all main, shadow and reflection passes.
swap("for(const t of bucket){for(const m of [t.terrain,t.road,t.objects])if(m&&(!planes||stage.insideLandscape(m.bounds,planes))){","for(const t of bucket){for(let part=0;part<3;part++){const m=part===0?t.terrain:part===1?t.road:t.objects;if(m&&(!planes||stage.insideLandscape(m.bounds,planes))){")
swap("m.indexType,0);stats.draws++;}}}\n if(leanWorld){","m.indexType,0);stats.draws++;}}}}\n if(leanWorld){")
# Skip entire tree/roadside vegetation bins beyond already-existing LOD range.
swap("if(status){for(const b of packet.bins)b.status=status===2?2:foliageBounds(b,planes);","if(status){for(const b of packet.bins)b.status=RallyRootRangeV108(cx,cz,b.lo[0],b.lo[1],b.hi[0],b.hi[1],treeLimit)?0:status===2?2:foliageBounds(b,planes);")
swap("for(const b of packet.bins)b.status=status===2?2:foliageBounds(b,planes);\n   for(const rec of packet.rows)","for(const b of packet.bins)b.status=RallyRootRangeV108(cx,cz,b.lo[0],b.lo[1],b.hi[0],b.hi[1],far)?0:status===2?2:foliageBounds(b,planes);\n   for(const rec of packet.rows)")
# WRC foliage page root bounds, permanent fixed-model flags. Keep readyPlants
# exactly as before: only draw candidate work is pruned. Nonlimited main
# foliage remains unbounded; fixed models keep their old range (including
# unrestricted fixed models on high-quality stages).
swap(""" const pages=rootPages[A].map(([begin,end,bx,by,Bx,By,bz,Bz,bxy,bsz])=>
  [begin,end,bx-rScale*bxy,by-rScale*bxy,bz+bsz*lo,Bx+rScale*bxy,By+rScale*bxy,Bz+bsz*hi]);""",""" const pages=rootPages[A].map(([begin,end,bx,by,Bx,By,bz,Bz,bxy,bsz])=>{
  const page=[begin,end,bx-rScale*bxy,by-rScale*bxy,bz+bsz*lo,Bx+rScale*bxy,By+rScale*bxy,Bz+bsz*hi];
  let fixed=false;
  for(let i=begin/12;i<end/12;i++)if(fixedTrees[A][i]){fixed=true;break;}
  page.rootV108=[bx,by,Bx,By,fixed];return page;
 });""")
swap("""   if(!RallyStage.insideLandscape(page,visible))continue;
   e:for(let K=begin;K<end;K+=12){""","""   const [bx,by,Bx,By,fixed]=page.rootV108;
   const range=RallyProcTrees.isCover(A)?far:limited&&(!stable||!fixed||lowOptics)?(stable&&fixed&&lowOptics?Math.max(far,115):far):Infinity;
   if(RallyRootRangeV108(x.eye[0],x.eye[1],bx,by,Bx,By,range))continue;
   if(!RallyStage.insideLandscape(page,visible))continue;
   e:for(let K=begin;K<end;K+=12){""")
# Reuse scratch texture/vegetation stream descriptors. No change in bytes,
# order, source arrays, shader, client texture slots or draw counts.
swap("""const plantStreams={groups:Array.from({length:26},()=>stream(12)),crowns:stream(16),brush:stream(16),blades:stream(16),cpu:new Float32Array(32768),allocation:0};""","""const plantStreams={groups:Array.from({length:26},()=>stream(12)),crowns:stream(16),brush:stream(16),blades:stream(16),cpu:new Float32Array(32768),allocation:0,streams:[],offsets:[]};""")
swap(""" const streams=[cards,shrubs,vergeCards,...groups],floatCount=streams.reduce((n,a)=>n+a.length,0);""",""" const streams=plantStreams.streams;streams[0]=cards;streams[1]=shrubs;streams[2]=vergeCards;
 let floatCount=cards.length+shrubs.length+vergeCards.length;
 for(let i=0;i<groups.length;i++){streams[i+3]=groups[i];floatCount+=groups[i].length;}
 streams.length=groups.length+3;""")
swap(""" let at=0;const offsets=[];for(const a of streams){offsets.push(at*4);if(a.length)cpu.set(a.data.subarray(0,a.length),at);at+=a.length;}""",""" let at=0;const offsets=plantStreams.offsets;for(let i=0;i<streams.length;i++){const a=streams[i];offsets[i]=at*4;if(a.length)cpu.set(a.data.subarray(0,a.length),at);at+=a.length;}""")
# Reuse the foliage scan list and row records (bounded by the resident tile
# high-water mark); only live slots are visited by current frame passes.
swap("let foliageTiles=null;","let foliageTiles=null;const foliageTileListV108=[],foliageTilePoolV108=[];")
swap("function foliageFrameTiles(){if(foliageTiles)return foliageTiles;foliageTiles=[];","function foliageFrameTiles(){if(foliageTiles)return foliageTiles;foliageTiles=foliageTileListV108;foliageTiles.length=0;")
swap("if(td<=(small?1680:2070))foliageTiles.push({t,td});","if(td<=(small?1680:2070)){const i=foliageTiles.length,row=foliageTilePoolV108[i]??=( {t:null,td:0} );row.t=t;row.td=td;foliageTiles.push(row);}")
swap("}return foliageTiles;}","}for(let i=foliageTiles.length;i<foliageTilePoolV108.length;i++)foliageTilePoolV108[i].t=null;return foliageTiles;}")
# Exact source identity for all immutable historical clients.
digest=hashlib.sha256(s.encode()).hexdigest()
entry='rally-'+digest[:16]+'.js'
(d/'rally.js').write_text(s)
(d/entry).write_text(s)
html=(d/'index.html').read_text()
assert html.count('Rally World V107')>=1
html=html.replace('Rally World V107','Rally World V108').replace(base.name,entry)
(d/'index.html').write_text(html)
print(entry,digest)
