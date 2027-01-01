#!/usr/bin/env python3
"""V121 vegetation contact on resident rendered triangles; composable with other bundle installers."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def replace(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError(f'anchor {s.count(old)}: {old[:130]}')
 s=s.replace(old,new,1)
base=s.index('function makeTerrain(world,ix,iz,step,compact=false)')
s=s[:base]+'''// ROOT_CONTACT_V121: sample the actual uploaded Float32 triangulation, including
// per-vertex coarse morph. No world geography queries or per-stem raycasts.
// The near and fully morphed paths are three indexed height reads; intermediate
// morph vertices are lazily evaluated once per tile/origin and reused by all passes.
function plantGridV121(data,ix,iz,step){
 const N=data.gridN||TILE/step+1,n=N*N,y=new Float32Array(n),delta=new Float32Array(n),far=new Float32Array(n),mixed=new Float32Array(n),ready=new Uint8Array(n);let pad=0;
 for(let i=0;i<n;i++){y[i]=data[i*13+2];delta[i]=data[i*13+12];far[i]=y[i]+delta[i];pad=Math.max(pad,Math.abs(delta[i]));}
 return {N,step,x0:ix*TILE,z0:iz*TILE,y,delta,far,mixed,ready,pad,ox:NaN,oz:NaN};
}
function plantMorphV121(x,z,ox,oz){const dx=x-ox,dz=z-oz,d2=dx*dx+dz*dz;if(d2<=148225)return 0;if(d2>=291600)return 1;const t=(Math.sqrt(d2)-385)/155;return t*t*(3-2*t);}
function plantCornerV121(g,n,mode,ox,oz){
 if(mode===0||!g.pad)return g.y[n];if(mode===2)return g.far[n];
 if(g.ox!==ox||g.oz!==oz){g.ox=ox;g.oz=oz;g.ready.fill(0);}
 if(!g.ready[n]){g.ready[n]=1;g.mixed[n]=g.y[n]+g.delta[n]*plantMorphV121(g.x0+(n%g.N)*g.step,g.z0+Math.floor(n/g.N)*g.step,ox,oz);}
 return g.mixed[n];
}
function plantHeightV121(g,x,z,ox,oz,out=null){
 if(!g)return NaN;const a=clamp((x-g.x0)/g.step,0,g.N-1),b=clamp((z-g.z0)/g.step,0,g.N-1),i=Math.min(g.N-2,Math.floor(a)),j=Math.min(g.N-2,Math.floor(b)),u=a-i,v=b-j,k=j*g.N+i;
 const dx=x-ox,dz=z-oz,d2=dx*dx+dz*dz,margin=g.step*Math.SQRT2,mode=d2<=(385-margin)**2?0:d2>=(540+margin)**2?2:1;
 const A=plantCornerV121(g,k,mode,ox,oz),C=plantCornerV121(g,k+g.N+1,mode,ox,oz);
 if(u>=v){const B=plantCornerV121(g,k+1,mode,ox,oz);if(out){out.plantGX=(B-A)/g.step;out.plantGZ=(C-B)/g.step;}return A*(1-u)+B*(u-v)+C*v;}
 const D=plantCornerV121(g,k+g.N,mode,ox,oz);if(out){out.plantGX=(C-D)/g.step;out.plantGZ=(D-A)/g.step;}return A*(1-v)+C*u+D*(v-u);
}
// Actual full shoulder/pavement triangles. The source wire is identical to
// the GL upload. A compact spatial index is built once per resident road tile.
function plantRoadIndexV121(data){
 const wire=data?.roadWireV98===1,a=wire?data.verts:data,stride=wire?20:13;if(!a?.length)return null;
 const rows=new Float32Array(a.length/stride*4),bins=new Map,cell=16;let at=0;
 for(let q=0;q<a.length;q+=stride*4){
  const tag=Math.round(a[q+11]);if(tag<50||tag>58)continue;
  let minX=Infinity,minZ=Infinity,maxX=-Infinity,maxZ=-Infinity;const o=at;
  for(let j=0;j<4;j++){const k=q+j*stride,x=Math.fround(a[k]),z=Math.fround(a[k+1]);rows[at++]=x;rows[at++]=z;rows[at++]=a[k+2];rows[at++]=a[k+12];minX=Math.min(minX,x);minZ=Math.min(minZ,z);maxX=Math.max(maxX,x);maxZ=Math.max(maxZ,z);}
  for(let j=Math.floor(minZ/cell);j<=Math.floor(maxZ/cell);j++)for(let i=Math.floor(minX/cell);i<=Math.floor(maxX/cell);i++){const key=tileKey(i,j);let v=bins.get(key);if(!v)bins.set(key,v=[]);v.push(o);}
 }return {rows:rows.subarray(0,at),bins};
}
function plantRoadHitsV121(index,x,z,out){
 const arr=index?.rows,bin=index?.bins.get(tileKey(Math.floor(x/16),Math.floor(z/16)));if(!bin)return out;
 for(const q of bin)for(const [j,k] of [[4,8],[8,12]]){
  const a=q,b=q+j,c=q+k,dx=x-arr[a],dz=z-arr[a+1],bx=arr[b]-arr[a],bz=arr[b+1]-arr[a+1],cx=arr[c]-arr[a],cz=arr[c+1]-arr[a+1],det=bx*cz-bz*cx;if(Math.abs(det)<1e-8)continue;
  const u=(dx*cz-dz*cx)/det,v=(bx*dz-bz*dx)/det;if(u<-.00001||v<-.00001||u+v>1.00001)continue;
  out.push(arr,a,b,c,1-u-v,u,v);
 }return out;
}
function plantRoadHeightV121(hits,ox,oz,out=null,floor=-Infinity){let best=floor;
 for(let i=0;i<hits.length;i+=7){const a=hits[i],j=hits[i+1],k=hits[i+2],l=hits[i+3],h=(n)=>a[n+2]+a[n+3]*plantMorphV121(a[n],a[n+1],ox,oz);
  const A=h(j),B=h(k),C=h(l),y=A*hits[i+4]+B*hits[i+5]+C*hits[i+6];
  if(y>best){best=y;if(out){const bx=a[k]-a[j],bz=a[k+1]-a[j+1],cx=a[l]-a[j],cz=a[l+1]-a[j+1],det=bx*cz-bz*cx;out.plantGX=((B-A)*cz-(C-A)*bz)/det;out.plantGZ=(bx*(C-A)-cx*(B-A))/det;}}}
 return best;
}
function plantAccentV121(data,g,road){
 if(!data?.length||!g)return;
 const hits=[];
 for(let i=0;i<data.length;i+=13){if(data[i+11]!==20)continue;
  const x=data[i],z=data[i+1];hits.length=0;plantRoadHitsV121(road,x,z,hits);
  const near=plantRoadHeightV121(hits,x,z,null,plantHeightV121(g,x,z,x,z)),
   far=plantRoadHeightV121(hits,x+1000,z,null,plantHeightV121(g,x,z,x+1000,z));
  if(Number.isFinite(near+far)){data[i+2]-=.065;data[i+12]=far-near;}
 }
}
function plantBurialV121(height,kind){return kind==='tree'?.035:.028+.115*Math.max(0,height);}
'''+s[base:]
# Attach actual meshes without mutating base arrays, and retain road surface index exactly.
replace('  if(mesh&&detail===STEP&&!clip&&base.gridN===33){','  if(mesh)mesh.plantGridV121=plantGridV121(base,i,j,detail);\n  if(mesh&&detail===STEP&&!clip&&base.gridN===33){')
replace("tile.road=roadMeshV69(gl,road);yield 'road upload';","tile.road=roadMeshV69(gl,road);if(tile.road)tile.road.plantRoadV121=plantRoadIndexV121(road);yield 'road upload';")
# Sparse opaque grass/fern accent mesh: fix data regardless of CPU or
# worker geometry generation. Recompute only the conservative vertical
# bounds of that mesh, with no change to other prop triangles or indices.
replace('if(compatible&&generated?.objectPack){tile.objects=yield* uploadObjectsPC(gl,generated.objectPack,tick>1);}',
"""if(compatible&&generated?.objectPack){const pack=generated.objectPack;plantAccentV121(pack.verts,tile.terrain?.plantGridV121,tile.road?.plantRoadV121);
    for(let i=0;i<pack.verts.length;i+=13)if(pack.verts[i+11]===20){const y=pack.verts[i+2],d=Math.abs(pack.verts[i+12]);pack.bounds[4]=Math.min(pack.bounds[4],y-d);pack.bounds[7]=Math.max(pack.bounds[7],y+d);}
    tile.objects=yield* uploadObjectsPC(gl,pack,tick>1);}""")
replace('else {o=yield* objectSteps(world,ix,iz,assets,tile.features,{small,full,fine});tile.objects=makeMesh(gl,o);}',
'else {o=yield* objectSteps(world,ix,iz,assets,tile.features,{small,full,fine});plantAccentV121(o,tile.terrain?.plantGridV121,tile.road?.plantRoadV121);tile.objects=makeMesh(gl,o);}')
# Per-root memoization of shoulder barycentrics. No source geometry or obstacles modified.
anchor=' function foliageTreePackets(source)'
k=s.index(anchor);s=s[:k]+''' function plantOwnerV121(t,x,z){const ix=Math.floor(x/TILE),iz=Math.floor(z/TILE);return ix===t.ix&&iz===t.iz?t:tiles.get(tileKey(ix,iz));}
 function plantBaseV121(t,row,x,z,original,h,kind){
  const own=plantOwnerV121(t,x,z),g=own?.terrain?.plantGridV121;if(!g){row.plantGX=row.plantGZ=0;return NaN;}
  if(row.plantGroundGridV121===g&&row.plantOXV121===cx&&row.plantOZV121===cz)return row.plantBaseV121;
  let ground=plantHeightV121(g,x,z,cx,cz,row);
  // Legacy placement is cached by immutable root. On tile streaming, a
  // missing neighbor is not cached until it is available (nearby road quads
  // can extend over the owner boundary). Roads never change with terrain LOD.
  if(kind!=='tree'){
   let hits=row.plantRoadHitsV121;
   if(!hits){hits=[];let ready=true;const ox=x-own.ix*TILE,oz=z-own.iz*TILE;
    const minX=ox<36?-1:0,maxX=ox>TILE-36?1:0,minZ=oz<36?-1:0,maxZ=oz>TILE-36?1:0;
    for(let j=minZ;j<=maxZ;j++)for(let i=minX;i<=maxX;i++){const q=i||j?tiles.get(tileKey(own.ix+i,own.iz+j)):own;if(!q){ready=false;continue;}plantRoadHitsV121(q.road?.plantRoadV121,x,z,hits);}
    if(ready)row.plantRoadHitsV121=hits;
   }
   if(hits.length)ground=plantRoadHeightV121(hits,cx,cz,row,ground);
  }
  const base=ground-plantBurialV121(h,kind);if(kind==='tree'||row.plantRoadHitsV121){row.plantGroundGridV121=g;row.plantOXV121=cx;row.plantOZV121=cz;row.plantBaseV121=base;}return base;
 }
'''+s[k:]
# Conservative preexisting culling bounds include displacement of resident geometry morph.
replace('function foliageBounds(b,q){if(!q)return 2;','function foliageBounds(b,q,pad=0){if(!q)return 2;')
replace('c*(c<0?l[2]:h[2])+offset+b.r1*r+c*(c<0?b.d0:b.u1);','c*(c<0?l[2]:h[2])+offset+b.r1*r+c*(c<0?b.d0:b.u1)+Math.abs(c)*pad;')
replace('c*(c<0?h[2]:l[2])+offset+b.r0*r+c*(c<0?b.d1:b.u0);','c*(c<0?h[2]:l[2])+offset+b.r0*r+c*(c<0?b.d1:b.u0)-Math.abs(c)*pad;')
# HLOD uses fully-coarsened terrain because these proxy stands are only distant.
replace('RallyForestHLOD.record(p.x,p.z,p.y,r,h,z,v.g,','RallyForestHLOD.record(p.x,p.z,lattice(world,p.x,p.z,COARSE)-.10,r,h,z,v.g,')
replace("  if(!foliageVisible(td,pass))continue;\n  const treeLimit","  if(!foliageVisible(td,pass))continue;\n  const groundPad=(t.terrain?.plantGridV121?.pad||0)+(t.step===COARSE?24:.5);\n  const treeLimit")
replace('packet=foliageTreePackets(roots),status=foliageBounds(packet.all,planes);','packet=foliageTreePackets(roots),status=foliageBounds(packet.all,planes,groundPad);')
replace('foliageBounds(parent,planes);}','foliageBounds(parent,planes,groundPad);}')
replace('b.status=foliageBounds(b,planes);}}','b.status=foliageBounds(b,planes,groundPad);}}')
replace('if(b.status===1&&planes&&!stage.insidePlant(planes,p.x,p.z,p.y,12,2,35))continue;','')
replace('const base=d<250?p.y+((p.rootTerrain??=lattice(world,p.x,p.z)-.055)-p.y)*ease((250.-d)/68.):p.y;','const base=plantBaseV121(t,rec,p.x,p.z,p.y,1,\'tree\');if(!Number.isFinite(base))continue;if(b.status===1&&planes&&!stage.insidePlant(planes,p.x,p.z,base,12,2,35))continue;')
replace('hierarchy.visible[i]=xx*xx+zz*zz>(binDistance+.001)**2?0:foliageBounds(b,planes);','hierarchy.visible[i]=xx*xx+zz*zz>(binDistance+.001)**2?0:foliageBounds(b,planes,groundPad);')
replace('stage.insidePlant(planes,bin.x,bin.z,bin.lo,26,2,bin.hi-bin.lo+2)','stage.insidePlant(planes,bin.x,bin.z,bin.lo-groundPad,26,2,bin.hi-bin.lo+2+2*groundPad)')
replace('status=foliageBounds(leaf.b,planes);','status=foliageBounds(leaf.b,planes,groundPad);')
# Only replace actual draw-path occurrences in this exact scope. Source snapshots and worker remain immutable.
a=s.index(' function drawPlants(mesh,card,matrix,pass,f,cfg)');b=s.index(' // Aggregate visible instance rows',a)
part=s[a:b]
old='if(d2>=r*r)continue;const d=Math.sqrt(d2);\n    if(status===1&&planes&&!stage.insidePlant(planes,ar[j+0],ar[j+1],ar[j+2],'
new='''if(d2>=r*r)continue;const d=Math.sqrt(d2);
    const cache=bin.plantGroundRowsV121??=new Map;let rec=cache.get(j);if(!rec){rec={};cache.set(j,rec);}
    const base=plantBaseV121(t,rec,ar[j+0],ar[j+1],ar[j+2],ar[j+6],ar[j+3]===1?'tree':'cover');if(!Number.isFinite(base))continue;
    if(status===1&&planes&&!stage.insidePlant(planes,ar[j+0],ar[j+1],base,'''
assert part.count(old)==1;part=part.replace(old,new)
# Every remaining PC row height in shader/culling is the corrected base, including both LOD paths.
part=part.replace('ar[j+0],ar[j+1],ar[j+2],0,','ar[j+0],ar[j+1],base,0,').replace('ar[j+0],ar[j+1],ar[j+2],ar[j+8]','ar[j+0],ar[j+1],base,ar[j+8]')
old='if(d2>=r*r)continue;const d=Math.sqrt(d2);\n    if(status===1&&planes&&!stage.insidePlant(planes,o.x,o.z,o.y,'
new='''if(d2>=r*r)continue;const d=Math.sqrt(d2),base=plantBaseV121(t,o,o.x,o.z,o.y,o.h,o.kind===1?'tree':'cover');if(!Number.isFinite(base))continue;
    if(status===1&&planes&&!stage.insidePlant(planes,o.x,o.z,base,'''
assert part.count(old)==1;part=part.replace(old,new)
part=part.replace('o.x,o.z,o.y,0,','o.x,o.z,base,0,').replace('o.x,o.z,o.y,o.cs','o.x,o.z,base,o.cs')
# Verge path: both card and model use same resident triangle height, including neighboring owner.
part=part.replace('const packet=foliageVergePackets(source),status=foliageBounds(packet.all,planes);','const pad=(t.terrain?.plantGridV121?.pad||0)+.5,packet=foliageVergePackets(source),status=foliageBounds(packet.all,planes,pad);')
part=part.replace('foliageBounds(b,planes);\n   for(const rec of packet.rows)','foliageBounds(b,planes,pad);\n   for(const rec of packet.rows)')
part=part.replace('const i=rec.i,x=source[i],z=source[i+1],y=source[i+2],dx=x-cx,dz=z-cz;','const i=rec.i,x=source[i],z=source[i+1],dx=x-cx,dz=z-cz;')
part=part.replace('const d=Math.hypot(dx,dz);\n    if(d>=far||rec.b.status===1','const d=Math.hypot(dx,dz);if(d>=far)continue;const y=plantBaseV121(t,rec,x,z,source[i+2],source[i+6],\'cover\');if(!Number.isFinite(y))continue;\n    if(rec.b.status===1')
part=part.replace('vergeCards.push(ar[j+0],ar[j+1],base,0,','vergeCards.push(ar[j+0],ar[j+1],base,clamp((rec.plantGX||0)*ar[j+9]-(rec.plantGZ||0)*ar[j+8],-ar[j+6]*1.6,ar[j+6]*1.6),')
part=part.replace('vergeCards.push(o.x,o.z,base,0,','vergeCards.push(o.x,o.z,base,clamp((o.plantGX||0)*o.sn-(o.plantGZ||0)*o.cs,-o.h*1.6,o.h*1.6),')
part=part.replace('vergeCards.push(x,z,y,source[i+3],','vergeCards.push(x,z,y,clamp((rec.plantGX||0)*source[i+5]-(rec.plantGZ||0)*source[i+4],-source[i+6]*1.6,source[i+6]*1.6),')
s=s[:a]+part+s[b:]
replace('function vertexShader(src){if(src.includes("leafNormal=vec3(0.,0.,1.)")&&src.includes("tuft=index==19?1:0;"))','function vertexShader(src){if(src.includes("tuft=index==19?1:0;"))src=src.replace("P=placement.xyz+vec3(axis*(v.x-.5)*scale,z);","P=placement.xyz+vec3(axis*(v.x-.5)*scale,z+placement.w*(v.x-.5)*(1.-.75*v.y));");if(src.includes("leafNormal=vec3(0.,0.,1.)")&&src.includes("tuft=index==19?1:0;"))')
replace('packObjectsPC,pcDecorSource,pcDecodeDecor};','packObjectsPC,pcDecorSource,pcDecodeDecor,plantGridV121,plantHeightV121,plantRoadIndexV121,plantRoadHitsV121,plantRoadHeightV121,plantBurialV121,plantAccentV121};')
p.write_text(s)
