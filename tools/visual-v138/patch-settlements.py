"""V138 mapped settlements, additive WRC-only, no original asset/physics changes.
Usage: python patch-settlements.py input-worker.js output-worker.js [input-runtime.js output-runtime.js]
Embed the same worker builder in the main-thread fallback runtime.
"""
from pathlib import Path
import sys
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);b=src.read_text()
anchor=' const groves=group.map(g=>g.length/12),grove=new Float32Array(groves.reduce((a,b)=>a+b,0)*12);let ofs=0;'
assert b.count(anchor)==1
add=''' // V138: ESA WorldCover built-up class (50) is a land-use envelope, not a
 // surveyed building footprint. Add plausible regional architecture inside
 // the mapped class only. All old geometry, house sites, foliage, RNG sequence
 // and physics are fixed before this new visual-only pass.
 const mappedSettlementsV138=[];
 if(coverPixels&&data.house?.length&&data.house.length%48===0){
  const mesh=data.house,hW=cover.width,hH=cover.height,dx=(cover.maxX-cover.minX)/(hW-1),dy=(cover.maxZ-cover.minZ)/(hH-1);
  let loX=Infinity,loY=Infinity,loZ=Infinity,hiX=-Infinity,hiY=-Infinity;
  for(let i=0;i<mesh.length;i+=12){loX=Math.min(loX,mesh[i]);loY=Math.min(loY,mesh[i+1]);loZ=Math.min(loZ,mesh[i+2]);hiX=Math.max(hiX,mesh[i]);hiY=Math.max(hiY,mesh[i+1]);}
  const r0=Math.max(Math.hypot(loX,loY),Math.hypot(hiX,loY),Math.hypot(loX,hiY),Math.hypot(hiX,hiY));
  const built=(x,y)=>{
   const u=(x-cover.minX)/dx,v=(y-cover.minZ)/dy;if(u<0||v<0||u>=hW-1||v>=hH-1)return 0;
   const i=Math.floor(u),j=Math.floor(v),o=j*hW+i,a=u-i,b=v-j;
   return (coverPixels[o]===50?(1-a)*(1-b):0)+(coverPixels[o+1]===50?a*(1-b):0)+(coverPixels[o+hW]===50?(1-a)*b:0)+(coverPixels[o+hW+1]===50?a*b:0);
  };
  // Spatial occupancy index of actual already-emitted foliage, legacy houses
  // and boulders. Conservative crown footprint estimates, all groups kept.
  const OCC=16,occ=new Map(),okey=(a,b)=>a+','+b;
  const mark=(x,y,r)=>{const item=[x,y,r];for(let a=Math.floor((x-r)/OCC);a<=Math.floor((x+r)/OCC);a++)for(let b=Math.floor((y-r)/OCC);b<=Math.floor((y+r)/OCC);b++){const k=okey(a,b);if(!occ.has(k))occ.set(k,[]);occ.get(k).push(item);}};
  const clear=(x,y,r)=>{const seen=new Set();for(let a=Math.floor((x-r)/OCC);a<=Math.floor((x+r)/OCC);a++)for(let b=Math.floor((y-r)/OCC);b<=Math.floor((y+r)/OCC);b++){for(const s of occ.get(okey(a,b))||[]){if(seen.has(s))continue;seen.add(s);if(Math.hypot(x-s[0],y-s[1])<r+s[2])return false;}}return true;};
  for(let g=0;g<group.length;g++)for(let i=0;i<group[g].length;i+=12){const a=group[g],scale=Math.hypot(a[i+4],a[i+5]);mark(a[i],a[i+1],Math.max(.35,scale*(g<10?4.8:g<15?1.75:.95)));}
  for(const s of houseSites)mark(s[0],s[1],s[2]+2);
  for(let i=0;i<parts.length;i++){const p=parts[i];if(p.length&&p[11]===21){const q=ranges[i],cx=.5*(q[4]+q[6]),cy=.5*(q[5]+q[7]);mark(cx,cy,Math.hypot(q[6]-cx,q[7]-cy)+1);}}
  // Prefer cells with built-up neighbors (villages) and visible distance from
  // the course. Deterministic hash, not the stage RNG used by old colliders.
  const seeds=[];
  for(let j=1;j<hH-1;j++)for(let i=1;i<hW-1;i++){
   const o=j*hW+i;if(coverPixels[o]!==50)continue;
   const x=cover.minX+i*dx,y=cover.minZ+j*dy,tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64)));if(!tile||tile.hint.d>380)continue;
   const q=near(x,y,11);if(!q||q.d>310||q.d<q.row[5]+12)continue;
   let neighbors=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(coverPixels[o+u+v*hW]===50)neighbors++;
   seeds.push({x,y,i,j,neighbors,rank:neighbors*.7-(Math.abs(q.d-85)/180)+.44*hillHash(i+seed,j-11)});
  }
  seeds.sort((a,b)=>b.rank-a.rank);
  // The regional authored kits are detailed. Add never more than 105k
  // vertices nor ~7.5% geometry (minimum two houses for tiny courses).
  const houseVerts=mesh.length/12,cap=Math.min(12,Math.floor(Math.min(105000,Math.max(2*houseVerts,(floats/12)*.075))/houseVerts));
  const sites=[],cellCap=new Map();
  const ground=(x,y)=>{const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64)));return tile?canopyGround({x,y,tile}):NaN;};
  for(const s of seeds){
   if(sites.length>=cap)break;
   const bucket=Math.floor(s.x/160)+','+Math.floor(s.y/160),cnt=cellCap.get(bucket)||0;if(cnt>=4)continue;
   for(let k=0;k<7&&sites.length<cap&&(cellCap.get(bucket)||0)<4;k++){
    const hash=(u,v)=>hillHash(u+seed,v^seed),u=hash(s.i*31+k,s.j*17),v=hash(s.i*13,s.j*37+k);
    const x=s.x+(u-.5)*dx*.62,y=s.y+(v-.5)*dy*.62,w=built(x,y);if(w<.66)continue;
    const q=near(x,y,11);if(!q||q.d>240)continue;
    const scale=.71+.39*hash(s.i+k*11,s.j+17),r=r0*scale;
    if(q.d<q.row[5]+r+17||!clear(x,y,r+2))continue;
    // Keep adjacent houses broadly aligned to the local route, with lots
    // varied by scale and quarter-turn; no random orientation spaghetti.
    const angle=q.row[3]+(hash(s.i,s.j+k*3)<.32?Math.PI*.5:0)+(hash(s.i+k*7,s.j)-.5)*.31;
    const co=Math.cos(angle),si=Math.sin(angle),tx=(a,b)=>[x+(co*a+si*b)*scale,y+(-si*a+co*b)*scale];
    const midX=.5*(loX+hiX),midY=.5*(loY+hiY),footprint=[[loX,loY],[hiX,loY],[hiX,hiY],[loX,hiY],[midX,midY],[midX,loY],[midX,hiY],[loX,midY],[hiX,midY]].map(p=>tx(...p));
    if(footprint.some(p=>built(...p)<.47))continue;
    const z=footprint.map(p=>ground(...p));if(!z.every(Number.isFinite))continue;
    const low=Math.min(...z),high=Math.max(...z);if(high-low>Math.min(2.65,2.35*scale+.30))continue;
    // Foundation extends below the entire sampled rendered patch; the
    // sill sits on the highest terrain sample, with no floating undercroft.
    const h=high+.035,foundationDepth=Math.max(-loZ*scale,high-low+.42);mark(x,y,r+2);
    sites.push({x,y,h,co,si,scale,st:q.index-50,bucket,built:w,relief:high-low,foundationDepth,clearance:q.d-q.row[5]-r,radius:r});
    cellCap.set(bucket,(cellCap.get(bucket)||0)+1);
   }
  }
  sites.sort((a,b)=>a.bucket.localeCompare(b.bucket)||a.st-b.st);
  let page=null,st=0;
  for(const p of sites){
   if(p.bucket!==page){finish(st,0);page=p.bucket;st=p.st;}
   for(let i=0;i<mesh.length;i+=12){const x=mesh[i]*p.scale,y=mesh[i+1]*p.scale,z=mesh[i+2]<0?mesh[i+2]*p.foundationDepth/(-loZ):mesh[i+2]*p.scale;
    geo.push(p.x+p.co*x+p.si*y,p.y-p.si*x+p.co*y,p.h+z,p.co*mesh[i+3]+p.si*mesh[i+4],-p.si*mesh[i+3]+p.co*mesh[i+4],mesh[i+5],...mesh.slice(i+6,i+12));}
   mappedSettlementsV138.push({x:p.x,y:p.y,height:p.h,scale:p.scale,station:p.st,landCover:p.built,relief:p.relief,foundationDepth:p.foundationDepth,roadClearance:p.clearance,radius:p.radius});
  }
  finish(st,0);
 }
'''
out=b.replace(anchor,add+anchor)
# Additional diagnostics are outside the course metadata. Preserve exact
# gameplay object, tree buffer, and all old geometry bytes.
a='trees:groves.slice(0,10).reduce((a,b)=>a+b,0),dem:terrain.dem'
z='trees:groves.slice(0,10).reduce((a,b)=>a+b,0),dem:terrain.dem,mappedSettlementsV138'
assert out.count(a)==1;out=out.replace(a,z)
dst.write_text(out,newline='\n')
if len(sys.argv)==5:
 p=Path(sys.argv[3]);q=Path(sys.argv[4]);r=p.read_text();assert r.count(b)==1
 q.write_text(r.replace(b,out),newline='\n')
print('V138 settlement pass generated',len(out))
