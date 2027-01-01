/* RALLY_FOREST_HLOD_V119: independently implemented coarse-to-fine forest
   canopy proxies inspired by the published Chlorophyll engine description.
   Root positions, species, terrain/collision and detailed vegetation stay
   unchanged. No new textures, GL buffer types or material programs. */
var RallyForestHLOD=(()=>{
'use strict';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>(x=clamp(x),x*x*(3-2*x)),TAU=Math.PI*2,LEAF=32,PARENT=64,TRIS=16,VERTICES=48;
const means={
 warm:[[.2546,.2883,.161],[.2495,.2362,.1738],[.2547,.2883,.1612],[.2549,.2883,.1612],[.2496,.2362,.174],[.2549,.3236,.2109],[.2576,.3419,.1728],[.3197,.3965,.2382],[.2551,.3238,.2108],[.2577,.3419,.1733]],
 cold:[[.2547,.2871,.1625],[.2497,.2356,.1752],[.2546,.2872,.1624],[.2547,.2872,.1625],[.2548,.2872,.1625],[.2548,.2872,.1627],[.2547,.2871,.1626],[.5593,.5635,.5454],[.1792,.2664,.1338],[.5587,.5637,.545]],
 dry:[[.2495,.2883,.1434],[.2494,.2883,.1433],[.2499,.2356,.175],[.2496,.2885,.1436],[.2494,.2888,.143],[.3271,.3696,.2697],[.3273,.3695,.2702],[.2573,.3413,.1727],[.327,.3692,.2694],[.2574,.3415,.1729]]
};
const pack=(a,j)=>a.slice(j,j+4).reduce((v,x,i)=>v+Math.round(clamp(x)*31)*2**(i*5),0);
const unpack=(word,i)=>((word>>>(5*i))&31)/31;
function record(x,y,z,r,h,center,g,tint,climate='warm'){
 const m=means[climate]?.[g]||means.warm[g]||means.warm[0];return{x,y,z,r,h,center,g,
  rgb:[m[0]*tint[0],m[1]*tint[1],m[2]*tint[2]],parent:null,leaf:null};
}
function bounds(rows){let x0=Infinity,y0=Infinity,z0=Infinity,x1=-Infinity,y1=-Infinity,z1=-Infinity;for(const p of rows){x0=Math.min(x0,p.x-p.r);y0=Math.min(y0,p.y-p.r);z0=Math.min(z0,p.z+Math.max(0,p.center-.22*p.h));x1=Math.max(x1,p.x+p.r);y1=Math.max(y1,p.y+p.r);z1=Math.max(z1,p.z+p.center+.5*p.h);}return[x0,y0,z0,x1,y1,z1]}
function roof(rows,x,y){let gap=Infinity,z=-Infinity,nearest=-Infinity;for(const p of rows){const r=Math.hypot(x-p.x,y-p.y)/p.r;const edge=(r-1)*p.r;if(edge<gap){gap=edge;nearest=p.z+p.center+.29*p.h;}if(r<=1.04){const f=p.g<5?Math.pow(Math.max(0,1-r),.64):Math.sqrt(Math.max(0,1-r*r));z=Math.max(z,p.z+p.center+.5*p.h*f);}}return{z,gap,nearest}}
function proxy(rows,size,clear){
 // 16 triangles replace at least 36 original two-triangle cards, and
 // potentially hundreds. Sparse/small clusters remain individual trees.
 if(rows.length<(size>=128?42:18))return null;
 const b=bounds(rows),[x0,y0,z0,x1,y1,z1]=b,x=(x0+x1)*.5,y=(y0+y1)*.5,rx=Math.max(.1,(x1-x0)*.5),ry=Math.max(.1,(y1-y0)*.5),height=Math.max(1,z1-z0);
 if(Math.min(rx,ry)<5||Math.max(rx,ry)/Math.min(rx,ry)>2.15||!clear(b,x,y))return null;
 // Inspect the real union of photographed crown footprints. Reject gaps
 // and strips; a sparse woodland or meadow must never become a green slab.
 let occupied=0,samples=0,gap=0,mask=0,active=0;
 for(let cy=0;cy<4;cy++)for(let cx=0;cx<4;cx++){let count=0;
  for(let j=0;j<3;j++)for(let i=0;i<3;i++){const q=roof(rows,x0+(cx+(i+.5)/3)*(x1-x0)/4,y0+(cy+(j+.5)/3)*(y1-y0)/4);if(q.gap<=0)count++;gap=Math.max(gap,q.gap);}
  samples+=9;occupied+=count;if(count){mask|=1<<(cy*4+cx);active++;}
 }
 const fill=occupied/samples,density=clamp(occupied/Math.max(1,active*9));
 if(active<8||fill<(size>=64?.13:.48)||gap>(size>=64?14:7.0))return null;
 const radial=[],top=[],ring=[];
 for(let i=0;i<8;i++){
  const a=i*TAU/8,dx=Math.cos(a)*rx,dy=Math.sin(a)*ry,A=dx*dx+dy*dy;let r=0;
  for(const p of rows){const ux=x-p.x,uy=y-p.y,B=dx*ux+dy*uy,C=ux*ux+uy*uy-p.r*p.r,D=B*B-A*C;if(D>=0)r=Math.max(r,(-B+Math.sqrt(D))/A);}
  r=clamp(r*.97,.48,1.15);radial.push(r/1.15);
  const vx=x+dx*r,vy=y+dy*r,q=roof(rows,x+dx*r*.87,y+dy*r*.87);
  const h=clamp(((Number.isFinite(q.z)?q.z:q.nearest)-z0)/height,.15,1);top.push(h);ring.push([vx,vy,z0+h*height]);
 }
 const centre=roof(rows,x,y);
 const ch=clamp(((Number.isFinite(centre.z)?centre.z:centre.nearest)-z0)/height,.22,1);
 // Check the coarse roof against the original crown tops. Estimate a
 // conservative screen-space error from vertical relief, perimeter gaps
 // and geometric quantization. Dense but ragged stands stay individual.
 let error=gap+.7;const roofSamples=[];
 for(const p of rows){
  const dx=p.x-x,dy=p.y-y,a=(Math.atan2(dy/ry,dx/rx)+TAU)%TAU,j=Math.floor(a/(TAU/8)),t=a/(TAU/8)-j;
  const r=radial[j]*(1-t)+radial[(j+1)%8]*t,ht=top[j]*(1-t)+top[(j+1)%8]*t;
  const f=clamp(Math.hypot(dx/rx,dy/ry)/Math.max(.05,r*1.15));
  const sample=z0+height*(ch+(ht-ch)*f),dz=Math.abs(p.z+p.center+.5*p.h-sample);
  roofSamples.push(dz);
 }
 roofSamples.sort((a,b)=>a-b);
 // Max canopy top error, not average, plus quantization and radial sector
 // chord deviation. The latter is bounded by the actual footprint extent.
 error=Math.max(error,roofSamples.at(-1)*.72+height/31,Math.max(rx,ry)*.087);
 const maxAllowed=size>=64?16:10.5;if(error>maxAllowed)return null;
 const rgb=[0,0,0];let weight=0;for(const p of rows){const q=p.r*p.r;weight+=q;for(let k=0;k<3;k++)rgb[k]+=p.rgb[k]*q;}for(let k=0;k<3;k++)rgb[k]/=weight;
 // Shape is the actual world-anchored radial canopy envelope and roof
 // profile, quantized into four exactly representable 20-bit integers.
 const data=new Float32Array([x,y,z0,0,rx,ry,height,pack(top,4)+((mask>>>12)&15)*1048576,rgb[0],rgb[1],rgb[2],ch,pack(radial,0)+(mask&15)*1048576,pack(radial,4)+((mask>>>4)&15)*1048576,pack(top,0)+((mask>>>8)&15)*1048576,30.25]);
 return{data,b,error,n:rows.length,size,occupied:fill,density,mask,ring};
}
function* buildSteps(records,clear=()=>true,leafSize=LEAF,parentSize=PARENT){
 const parents=new Map();
 for(const r of records){const k=Math.floor(r.x/parentSize)+':'+Math.floor(r.y/parentSize);let p=parents.get(k);if(!p){p={rows:[],map:new Map(),b:null,proxy:null,end:0,frame:-1};parents.set(k,p);}p.rows.push(r);r.parent=p;
  const w=Math.floor(r.x/leafSize)+':'+Math.floor(r.y/leafSize);let l=p.map.get(w);if(!l){l={rows:[],b:null,proxy:null,end:0,frame:-1};p.map.set(w,l);}l.rows.push(r);r.leaf=l;
 }
 let candidates=0,leafNodes=0;for(const p of parents.values()){p.b=bounds(p.rows);p.proxy=proxy(p.rows,parentSize,clear);if(p.proxy)candidates++;p.children=[...p.map.values()];p.map=null;yield;
  for(const l of p.children){l.b=bounds(l.rows);l.proxy=proxy(l.rows,leafSize,clear);if(l.proxy)candidates++;leafNodes++;yield;}
 }
 return{parents:[...parents.values()],records:records.length,candidates,leafNodes,frame:0};
}
function build(...args){const it=buildSteps(...args);let next;do{next=it.next();}while(!next.done);return next.value;}
function inside(b,q){if(!q)return true;for(let i=0;i<24;i+=4){const a=q[i],c=q[i+1],d=q[i+2];if(a*b[a<0?0:3]+c*b[c<0?1:4]+d*b[d<0?2:5]+q[i+3]<-.015)return false;}return true;}
function pageClass(page,planes){
 let full=true;for(let i=0;i<24;i+=4){const a=planes[i],b=planes[i+1],c=planes[i+2],w=planes[i+3];
  if(a*page[a<0?2:5]+b*page[b<0?3:6]+c*page[c<0?4:7]+w<-.01)return 0;
  if(a*page[a<0?5:2]+b*page[b<0?6:3]+c*page[c<0?7:4]+w<.01)full=false;
 }return full?2:1;
}
function hasProxy(r){return Boolean(r?.parent?.proxy||r?.leaf?.proxy);}
function range(b,x,y){const dx=Math.max(0,b[0]-x,x-b[3]),dy=Math.max(0,b[1]-y,y-b[4]);return Math.hypot(dx,dy);}
function projectedError(p,m,height){
 const b=p.b,w=m[3]*(m[3]<0?b[3]:b[0])+m[7]*(m[7]<0?b[4]:b[1])+m[11]*(m[11]<0?b[5]:b[2])+m[15];
 if(!(w>1))return Infinity;
 return p.error*Math.hypot(m[1],m[5],m[9])*height*.5/w;
}
function weight(p,m,height,d){if(!p)return 0;const near=p.size>=128?600:p.size>=64?360:215,upper=p.size>=64?12:11,lower=p.size>=64?6.5:5;return smooth((d-near)/140)*smooth((upper-projectedError(p,m,height))/(upper-lower));}
function select(h,{matrix,planes,eye,height=1080,limit=Infinity,fade=0,ramp=1,canUse=()=>true,draw}){
 const stamp=++h.frame,stats={parents:0,leaves:0,proxies:0,roots:0,fullRoots:0,proxyTriangles:0,candidates:h.candidates};
 function emit(n,start,end,d){
  if(!n.proxy||end<=start)return;const p=n.proxy,a=p.data;
  const aFade=Number.isFinite(limit)&&fade>0?smooth((limit-Math.hypot(a[0]-eye[0],a[1]-eye[1]))/fade):1;
  a[3]=start*32+end+Math.round(p.density*31)*1024;a[15]=30+.25*aFade;
  if(aFade<=.032)return;
  draw(a);stats.proxies++;stats.proxyTriangles+=TRIS;
 }
 function choose(n,start,parentEnd,s){
  n.frame=stamp;n.end=start;const d=range(n.b,eye[0],eye[1]);
  if(!inside(n.b,planes)||d>=limit)return false;
  // A proxy near the original range/fog cutoff cannot paint beyond it:
  // use the actual children when any part approaches that boundary.
  const farthest=Math.hypot(Math.max(Math.abs(n.b[0]-eye[0]),Math.abs(n.b[3]-eye[0])),Math.max(Math.abs(n.b[1]-eye[1]),Math.abs(n.b[4]-eye[1])));
  let w=farthest>limit-fade*.20||!n.proxy?0:weight(n.proxy,matrix,height,d)*ramp;if(w>0&&!canUse(n,d))w=0;const end=start+Math.round((16-start)*w);
  n.end=end;emit(n,start,end,d);stats.roots+=n.rows.length*(end-start)/16;
  if(end===16)stats.fullRoots+=n.rows.length;
  return end<16;
 }
 for(const p of h.parents){stats.parents++;if(!choose(p,0,0))continue;for(const l of p.children){stats.leaves++;choose(l,p.end,p.end);}}
 return stats;
}
function threshold(h,r){if(!r)return 0;const p=r.parent,l=r.leaf;return Math.max(p?.frame===h.frame?p.end:0,l?.frame===h.frame?l.end:0);}
function stage(groups,flags,cards,course,climate){
 const records=[],look=[];
 for(let g=0;g<Math.min(10,groups.length);g++){const G=groups[g],card=cards[g],ids=look[g]=new Array(G.length/12);if(!card)continue;for(let i=0;i<G.length;i+=12){if(flags[g][i/12])continue;
  const r=card[0]*Math.hypot(G[i+4],G[i+5]),h=card[1]*G[i+6],center=card[2]*G[i+6];if(!(r>.5&&h>2))continue;
  const p=record(G[i],G[i+1],G[i+2],r,h,center,g,[G[i+8],G[i+9],G[i+10]],climate);ids[i/12]=p;records.push(p);}
 }
 // Never cover even a distant road corridor with aggregate canopy. The
 // packed route has ~1m station spacing; the additional padding covers
 // the entire intervening shoulder, including switchback branches.
 const road=course.road,clear=b=>{for(const r of road){const pad=r[5]+5;if(r[0]>=b[0]-pad&&r[0]<=b[3]+pad&&r[1]>=b[1]-pad&&r[1]<=b[4]+pad)return false;}return true;};
 return{h:build(records,clear),look};
}
function modelWeight(x,y,z,r,h,m,height,d){
 // Real billboard is baked from the exact source tree model. Preserve the
 // entire 60m foreground; use the projected crown width beyond it, not
 // a single hard Euclidean switch which changes with resolution.
 if(d<=60)return 1;const w=m[3]*x+m[7]*y+m[11]*(z+.45*h)+m[15],f=Math.hypot(m[1],m[5],m[9])*height*.5;
 if(!(w>1))return 1;const pixels=2*r*f/w;
 return Math.max(1-smooth((d-60)/25),smooth((pixels-32)/30));
}
const vertexBranch=`
if(int(bounds.w)==30){
  tuft=3;coverAlpha=4.*fract(bounds.w);crownRepeat=1.;profileFade=1.;
  int bits=int(placement.w+.5),band=bits%1024;hlodBand=vec2(float(band/32),float(band%32))/16.;
  hlodDensity=float(bits/1024)/31.;hlodOrigin=placement.xy;hlodSpan=scaleRot.xy;
  hlodMask=(uint(bounds.x)>>20u)|((uint(bounds.y)>>20u)<<4u)|((uint(bounds.z)>>20u)<<8u)|((uint(scaleRot.w)>>20u)<<12u);
  int id=gl_VertexID,tri=id/3,corner=id%3,k=tri%8;
  bool cap=tri<8;int ring=k,point=-1;
  bool lower=false;
  if(cap){if(corner==0)point=-1;else point=(ring+corner-1)%8;}
  else{point=corner==1?-1:(ring+(corner==2?1:0))%8;lower=corner==1;}
  vec2 xy=vec2(0.);float h=lower?.035:tint.w;vec3 normal=lower?vec3(0.,0.,-1.):vec3(0.,0.,1.);
  if(point>=0){
   float a=float(point)*.78539816339745;vec2 dir=vec2(cos(a),sin(a));
   uint rw=uint(point<4?bounds.x:bounds.y),hw=uint(point<4?bounds.z:scaleRot.w),shift=uint((point%4)*5);
   float rad=float((rw>>shift)&31u)/31.*1.15;
   h=float((hw>>shift)&31u)/31.;
   xy=dir*scaleRot.xy*rad*(lower?.91:1.);
   if(lower)h=max(.035,h-.48);
   normal=normalize(vec3(dir*(lower?1.:.51),lower?.20:.82));
  }
  P=placement.xyz+vec3(xy,h*scaleRot.z);C=tint.rgb*(lower?.77:1.);
  uv=P.xy*.19;leafNormal=normal;gl_Position=vp*vec4(P,1.);return;
}
`;
function shader(name,L,E){
 if(name==='Foliage'){
  const v='void main(){',hook=E.includes('void rallyLayer(){')?'void rallyLayer(){':v;
  L=L.replace('precision highp float;','precision highp float;\nflat out float hlodMeshBand;\n').replace(v,v+'hlodMeshBand=placement.w<-9999.?clamp((-placement.w-10000.)/16.,0.,1.):1.;');
  E=E.replace('precision highp float;','precision highp float;\nflat in float hlodMeshBand;\n').replace(hook,hook+`if(hlodMeshBand<1.){ivec2 p=ivec2(gl_FragCoord.xy);int a=2*((p.x^p.y)&1)+(p.y&1),b=2*(((p.x^p.y)>>1)&1)+((p.y>>1)&1);if((float(4*a+b)+.5)/16.>=hlodMeshBand)discard;}`);return[L,E];
 }
 if(name!=='Forest edge')return[L,E];
 const v='void main(){',f=E.includes('void rallyLayer(){')?'void rallyLayer(){':v;
 L=L.replace('precision highp float;','precision highp float;\nflat out vec2 hlodBand,hlodOrigin,hlodSpan;flat out float hlodDensity;flat out highp uint hlodMask;\n').replace(v,v+'hlodBand=vec2(0.,1.);hlodOrigin=vec2(0.);hlodSpan=vec2(1.);hlodDensity=1.;hlodMask=65535u;if(placement.w<-9999.)hlodBand.x=clamp((-placement.w-10000.)/16.,0.,1.);'+vertexBranch);
 E=E.replace('precision highp float;','precision highp float;\nflat in vec2 hlodBand,hlodOrigin,hlodSpan;flat in float hlodDensity;flat in highp uint hlodMask;\n').replace(f,f+`
 if(hlodBand.x>0.||hlodBand.y<1.){ivec2 p=ivec2(gl_FragCoord.xy);int a=2*((p.x^p.y)&1)+(p.y&1),b=2*(((p.x^p.y)>>1)&1)+((p.y>>1)&1);float q=(float(4*a+b)+.5)/16.;if(q<hlodBand.x||q>=hlodBand.y)discard;}
 `);
 const token='if(tuft==2){';if(!E.includes(token)||!L.includes('hlodBand'))throw Error('Forest HLOD shader anchor changed');
 E=E.replace(token,`if(tuft==3){
  vec2 hlodQ=(P.xy-hlodOrigin)/hlodSpan*.5+.5;ivec2 cell=ivec2(clamp(floor(hlodQ*4.),vec2(0.),vec2(3.)));uint bit=uint(cell.x+4*cell.y);
  if(((hlodMask>>bit)&1u)==0u)discard;
  // Measured coarse coverage plus irregular fixed-position micro-crown
  // openings preserve forest gaps, not an opaque terrain-colored dome.
  vec2 pos=P.xy/6.7+P.z*vec2(.053,.071),tile=floor(pos),q=fract(pos)-.5;
  float seed=fract(sin(dot(tile,vec2(127.1,311.7)))*43758.5453);
  q+=.30*(vec2(seed,fract(seed*17.31))-.5);
  float radius=sqrt(clamp(hlodDensity,0.,1.)*.31831)*1.12;
  float alpha=hlodDensity>.81?1.:1.-smoothstep(radius*.82,radius,length(q));
  float m0=texture(grit,P.xy*.47+P.z*.13).g,m1=texture(grit,P.xy*.128-P.z*.027).r;float grain=.77+.36*m0+.17*m1;m=vec4(vec3(grain),alpha);
 }else `+token);
 return[L,E];
}
return Object.freeze({record,build,buildSteps,select,threshold,stage,shader,proxy,projectedError,weight,modelWeight,pageClass,hasProxy,unpack,VERTICES,TRIS});
})();globalThis.RallyForestHLOD=RallyForestHLOD;
