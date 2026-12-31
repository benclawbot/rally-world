from pathlib import Path
import json,difflib
s=Path('scene/dist/base.js').read_text();orig=s
m=json.loads(Path('erosion-baked.json').read_text());data={k:{n:v[n] for n in ('origin','NX','NZ','step','unit','data')} for k,v in m.items()}
code='''// RW_EROSION_V114: offline heightfield hydraulic and aeolian sediment transport.
// Actual V113 conditioned stage triangles, not procedural displacement shader;
// signed 4cm residual only outside protected road and static prop buffers.
// Read once at stage entry, existing geometry/index/contacts; no new sampler.
const rwErosionV114=(()=>{
 const baked=BAKED,cache=new Map,prepared=new WeakSet();
 function decode(k){let v=cache.get(k);if(v)return v;const b=baked[k];if(!b)return null;
  const src=decodeRallyBytes(b.data),bytes=new Uint8Array(b.NX*b.NZ);let i=0,o=0;
  while(i<src.length){const n=src[i++];if(n>=128){const len=(n&127)+3;bytes.fill(src[i++],o,o+len);o+=len;}else{const len=n+1;bytes.set(src.subarray(i,i+len),o);i+=len;o+=len;}}
  if(o!==bytes.length)throw Error('V114 erosion bake length mismatch');v={...b,d:new Int8Array(bytes.buffer)};cache.set(k,v);return v;
 }
 function sampleMap(v,x,y){if(!v)return 0;const u=(x-v.origin[0])/v.step,t=(y-v.origin[1])/v.step;if(u<0||t<0||u>=v.NX-1||t>=v.NZ-1)return 0;const ix=Math.floor(u),iz=Math.floor(t),k=ix+iz*v.NX,a=u-ix,b=t-iz,d=v.d,N=v.NX;
  return ((d[k]*(1-a)+d[k+1]*a)*(1-b)+(d[k+N]*(1-a)+d[k+N+1]*a)*b)*v.unit;
 }
 function sample(k,x,y){return sampleMap(decode(k||'fir'),x,y);}
 function apply(a){const course=a['course.json'],raw=a['earth.raw'];if(!raw||course?.world||prepared.has(course))return;const v=decode(course?.stage?.typ||'fir');if(!v)return;
  const p=new Float32Array(raw),g=a['grove.raw']?new Float32Array(a['grove.raw']):null,d=new Float32Array(p.length/12),cells=new Map,cell=8,key=(x,y)=>x*65536+y;
  const grid=new Uint8Array(v.NX*v.NZ),gradX=new Float32Array(grid.length),gradY=new Float32Array(grid.length),N=v.NX,step=v.step,ox=v.origin[0],oy=v.origin[1];
  for(let y=1;y<v.NZ-1;y++)for(let x=1;x<N-1;x++){const k=y*N+x;gradX[k]=(v.d[k+1]-v.d[k-1])*v.unit/(2*step);gradY[k]=(v.d[k+N]-v.d[k-N])*v.unit/(2*step);}
  const node=(x,y)=>{const xx=(x-ox)/step,yy=(y-oy)/step,ix=Math.round(xx),iy=Math.round(yy);return Math.abs(xx-ix)<1e-5&&Math.abs(yy-iy)<1e-5&&ix>=0&&iy>=0&&ix<N&&iy<v.NZ?iy*N+ix:-1;};
  let count=0,changed=0,regular=0,irregular=0;
  // Existing authored tag2 mesh. No vertex/index modification to anything
  // except height and normals, identical nearest road/pace notes/road UVs.
  // Retain old height before root seating, and index only changed quads.
  for(let i=0;i<p.length;i+=48){if(p[i+11]!==2)continue;
   // Exact square authored grid is the common seven-stage path. One grid
   // index, four adjacent bytes and precomputed gradient, no Map work.
   const i0=node(p[i],p[i+1]);
   const rect=i0>=0&&i0%N<N-1&&i0+N+1<grid.length&&Math.abs(p[i+12]-p[i]-step)<1e-5&&Math.abs(p[i+13]-p[i+1])<1e-5&&Math.abs(p[i+24]-p[i]-step)<1e-5&&Math.abs(p[i+25]-p[i+1]-step)<1e-5&&Math.abs(p[i+36]-p[i])<1e-5&&Math.abs(p[i+37]-p[i+1]-step)<1e-5;
   if(rect){const d0=v.d[i0],d1=v.d[i0+1],d2=v.d[i0+N+1],d3=v.d[i0+N];if((d0|d1|d2|d3)===0)continue;grid[i0]=1;regular++;changed++;
    for(let k=0;k<4;k++){const j=i+12*k,q=k===0?i0:k===1?i0+1:k===2?i0+N+1:i0+N,a=v.d[q]*v.unit,dX=gradX[q],dY=gradY[q];
     if(a===0&&dX===0&&dY===0)continue;const nx=p[j+3]-dX*p[j+5],ny=p[j+4]-dY*p[j+5],nz=p[j+5],n=1/Math.sqrt(nx*nx+ny*ny+nz*nz);p[j+2]+=a;p[j+3]=nx*n;p[j+4]=ny*n;p[j+5]=nz*n;count++;
    }continue;
   }
   // Fir Pass (irregular ribbon) and any uncommon non-square facets use
   // exact barycentric terrain offsets and existing-vertex gradients.
   let active=false;
   for(let j=i;j<i+48;j+=12){const k=j/12,x=p[j],y=p[j+1],a=sampleMap(v,x,y);d[k]=a;if(Math.abs(a)>1e-6)active=true;}
   if(!active)continue;changed++;irregular++;
   const lx=Math.floor(Math.min(p[i],p[i+12],p[i+24],p[i+36])/cell),ux=Math.floor(Math.max(p[i],p[i+12],p[i+24],p[i+36])/cell),ly=Math.floor(Math.min(p[i+1],p[i+13],p[i+25],p[i+37])/cell),uy=Math.floor(Math.max(p[i+1],p[i+13],p[i+25],p[i+37])/cell);
   for(let y=ly;y<=uy;y++)for(let x=lx;x<=ux;x++){const k=key(x,y);let c=cells.get(k);if(!c){c=[];cells.set(k,c);}c.push(i);}
   for(let j=i;j<i+48;j+=12){const x=p[j],y=p[j+1],nodeId=node(x,y),dX=nodeId>=0?gradX[nodeId]:(sampleMap(v,x+2,y)-sampleMap(v,x-2,y))*.25,dY=nodeId>=0?gradY[nodeId]:(sampleMap(v,x,y+2)-sampleMap(v,x,y-2))*.25;
    if(Math.abs(d[j/12])<1e-6&&Math.abs(dX)+Math.abs(dY)<1e-6)continue;
    const nx=p[j+3]-dX*p[j+5],ny=p[j+4]-dY*p[j+5],nz=p[j+5],n=1/Math.hypot(nx,ny,nz);p[j+2]+=d[j/12];p[j+3]=nx*n;p[j+4]=ny*n;p[j+5]=nz*n;count++;
   }
  }
  // Seat roots by the actual new minus old triangle height, not interpolated
  // bake height. This also handles Fir Pass's irregular authored ribbon.
  function shiftAt(x,y){const xx=(x-ox)/step,yy=(y-oy)/step,ix=Math.floor(xx),iy=Math.floor(yy),k=ix+iy*N;
   if(ix>=0&&iy>=0&&ix<N-1&&iy<v.NZ-1&&grid[k]){const u=xx-ix,t=yy-iy;return v.unit*(u>=t?(1-u)*v.d[k]+(u-t)*v.d[k+1]+t*v.d[k+N+1]:(1-t)*v.d[k]+u*v.d[k+N+1]+(t-u)*v.d[k+N]);}
   const list=cells.get(key(Math.floor(x/cell),Math.floor(y/cell)));if(!list)return 0;let top=-Infinity,old=-Infinity;
   for(const i of list)for(let j=i+12;j<=i+24;j+=12){const k=j+12,ax=p[j]-p[i],ay=p[j+1]-p[i+1],bx=p[k]-p[i],by=p[k+1]-p[i+1],det=ax*by-ay*bx;if(Math.abs(det)<1e-8)continue;const xx=x-p[i],yy=y-p[i+1],u=(xx*by-yy*bx)/det,v=(ax*yy-ay*xx)/det;if(u<-1e-5||v<-1e-5||u+v>1.00001)continue;
    const h=p[i+2]+u*(p[j+2]-p[i+2])+v*(p[k+2]-p[i+2]),off=(1-u-v)*d[i/12]+u*d[j/12]+v*d[k/12];top=Math.max(top,h);old=Math.max(old,h-off);
   }return Number.isFinite(top)&&Number.isFinite(old)?top-old:0;
  }
  let roots=0;if(g)for(let i=0;i<g.length;i+=12){const dz=shiftAt(g[i],g[i+1]);if(Math.abs(dz)>1e-6){g[i+2]+=dz;roots++;}}
  // All authored static props have an offline footprint exclusion halo;
  // later generated marshal/service story props seat on shared new index.
  prepared.add(course);Object.defineProperty(course,'erosionV114',{value:Object.freeze({vertices:count,quads:changed,roots,regular,irregular}),configurable:true});
 }
 return {sample,apply};
})();
globalThis.RWErosionV114=rwErosionV114;
'''.replace('BAKED',json.dumps(data,separators=(',',':')))
anchor='function prepareBackdrop(a){\n if(a["course.json"]?.world)return;conditionBackdrop(a);rwBermProfile113(a);'
assert s.count(anchor)==1;s=s.replace(anchor,code+anchor+'rwErosionV114.apply(a);',1)
Path('scene/dist/candidate.js').write_text(s);Path('erosion-final.patch').write_text(''.join(difflib.unified_diff(orig.splitlines(True),s.splitlines(True),fromfile='a/dist/rally.js',tofile='b/dist/rally.js',n=2)))
print('data packed',sum(v['packedBytes'] for v in m.values()),'added bytes',len(s)-len(orig))
