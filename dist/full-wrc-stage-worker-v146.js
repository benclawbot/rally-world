/* V132 full-length stage construction. Pure deterministic selected-stage builder.
 * Road data is supplied per route; geographic DEM where available, procedural
 * scenery when not. No GPS/map requests during driving. */
(function(G){
"use strict";
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), lerp=(a,b,t)=>a+(b-a)*t, smooth=v=>{v=clamp(v,0,1);return v*v*(3-2*v)};
const noise=(x,y)=>Math.sin(x*.019+y*.012)*.51+Math.sin(x*.041-y*.027)*.26+Math.cos(x*.109+y*.083)*.14+Math.sin(x*.19-y*.117)*.09;
// V135: deterministic world-space relief, independent of camera or tile.
function hillHash(x,y){let n=Math.imul(x|0,374761393)+Math.imul(y|0,668265263)|0;n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function hillNoise(x,y){const i=Math.floor(x),j=Math.floor(y),a=smooth(x-i),b=smooth(y-j);return lerp(lerp(hillHash(i,j),hillHash(i+1,j),a),lerp(hillHash(i,j+1),hillHash(i+1,j+1),a),b);}
function cubic(a,b,c,d,t){const r=b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));return clamp(r,Math.min(b,c),Math.max(b,c));}
function makeCourse(stage, data){
 const original=data.points,N=stage.length;
 if(original.length<2||N<5000||N>100000||original.some(p=>p.length!==3||p.some(v=>!Number.isFinite(v))))throw Error('Invalid full-stage route');
 // Smooth the digitized polyline using local corner cutting only. Sparse
 // segments preserve their measured straight sections and exact endpoints.
 // Source distances remain authoritative; no stage is truncated.
 // Official map exports occasionally double back a few metres over exactly
 // the same road section before continuing. Remove only local coincident
 // loops whose entrance and exit continue in the same direction.
 let pts=original.slice(),removedLoops=0;
 for(let pass=0;pass<3;pass++){
  const clean=[];let i=0;
  while(i<pts.length){let skip=i,travel=0;const a=pts[i],prev=pts[Math.max(0,i-1)],ux=a[0]-prev[0],uy=a[1]-prev[1];
   if(i>0&&i<pts.length-3)for(let j=i+1;j<Math.min(i+28,pts.length-1);j++){
    travel+=Math.hypot(pts[j][0]-pts[j-1][0],pts[j][1]-pts[j-1][1]);if(travel>95)break;
    const b=pts[j],next=pts[j+1],vx=next[0]-b[0],vy=next[1]-b[1],gap=Math.hypot(a[0]-b[0],a[1]-b[1]);
    if(travel>13&&gap<4.3&&travel>gap*4&&(ux*vx+uy*vy)/Math.max(.001,Math.hypot(ux,uy)*Math.hypot(vx,vy))>.40)skip=j;
   }
   clean.push(a);if(skip>i)removedLoops++;i=skip+1;
  }
  pts=clean;
 }
 for(let pass=0;pass<2;pass++){
  const p=[pts[0]];for(let i=0;i<pts.length-1;i++){const a=pts[i],b=pts[i+1],dist=Math.hypot(b[0]-a[0],b[1]-a[1]);if(dist<.001)continue;const f=Math.min(.25,3.5/dist);p.push(a.map((v,k)=>lerp(v,b[k],f)),a.map((v,k)=>lerp(v,b[k],1-f)));}p.push(pts.at(-1));pts=p;
 }
 const n=pts.length,base=pts[0][2], station=new Float64Array(n);
 for(let i=1;i<n;i++)station[i]=station[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);
 const actual=station[n-1],scale=actual/N, rows=new Array(N+173);
 let j=0;
 for(let i=0;i<rows.length;i++){
  const s=(i-50)*scale;
  while(j<n-2&&station[j+1]<s)j++;
  const f=(s-station[j])/Math.max(.00001,station[j+1]-station[j]);
  const a=pts[j],b=pts[j+1],v=clamp(f,0,1);
  rows[i]=[lerp(a[0],b[0],f),lerp(a[1],b[1],f),lerp(a[2],b[2],v)-base,0,0,0];
 }
 // Tiny bounded smoothing at vertex corners; preserve the actual stage start
 // and finish. The unwrapped heading is shared by physics, road and camera.
 const temp=rows.map(r=>r.slice());
 for(let i=3;i<rows.length-3;i++){
  if(i===50||i===N+50)continue;
  for(let k=0;k<3;k++)rows[i][k]=(temp[i-3][k]+2*temp[i-2][k]+3*temp[i-1][k]+4*temp[i][k]+3*temp[i+1][k]+2*temp[i+2][k]+temp[i+3][k])/16;
 }
 // Repair near-duplicate/backtracking archive points and sharp corners
 // that cannot physically accept a car-width road. Only local neighbourhoods
 // are altered, then resample by arc length. Every published stage retains
 // the source start, finish and full station length.
 for(let pass=0;pass<6;pass++){
  const bad=new Uint8Array(rows.length),old=rows.map(r=>r.slice(0,3));
  for(let i=54;i<N+46;i++){
   const a=old[i-4],b=old[i],d=old[i+4],ux=b[0]-a[0],uy=b[1]-a[1],vx=d[0]-b[0],vy=d[1]-b[1],U=Math.hypot(ux,uy),V=Math.hypot(vx,vy);
   if(U<2.7||V<2.7||(ux*vx+uy*vy)/Math.max(.001,U*V)<.18){for(let j=Math.max(51,i-11);j<=Math.min(N+49,i+11);j++)bad[j]=1;}
  }
  for(let i=51;i<N+50;i++)if(bad[i]){
   let x=0,y=0,w=0;for(let j=-12;j<=12;j++){const q=old[clamp(i+j,50,N+50)],v=13-Math.abs(j);x+=q[0]*v;y+=q[1]*v;w+=v;}
   rows[i][0]=x/w;rows[i][1]=y/w;
  }
 }
 const arc=new Float64Array(N+1);
 for(let i=1;i<=N;i++)arc[i]=arc[i-1]+Math.hypot(rows[i+50][0]-rows[i+49][0],rows[i+50][1]-rows[i+49][1]);
 const revised=rows.map(r=>r.slice(0,3));let aidx=0;
 for(let i=0;i<=N;i++){const d=arc[N]*i/N;while(aidx<N-1&&arc[aidx+1]<d)aidx++;const f=clamp((d-arc[aidx])/Math.max(.00001,arc[aidx+1]-arc[aidx]),0,1);for(let k=0;k<3;k++)rows[i+50][k]=lerp(revised[aidx+50][k],revised[aidx+51][k],f);}
 // A few archive traces contain almost coincident U-turns. Refit only
 // those remaining high-curvature neighbourhoods with a broad local cubic.
 for(let pass=0;pass<3;pass++){
  const hot=[];let last=-100;for(let i=65;i<N+35;i++){const p=rows[i-4],q=rows[i],r=rows[i+4],a=Math.atan2(q[0]-p[0],q[1]-p[1]),b=Math.atan2(r[0]-q[0],r[1]-q[1]),ang=Math.atan2(Math.sin(b-a),Math.cos(b-a));if(Math.abs(ang)>1.30&&i-last>28){hot.push(i);last=i;}}
  if(!hot.length)break;
  for(const k of hot){
   const a=Math.max(51,k-18),b=Math.min(N+49,k+18),A=rows[a].slice(),B=rows[b].slice(),P=rows[Math.max(50,a-5)],Q=rows[Math.min(N+50,b+5)],len=Math.hypot(B[0]-A[0],B[1]-A[1]),h=clamp(len*.42,7,17);
   const r=Math.hypot(A[0]-P[0],A[1]-P[1])||1,s=Math.hypot(Q[0]-B[0],Q[1]-B[1])||1,C=[A[0]+(A[0]-P[0])*h/r,A[1]+(A[1]-P[1])*h/r],D=[B[0]-(Q[0]-B[0])*h/s,B[1]-(Q[1]-B[1])*h/s];
   for(let i=a+1;i<b;i++){const t=(i-a)/(b-a),u=1-t;for(let j=0;j<2;j++)rows[i][j]=u*u*u*A[j]+3*u*u*t*C[j]+3*u*t*t*D[j]+t*t*t*B[j];}
  }
  const lens=new Float64Array(N+1);for(let i=1;i<=N;i++)lens[i]=lens[i-1]+Math.hypot(rows[i+50][0]-rows[i+49][0],rows[i+50][1]-rows[i+49][1]);
  const copy=rows.map(r=>r.slice(0,3));let ix=0;for(let i=0;i<=N;i++){const d=lens[N]*i/N;while(ix<N-1&&lens[ix+1]<d)ix++;const f=clamp((d-lens[ix])/Math.max(.00001,lens[ix+1]-lens[ix]),0,1);for(let j=0;j<3;j++)rows[i+50][j]=lerp(copy[ix+50][j],copy[ix+51][j],f);}
 }
 // Reattach runway-style lead-in and finish runoff to the corrected tangent.
 for(const [a,b,sign,count]of [[50,51,-1,50],[N+50,N+49,1,122]]){const r=rows[a],v=rows[b],dx=r[0]-v[0],dy=r[1]-v[1],len=Math.hypot(dx,dy)||1;for(let j=1;j<=count&&a+sign*j>=0&&a+sign*j<rows.length;j++){const q=rows[a+sign*j];q[0]=r[0]+dx/len*j;q[1]=r[1]+dy/len*j;q[2]=r[2]+clamp(r[2]-v[2],-.12,.12)*j;}}
 // A regional DEM occasionally mixes the adjacent embankment with the
 // road. Constrain single-metre grade spikes while retaining the overall
 // elevation profile and route length; elevations are approximate road heights.
 for(let pass=0;pass<2;pass++){for(let i=1;i<rows.length;i++)rows[i][2]=clamp(rows[i][2],rows[i-1][2]-.29,rows[i-1][2]+.29);
 for(let i=rows.length-2;i>=0;i--)rows[i][2]=clamp(rows[i][2],rows[i+1][2]-.29,rows[i+1][2]+.29);}
 let last=0;
 for(let i=0;i<rows.length;i++){
  const a=rows[Math.max(0,i-4)],b=rows[Math.min(rows.length-1,i+4)],head=Math.atan2(b[0]-a[0],b[1]-a[1]);
  let h=head;if(i){while(h-last>Math.PI)h-=2*Math.PI;while(h-last< -Math.PI)h+=2*Math.PI;}last=h;
  const r=rows[i];r[3]=h;r[5]=stage.width||3.4;
 }
 for(let i=1;i<rows.length-1;i++){const curv=(rows[i+1][3]-rows[i-1][3])*.5;rows[i][4]=clamp(-curv*.48,-.06,.06);rows[i][5]=Math.max(1.4,Math.min(rows[i][5],.62/Math.max(.01,Math.abs(curv))));}
 const marks=[],bends=[];let at=5;
 // Group actual curvature peaks with minimum spacing, derive common co-driver
 // phrases later using the existing bank. Positive heading = right turn.
 while(at<N-8){
  const r=rows[at+50], a=rows[Math.max(0,at+40)], b=rows[Math.min(rows.length-1,at+60)];
  const turn=b[3]-a[3];if(Math.abs(turn)<.10){at+=5;continue;}
  let peak=at,max=Math.abs(turn),end=at+5;
  for(let s=at+5;s<Math.min(N-5,at+95);s+=5){const t=rows[s+60][3]-rows[s+40][3];if(Math.sign(t)!==Math.sign(turn)||Math.abs(t)<.07)break;if(Math.abs(t)>max){peak=s;max=Math.abs(t)}end=s+5;}
  const total=Math.abs(rows[Math.min(rows.length-1,end+55)][3]-rows[Math.max(0,at+40)][3]);
  const grade=max>.90||total>2.10?1:max>.65?2:max>.46?3:max>.30?4:max>.17?5:6;
  bends.push({at:peak,dir:turn>0?'right':'left',grade});at=Math.max(end+18,at+24);
 }
 const demo=[],lights=new Array(rows.length).fill(1);let s=0;
 for(let i=0;i<601;i++){const k=clamp(Math.round(s)+50,2,rows.length-3),curv=rows[k+2][3]-rows[k-2][3],speed=clamp(22-Math.abs(curv)*37,9,22);demo.push([s,speed,0,0,0,0]);s=Math.min(N-1,s+speed/30);}
 return {road:rows,length:N,demo,solid:[],lights,stage:{...stage,marks,palette:stage.palette,zones:stage.zones||[]},fullWrc:true,bends,baseElevation:base,geographicLength:actual,removedLoops};
}
// 24m station search cells, share candidate rows. Keep all nearby switchback
// segments, not just the currently driven branch.
function spatial(rows){
 const bins=new Map,cell=32,hash=(x,y)=>x*65536+y;
 for(let i=0;i<rows.length;i+=4){const r=rows[i],k=hash(Math.floor(r[0]/cell),Math.floor(r[1]/cell));let p=bins.get(k);if(!p)bins.set(k,p=[]);p.push(i);}
 function nearest(x,y,reach=2){
  let i=-1,d=Infinity;const X=Math.floor(x/cell),Y=Math.floor(y/cell);
  for(let u=-reach;u<=reach;u++)for(let v=-reach;v<=reach;v++){const p=bins.get(hash(X+u,Y+v));if(!p)continue;for(const k of p){const r=rows[k],dd=(r[0]-x)**2+(r[1]-y)**2;if(dd<d){d=dd;i=k}}}
  if(i<0)return null;let best=i;
  for(let k=Math.max(0,i-5);k<=Math.min(rows.length-1,i+5);k++){const r=rows[k],dd=(r[0]-x)**2+(r[1]-y)**2;if(dd<d){d=dd;best=k}}
  const r=rows[best],t=(x-r[0])*Math.cos(r[3])-(y-r[1])*Math.sin(r[3]),s=(x-r[0])*Math.sin(r[3])+(y-r[1])*Math.cos(r[3]);
  return {row:r,index:best,t,along:s,d:Math.sqrt(d)};
 }return {nearest,bins};
}
function openDEM(data,base){
 const dem=data.terrain;
 if(!dem)return null;
 // Compact absolute-height grid. Source cells are geographic terrain tiles.
 let values=dem.values;
 if(['int16-le-base64','predictive-int16-le-base64'].includes(dem.encoding)&&typeof values==='string'){
  const raw=typeof atob==='function'?atob(values):Buffer.from(values,'base64').toString('binary');const by=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)by[i]=raw.charCodeAt(i);
  const view=new DataView(by.buffer);values=new Int16Array(by.length/2);for(let i=0;i<values.length;i++)values[i]=view.getInt16(i*2,true);
  if(dem.encoding==='predictive-int16-le-base64'){
   const width=dem.width,scale=dem.scale||1,decoded=new Int32Array(values.length);
   for(let i=0;i<values.length;i++){const x=i%width,y=i>=width;decoded[i]=values[i]+(x?decoded[i-1]:0)+(y?decoded[i-width]:0)-(x&&y?decoded[i-width-1]:0);}
   for(let i=0;i<values.length;i++)values[i]=decoded[i]*scale;
  }
 }
 if(values?.length===dem.width*dem.height&&dem.width>1&&dem.height>1){
  const x0=dem.minX??dem.x0,y0=dem.minZ??dem.y0,dx=(dem.maxX-x0)/(dem.width-1)||dem.step,dy=(dem.maxZ-y0)/(dem.height-1)||dem.step;
  const sample=(x,y)=>{const u=(x-x0)/dx,v=(y-y0)/dy;
   // Continue the measured edge smoothly outside the downloaded 1.5km
   // apron, without claiming the outer continuation is surveyed.
   const U=clamp(u,0,dem.width-1.000001),V=clamp(v,0,dem.height-1.000001),outside=Math.hypot((u-U)*dx,(v-V)*dy);
   const a=Math.floor(U),b=Math.floor(V),i=a+b*dem.width,s=U-a,t=V-b,q=values;
   if([q[i],q[i+1],q[i+dem.width],q[i+dem.width+1]].some(h=>h<-32000))return null;
   const h=lerp(lerp(q[i],q[i+1],s),lerp(q[i+dem.width],q[i+dem.width+1],s),t);return Number.isFinite(h)?h-base+smooth(outside/620)*noise(x*.09,y*.09)*Math.min(26,outside*.021):null;};
  // Monotone bicubic interpolation of the measured grid. Original source
  // nodes remain exact; no extrapolated relief is used for road physics.
  function surface(U,V){
   U=clamp(U,0,dem.width-1.000001);V=clamp(V,0,dem.height-1.000001);
   const i=Math.floor(U),j=Math.floor(V),a=U-i,b=V-j;
   const get=(x,y)=>values[clamp(y,0,dem.height-1)*dem.width+clamp(x,0,dem.width-1)];
   const r=[];for(let v=-1;v<=2;v++){const q=[-1,0,1,2].map(u=>get(i+u,j+v));if(q.some(h=>h<-32000))return null;r.push(cubic(...q,a));}
   return cubic(...r,b)-base;
  }
  sample.detail=(x,y)=>{
   const u=(x-x0)/dx,v=(y-y0)/dy,U=clamp(u,0,dem.width-1),V=clamp(v,0,dem.height-1),h=surface(U,V);
   if(h===null)return sample(x,y);
   const ox=(u-U)*dx,oy=(v-V)*dy,out=Math.hypot(ox,oy);
   if(out<.001)return h;
   // Extend edge gradients smoothly instead of stretching a constant edge
   // height into broad straight ridges. Beyond the DEM this is estimated.
   const sx=ox?clamp((h-surface(U-Math.sign(ox),V))/dx,-.45,.45):0,
         sy=oy?clamp((h-surface(U,V-Math.sign(oy)))/dy,-.45,.45):0;
   return h+(sx*Math.abs(ox)+sy*Math.abs(oy))/(1+out/310)+smooth(out/1200)*((hillNoise(x/870,y/870)-.5)*64+(hillNoise(x/340+9,y/340)-.5)*22);
  };
  return sample;
 }return null;
}
function terrainModel(course,data){
 const rows=course.road, sp=spatial(rows), dem=openDEM(data,course.baseElevation), kind=course.stage.typ;
 const hill={fin:.08,por:.25,sar:.29,alp:.45,swe:.10,ger:.07,wal:.22}[kind]||.14;
 // RW_PLOUGH_SNOW_V138: a rounded ploughed bank rises beyond the actual
 // road edge, not inside the driven lane. Both render and contact query it.
 // Shape varies gradually over real-world distance rather than hard slabs.
 function snowBerm(x,y,q=null){
  if(kind!=='swe'||!q)return 0;
  const off=Math.max(0,q.d-q.row[5]);
  if(off<=.42||off>=5.8)return 0;
  const profile=smooth((off-.42)/1.12)*(1-smooth((off-2.35)/3.45));
  const variation=.53+.34*hillNoise(x/21+4,y/21-9)+.13*hillNoise(x/7+2,y/7+5);
  return profile*(.17+.35*variation);
 }
 function height(x,y,hint=null,known=false){
  const measured=dem?.(x,y);let q=known?hint:sp.nearest(x,y,Number.isFinite(measured)?2:3);
  if(!q&&hint&&!Number.isFinite(measured))q=hint;
  if(!q){if(Number.isFinite(measured))return measured;return noise(x*.24,y*.24)*hill*32;}
  const r=q.row,t=q.t,off=Math.max(0,q.d-r[5]),rt=r[2]+r[4]*clamp(t,-r[5]-3,r[5]+3),blend=smooth((off-5)/34);
  const local=rt+noise(x,y)*Math.min(off,15)*hill*.19+(Math.sin(x*.0038+y*.0067)+.37*Math.sin(y*.009-x*.006))*hill*off*smooth(off/24);
  const target=Number.isFinite(measured)?measured+noise(x,y)*Math.min(2,off*.032):local;
  return lerp(rt, target,blend)+snowBerm(x,y,q);
 }
 const visualFallback=data.visualTerrain?openDEM({terrain:data.visualTerrain},course.baseElevation):null;
 const fine=data.visualTerrainHighRes;
 let highDEM=null;
 if(fine?.sourceProduct?.startsWith('COP-DEM_GLO-30-DGED')&&fine.resolutionM<=40&&fine.width>1&&fine.height>1&&fine.width*fine.height<=1200000&&fine.coverage>.99){
  try{highDEM=openDEM({terrain:fine},course.baseElevation);}catch(error){highDEM=null;}
 }
 const visualDEM=highDEM||visualFallback;
 const mountain=course.stage.rallyId==='monte-carlo'||course.stage.rallyId==='corsica'||kind==='sar';
 const reliefAmp=(mountain?22:({fin:3.5,swe:4.5,ger:5,wal:9,por:13,sar:12,alp:19}[kind]||8))*(visualDEM?.45:1);
 const ruggedCache=new Map;
 function ruggedAt(x,y){
  const d=visualDEM||dem,u=x/128,v=y/128,i=Math.floor(u),j=Math.floor(v);
  const get=(a,b)=>{const k=a+','+b;if(ruggedCache.has(k))return ruggedCache.get(k);
   const X=a*128,Y=b*128,h=d?.detail(X,Y),hx=d?.detail(X+64,Y),hy=d?.detail(X,Y+64);
   const r=[h,hx,hy].every(Number.isFinite)?smooth((Math.hypot(hx-h,hy-h)/64-.15)/.65):0;
   ruggedCache.set(k,r);return r;};
  return lerp(lerp(get(i,j),get(i+1,j),smooth(u-i)),lerp(get(i,j+1),get(i+1,j+1),smooth(u-i)),smooth(v-j));
 }
 function detailHeight(x,y){
  let h=(visualDEM||dem)?.detail(x,y);if(!Number.isFinite(h))return null;
  // The verified 35m WorldDEM grid contains actual ravines and crests.
  // Do not add the old invented hillside ridge/fractal displacement on it.
  if(highDEM)return h;
  const warp=hillNoise(x/310+16,y/310-12)-.5,wx=x+warp*137,wy=y+warp*89;
  const r=1-Math.abs(2*hillNoise(wx/155,wy/155)-1);
  let sculpt=reliefAmp*((hillNoise(wx/350+3,wy/350)-.5)*.96+(r*r-.43)*.63+(hillNoise(x/73,y/73+7)-.5)*.18);
  if(mountain||kind==='por'||kind==='wal'){
   // Existing 80m DEM supplies the kilometre-scale shape; narrow crests
   // and gullies on steep, exposed country break up smooth convex blobs.
   const a=hillNoise(wx/108+3,wy/108-8),g=1-Math.abs(2*hillNoise((wx+wy*.24)/94,(wy-wx*.17)/172)-1);
   const amp=(mountain?17:kind==='por'?8:5)*ruggedAt(x,y);
   sculpt+=amp*((a-.5)*.66+(g*g-.43)*.96);
  }
  return h+sculpt;
 }
 function renderHeight(x,y,q,hint){
  const h=height(x,y,q||hint,true),w=q?smooth((q.d-94)/110):1,detail=detailHeight(x,y);
  let z=w&&Number.isFinite(detail)?lerp(h,detail,w):h;
  // A bounded, world-anchored mineral relief: mountains are weathered rock,
  // not simply a smooth elevation surface. Preserve the road/shoulders.
  if(q&&mountain){
   const off=q.d-q.row[5],mask=smooth((off-13)/27);
   const a=hillNoise(x/29+5,y/29-8),v=hillNoise(x/8.5-12,y/8.5+7);
   z+=mask*((a-.5)*2.3+(v-.5)*.86);
  }
  return z;
 }
 return {height,renderHeight,detailHeight,snowBerm,nearest:sp.nearest,sp,dem:!!dem,highRes:!!highDEM};
}
// V141: visual-only single-valued, terrain-following shoulder around folded
// inner hairpin strips. Shared world-space mask and support lattice keep
// duplicate vertices and the adjoining 64m road page boundary coordinated.
function foldRepairV141(rows,terrain,base,enabled){
 if(!enabled)return null;
 const G=2,H=new Map(),regions=new Set(),cache=new Map(),norms=new Map();
 const key=(x,y)=>x+','+y;
 const pos=(i,t)=>{const r=rows[i];return [r[0]+Math.cos(r[3])*t,r[1]-Math.sin(r[3])*t,r[2]+r[4]*t]};
 const cross=(p,q,r)=>(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);
 let folded=0;
 for(let start=10;start<rows.length-53;start+=64){
  const end=Math.min(start+64,rows.length-53);
  for(let i=start;i<end;i+=2){
   const j=Math.min(i+2,end);
   for(const side of [-1,1])for(const [a,b] of [[0,1.3],[1.3,5],[5,11]]){
    const v0=pos(i,side*(rows[i][5]+a)),v1=pos(i,side*(rows[i][5]+b)),v2=pos(j,side*(rows[j][5]+b)),v3=pos(j,side*(rows[j][5]+a));
    const P=side>0?[v0,v1,v2,v3]:[v1,v0,v3,v2];
    if(cross(P[0],P[1],P[2])>=-.000001&&cross(P[0],P[2],P[3])>=-.000001)continue;
    folded++;
    // Repair both overlapping branches, not merely their back-facing faces.
    // Inflate once by 2 m; bilinear mask adds a further continuous 2m fade.
    const x0=Math.floor(Math.min(...P.map(p=>p[0]))/G)-1,x1=Math.ceil(Math.max(...P.map(p=>p[0]))/G)+1;
    const y0=Math.floor(Math.min(...P.map(p=>p[1]))/G)-1,y1=Math.ceil(Math.max(...P.map(p=>p[1]))/G)+1;
    for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)regions.add(key(x,y));
   }
  }
 }
 const interp=(x,y,sample)=>{
  const X=x/G,Y=y/G,i=Math.floor(X),j=Math.floor(Y),a=X-i,b=Y-j;
  return lerp(lerp(sample(i,j),sample(i+1,j),a),lerp(sample(i,j+1),sample(i+1,j+1),a),b);
 };
 const mask=(x,y)=>interp(x,y,(a,b)=>+(regions.has(key(a,b))));
 const hAt=(i,j)=>{const k=key(i,j);if(!H.has(k))H.set(k,terrain.height(i*G,j*G));return H.get(k);};
 // Smooth only the local visual support between overlapping road branches.
 // Use the existing physical ground value sampled on a stable 2m lattice.
 // The road and gameplay terrain functions themselves remain byte-for-byte.
 const filtered=(i,j)=>{
  const k=key(i,j);if(cache.has(k))return cache.get(k);
  const z=(4*hAt(i,j)+2*(hAt(i-1,j)+hAt(i+1,j)+hAt(i,j-1)+hAt(i,j+1))+hAt(i-1,j-1)+hAt(i+1,j-1)+hAt(i-1,j+1)+hAt(i+1,j+1))/16;
  cache.set(k,z);return z;
 };
 const support=(x,y)=>{
  const q=terrain.nearest(x,y,2);
  if(!q)return interp(x,y,filtered);
  const off=Math.max(0,q.d-q.row[5]),h=terrain.height(x,y,q,true),soft=interp(x,y,filtered);
  // Near road edges retain the authored road plane. A folded outer strip
  // cannot paint over another branch's actual tarmac.
  return clamp(lerp(h,soft,smooth((off-.20)/1.80))-.14*smooth(off/11),h-.35,h+.22);
 };
 function edit(v,k){
  const x=v[k],y=v[k+1],o=v[k+6],z=v[k+2],weight=mask(x,y);
  if(weight<=0)return false;
  const q=terrain.nearest(x,y,2);if(!q)return false;
  const off=Math.max(0,q.d-q.row[5]),h=support(x,y);
  if(o>1e-6){
   let corrected=lerp(z,h,weight*smooth(o/.65));
   if(q.d<q.row[5]-.10)corrected=Math.min(corrected,q.row[2]+q.row[4]*q.t-.17);
   // Hard bound: do not remodel a cliff or a separated elevated hairpin.
   v[k+2]=clamp(corrected,z-.85,z+.85);
  }
  const id=key(x,y);
  let n=norms.get(id);
  if(!n){
   const e=.72,gx=(support(x-e,y)-support(x+e,y))/(2*e),gy=(support(x,y-e)-support(x,y+e))/(2*e);
   const l=Math.hypot(gx,gy,1);n=[gx/l,gy/l,1/l];norms.set(id,n);
  }
  // Same upward normal convention at shared vertices. Do not retain a
  // flipped downward-facing lighting normal from an inverted ribbon quad.
  const blend=v[k+5]<0?1:weight;
  const nx=lerp(v[k+3],n[0],blend),ny=lerp(v[k+4],n[1],blend),nz=lerp(v[k+5],n[2],blend),l=Math.hypot(nx,ny,nz)||1;
  v[k+3]=nx/l;v[k+4]=ny/l;v[k+5]=nz/l;
  // Intersecting triangles now use the same world-space material quantities.
  // Keep original road-edge UV zero, interpolate this repair only in the mask.
  if(o>1e-6)v[k+6]=lerp(o,off,weight);
  v[k+7]=lerp(v[k+7],q.index-50,weight*smooth(o/.65));
  const value=.82+.19*noise(x,y),moist=clamp(.45+.34*noise(x*.33,y*.33),0,1),rock=clamp(.1+Math.abs(q.row[4])*5+Math.abs(noise(x*.5,y*.5))*.35,0,1);
  v[k+8]=lerp(v[k+8],base[0]*value,weight);v[k+9]=lerp(v[k+9],2+moist,weight);v[k+10]=lerp(v[k+10],2+rock,weight);
  return true;
 }
 return {edit,folded,regions:regions.size,support,mask};
}

function build(stage,data){
 const c=makeCourse(stage,data),rows=c.road,N=c.length,terrain=terrainModel(c,data),kind=stage.typ,near=terrain.nearest,base=stage.palette[1], ranges=[],parts=[];let floats=0;
 const group=Array.from({length:19},()=>[]),seed=Array.from(stage.id).reduce((a,x)=>Math.imul(a,31)+x.charCodeAt(0)|0,109);
 let rndState=seed;const rnd=()=>((rndState=(Math.imul(rndState,1664525)+1013904223)>>>0)/4294967296);
 const roadColor=[.96,0,.92], points=[];let geo=[];
 const rallyRegion=stage.rallyId,mountain=rallyRegion==='monte-carlo'||rallyRegion==='corsica',dry=rallyRegion==='spain'||rallyRegion==='portugal'||rallyRegion==='corsica';
 const foldRepair=foldRepairV141(rows,terrain,base,mountain&&kind!=="swe");
 // V142 opt-in list from the locked native hairpin audit, not a map-wide
 // automatic change. The existing V141 fold mask still limits the edits to
 // actual folded inner strips. New routes may only LOWER shoulder geometry:
 // for each unchanged XY/triangle, its upper surface cannot move onto
 // previously exposed asphalt/gravel. Original mountain behavior is exact.
 const scopedFoldV142=!foldRepair&&kind!=="swe"&&["portugal-ss02","germany-ss02"].includes(stage.id)?foldRepairV141(rows,terrain,base,true):null;
 const editFoldV142=scopedFoldV142?{edit(v,i){
  const z=v[i+2],changed=scopedFoldV142.edit(v,i);
  if(changed)v[i+2]=Math.min(z,v[i+2]);
  return changed;
 }}:foldRepair;
 const colourCache=new Map;
 const cover=data.landCover;
 let coverPixels=null;
 if(cover?.width>1&&cover.height>1&&typeof cover.values==='string'){
  const b=typeof atob==='function'?atob(cover.values):Buffer.from(cover.values,'base64').toString('binary');
  if(b.length===cover.width*cover.height){coverPixels=new Uint8Array(b.length);for(let i=0;i<b.length;i++)coverPixels[i]=b.charCodeAt(i);c.stage.landCoverV136=true;}
 }
 function landAt(x,y){
  if(!coverPixels)return null;
  const u=(x-cover.minX)/(cover.maxX-cover.minX)*(cover.width-1),v=(y-cover.minZ)/(cover.maxZ-cover.minZ)*(cover.height-1);
  if(u<0||v<0||u>cover.width-1||v>cover.height-1)return null;
  const X=clamp(u,0,cover.width-1.000001),Y=clamp(v,0,cover.height-1.000001),i=Math.floor(X),j=Math.floor(Y),o=j*cover.width+i,a=X-i,b=Y-j;
  const codes=[coverPixels[o],coverPixels[o+1],coverPixels[o+cover.width],coverPixels[o+cover.width+1]],w=[(1-a)*(1-b),a*(1-b),(1-a)*b,a*b];
  let tree=0,shrub=0,bare=0,crop=0,other=0,water=0,valid=0;
  for(let k=0;k<4;k++){const q=codes[k],f=w[k];if(q===0)continue;valid+=f;if(q===10)tree+=f;else if(q===20)shrub+=f;else if(q===60||q===70)bare+=f;else if(q===40)crop+=f;else if(q===80)water+=f;else other+=f;}
  if(valid<.5)return null;
  return {tree:tree/valid,shrub:shrub/valid,bare:bare/valid,crop:crop/valid,water:water/valid,other:other/valid};
 }
 function terrainTone(p){const key=p[0]+','+p[1];let c=colourCache.get(key);if(c)return c;
  const [x,y]=p,macro=hillNoise(x/186+17,y/186-11),small=hillNoise(x/33-4,y/33+8);
  const patch=hillNoise((x+y*.17)/71+6,(y-x*.13)/103-9);
  const wet=clamp((mountain?.29:dry?.33:.50)+(macro-.5)*.42+(small-.5)*.11,0,1);
  const rock=clamp((mountain?.59:dry?.40:.24)+(patch-.5)*.58+(small-.5)*.19,0,1);
  const lc=landAt(x,y);
  c=lc?[clamp(lc.tree+.25*lc.shrub-lc.water+(['germany','spain','portugal'].includes(rallyRegion)?3.20*lc.crop:0),-1,3.2),2+clamp(wet+.16*lc.tree-.16*lc.bare,0,1),2+clamp(rock*.50+.70*lc.bare+.22*lc.shrub,0,1)]:[base[0]*(.85+.24*macro+.09*small),2+wet,2+rock];
  colourCache.set(key,c);return c;
 }
 function vertex(x,y,h,n,u,v,col,tag){
  geo.push(x,y,h,n[0],n[1],n[2],u,v,col[0],col[1],col[2],tag);
 }
 function quad(a,b,d,e,uv,col,tag,smoothNormals=false){
  const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=e[0]-a[0],vy=e[1]-a[1],vz=e[2]-a[2];
  let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;let l=Math.hypot(nx,ny,nz)||1;
  // keep expected winding; terrain road quads always positively wound
  const norm=[nx/l,ny/l,nz/l];
  for(let i=0;i<4;i++){const p=[a,b,d,e][i],t=uv[i];vertex(...p,smoothNormals?normalAt(p,norm):norm,t[0],t[1],typeof col==='function'?col(p):col,tag);}
 }
 function finish(station,nroad,far=false){if(!geo.length)return;
  let minx=Infinity,miny=Infinity,maxx=-Infinity,maxy=-Infinity;
  for(let i=0;i<geo.length;i+=12){minx=Math.min(minx,geo[i]);miny=Math.min(miny,geo[i+1]);maxx=Math.max(maxx,geo[i]);maxy=Math.max(maxy,geo[i+1]);}
  ranges.push([station,floats/12,nroad,geo.length/12,minx,miny,maxx,maxy,...(far?[131]:[])]);
  parts.push(Float32Array.from(geo));floats+=geo.length;geo=[];
 }
 function pos(i,t,dh=0){const r=rows[i];return [r[0]+Math.cos(r[3])*t,r[1]-Math.sin(r[3])*t,r[2]+r[4]*t+dh];}
 function surfColor(i,t){const r=rows[i],x=r[0],y=r[1],v=.82+.19*noise(x,y),moist=clamp(.45+.34*noise(x*.33,y*.33),0,1),rock=clamp(.1+Math.abs(r[4])*5+Math.abs(noise(x*.5,y*.5))*.35,0,1);return [base[0]*v,2+moist,2+rock];}
 function groundColor(x,y,z,slope){const wet=clamp(.49+.17*noise(x*.21,y*.21)-slope*.12,0,1),rock=clamp((slope-.15)*.95+.18+noise(x*.35,y*.35)*.12,0,1);return [base[0]*(.9+.17*noise(x,y)),2+wet,2+rock];}
 // Road samples every metre, 64m spatial render pages. Single continuous
 // ribbon uses actual geographic position and measured road elevation.
 for(let start=10;start<rows.length-53;start+=64){
  const end=Math.min(start+64,rows.length-53);
  for(let i=start;i<end;i++){
   const w=rows[i][5],W=rows[i+1][5],st=i-50;
   const a=pos(i,-w,.025),b=pos(i,w,.025),d=pos(i+1,W,.025),e=pos(i+1,-W,.025);
   // from left to right then forward: positive z-up winding.
   const uv=[[-1,st],[1,st],[1,st+1],[-1,st+1]],cross=(p,q,r)=>(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]);
   if(cross(a,b,d)>=0&&cross(a,d,e)>=0)quad(a,b,d,e,uv,roadColor,1);
   else{for(const [p,q,r,u,v,w]of [[a,b,d,uv[0],uv[1],uv[2]],[a,d,e,uv[0],uv[2],uv[3]]]){if(cross(p,q,r)>=0)quad(p,q,r,r,[u,v,w,w],roadColor,1);else quad(p,r,q,q,[u,w,v,v],roadColor,1);}}
  }
  const nr=geo.length/12;
  // 3 bands from road edge to spatial DEM; outer band blends smoothly.
  for(let i=start;i<end;){
   // RW_SNOW_BUDGET_V139: exact 4m spans only where road centerline and
   // elevation are almost linear. Curves/crests retain the original 2m
   // snowbank tessellation. Original terrain/physical berm is untouched.
   let step=2;
   if(kind==='swe'&&i+4<=end){
    const a=rows[i],m=rows[i+2],b=rows[i+4];
    const bend=Math.abs(Math.atan2(Math.sin(b[3]-a[3]),Math.cos(b[3]-a[3])));
    const lateral=Math.hypot(m[0]-(a[0]+b[0])*.5,m[1]-(a[1]+b[1])*.5);
    const vertical=Math.abs(m[2]-(a[2]+b[2])*.5);
    const bank=Math.abs(m[4]-(a[4]+b[4])*.5);
    if(bend<.105&&lateral<.105&&vertical<.065&&bank<.018)step=4;
   }
   const j=Math.min(i+step,end),w=rows[i][5],W=rows[j][5],st=i-50,ss=j-50;
   for(const sign of [-1,1]){
    for(const [a,b] of (kind==="swe"?[[0,.42],[.42,1.3],[1.3,2.35],[2.35,3.7],[3.7,5.8],[5.8,11]]:[[0,1.3],[1.3,5],[5,11]])){
     const p=(k,o)=>{const q=pos(k,sign*(rows[k][5]+o));if(kind==="swe"){
      const near=terrain.nearest(q[0],q[1],2),bank=terrain.snowBerm(q[0],q[1],near);
      const h=terrain.height(q[0],q[1],near,true);
      q[2]=lerp(q[2],h-bank,smooth(o/8))+bank-.14*smooth(o/11);
     }else q[2]=lerp(q[2],terrain.height(q[0],q[1]),smooth(o/8))-.14*smooth(o/11);
     return q;};
     const v0=p(i,a),v1=p(i,b),v2=p(j,b),v3=p(j,a),uv=[[a,st],[b,st],[b,ss],[a,ss]],cc=surfColor(i,sign*a);
     if(sign>0)quad(v0,v1,v2,v3,uv,cc,2);else quad(v1,v0,v3,v2,[uv[1],uv[0],uv[3],uv[2]],cc,2);
    }
   }
   i=j;
  }
  if(editFoldV142)for(let k=nr*12;k<geo.length;k+=12)editFoldV142.edit(geo,k);
  finish(start-50+32,nr);
 }
 // Terrain: one world-space tile grid, no intersecting corridor strip on a
 // nearby hairpin. Fine cells near the road and an apron all around. Edge
 // subdivisions conform to neighbours to avoid cracks. Coarse DEM coverage
 // is independent of stage length and is culled in existing engine.
 const TILE=64, tiles=new Map(),key=(a,b)=>a+','+b;
 for(let i=0;i<rows.length;i+=48){const r=rows[i],X=Math.floor(r[0]/TILE),Y=Math.floor(r[1]/TILE);
  for(let u=-15;u<=15;u++)for(let v=-15;v<=15;v++){
   const a=X+u,b=Y+v,d=Math.hypot((a+.5)*TILE-r[0],(b+.5)*TILE-r[1]);
   if(d>970)continue;const h=key(a,b),n=d<72?8:d<150?4:d<440?2:1,old=tiles.get(h);
   if(!old||n>old.n)tiles.set(h,{a,b,n,st:i-50,hint:{row:r,index:i,t:0,d}});
  }
 }
 // A second coarse world-space perimeter reaches past the camera's far
 // plane. Fill 64m parents beside the detailed grid, then 256m terrain
 // outside it. No flat backdrop holes along exposed mountainsides.
 const parents=new Map,nearParents=new Set;
 for(const t of tiles.values())nearParents.add(key(Math.floor(t.a/4),Math.floor(t.b/4)));
 for(let i=0;i<rows.length;i+=192){const r=rows[i],X=Math.floor(r[0]/256),Y=Math.floor(r[1]/256);
  for(let u=-18;u<=18;u++)for(let v=-18;v<=18;v++){
   const a=X+u,b=Y+v,d=Math.hypot((a+.5)*256-r[0],(b+.5)*256-r[1]);if(d>4650)continue;
   const k=key(a,b),prev=parents.get(k);if(!prev||d<prev.d)parents.set(k,{a,b,d,st:i-50,hint:{row:r,index:i,t:0,d}});
  }
 }
 for(const p of parents.values())if(nearParents.has(key(p.a,p.b))){
  for(let u=0;u<4;u++)for(let v=0;v<4;v++){const a=p.a*4+u,b=p.b*4+v,k=key(a,b);if(!tiles.has(k))tiles.set(k,{a,b,n:1,st:p.st,hint:p.hint});}
 }
 // Cache elevation by shared sample, including stitched tile boundaries.
 const hcache=new Map;
 const vert=(x,y,hint)=>{
  const k=x+','+y;let z=hcache.get(k);if(z!==undefined)return [x,y,z];
  const q=near(x,y,2),h=terrain.renderHeight(x,y,q,hint);
  // lowered underlay prevents a coarse terrain vertex from poking above
  // independently detailed road and shoulder ribbon.
  const cut=q?2.0*(1-smooth((q.d-q.row[5]-4)/12)):0;
  z=h-.035-cut;hcache.set(k,z);return [x,y,z];
 };
 const normals=new Map;
 function normalAt(p,fallback){
  const k=p[0]+','+p[1];if(normals.has(k))return normals.get(k);
  const x=p[0],y=p[1],s=18,a=terrain.detailHeight(x-s,y),b=terrain.detailHeight(x+s,y),c=terrain.detailHeight(x,y-s),d=terrain.detailHeight(x,y+s);
  if(![a,b,c,d].every(Number.isFinite))return fallback;
  const nx=(a-b)/(2*s),ny=(c-d)/(2*s),L=Math.hypot(nx,ny,1);
  const q=[nx/L,ny/L,1/L];normals.set(k,q);return q;
 }
 const region=t=>[t.n===1?1:0,Math.floor(t.a/4),Math.floor(t.b/4)];
 const sorted=[...tiles.values()].sort((a,b)=>{const v=region(a),w=region(b);return v[0]-w[0]||v[1]-w[1]||v[2]-w[2]||a.a-b.a||a.b-b.b});
 let regionKey=null,regionStation=0,regionFar=false;
 for(const tile of sorted){
  const k=region(tile).join(',');if(regionKey!==k){finish(regionStation,0,regionFar);regionKey=k;regionStation=tile.st;regionFar=tile.n===1;}

  const {a,b,n,st,hint}=tile,X=a*TILE,Y=b*TILE,step=TILE/n;
  const ns=[tiles.get(key(a,b-1))?.n||n,tiles.get(key(a+1,b))?.n||n,tiles.get(key(a,b+1))?.n||n,tiles.get(key(a-1,b))?.n||n];
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const x=X+i*step,y=Y+j*step,ctr=vert(x+step/2,y+step/2,hint);
   const edge=[[x,y,1,0,j===0?ns[0]:n],[x+step,y,0,1,i===n-1?ns[1]:n],[x+step,y+step,-1,0,j===n-1?ns[2]:n],[x,y+step,0,-1,i===0?ns[3]:n]];
   const ring=[];for(const [ex,ey,dx,dy,m]of edge){const div=Math.max(1,m/n);for(let w=0;w<div;w++)ring.push(vert(ex+dx*step*w/div,ey+dy*step*w/div,hint));}
   const slope=Math.max(...ring.map(q=>Math.abs(q[2]-ctr[2])/Math.max(1,Math.hypot(q[0]-ctr[0],q[1]-ctr[1])))),cc=terrainTone,uv=p=>[Math.max(8,Math.hypot(p[0]-hint.row[0],p[1]-hint.row[1])),st];
   const smoothN=hint.d>220;
   if(ring.length===4)quad(...ring,ring.map(uv),cc,2,smoothN);else for(let k=0;k<ring.length;k++){const p=ring[k],q=ring[(k+1)%ring.length];quad(ctr,p,q,q,[uv(ctr),uv(p),uv(q),uv(q)],cc,2,smoothN);}
  }
  // Preserve shadow-caster distinction for far terrain; only near cells
  // participate in local reflection/shadow passes.
 }
 finish(regionStation,0,regionFar);
 // Coarse outer cells stitch to the 64m inner grid using four edge samples.
 // They inherit the same exact height function, so the seam has zero gaps.
 let outerKey=null,outerStation=0;
 const outer=[...parents.values()].filter(p=>!nearParents.has(key(p.a,p.b))).sort((a,b)=>Math.floor(a.a/4)-Math.floor(b.a/4)||Math.floor(a.b/4)-Math.floor(b.b/4)||a.a-b.a||a.b-b.b);
 const refinedOuter=new Set();
 if(mountain){
  const candidates=[];
  for(const p of outer){if(p.d<2300||p.d>4400)continue;
   const X=p.a*256,Y=p.b*256,pts=[[X,Y],[X+256,Y],[X+256,Y+256],[X,Y+256],[X+128,Y+128]].map(q=>terrain.detailHeight(...q));
   if(!pts.every(Number.isFinite))continue;
   const [a,b,c,d,m]=pts,curv=Math.abs(m-(a+b+c+d)*.25),slope=(Math.max(a,b,c,d,m)-Math.min(a,b,c,d,m))/256;
   const score=curv+Math.min(.90,slope)*19;
   if(score>16)candidates.push([key(p.a,p.b),score]);
  }
  candidates.sort((a,b)=>b[1]-a[1]);
  // At most 350 extra cells (~17k quads/68k vertices), and never more
  // than 5% of outer cells. This adds no draw calls or runtime simulation.
  for(const p of candidates.slice(0,Math.min(350,Math.ceil(outer.length*.05))))refinedOuter.add(p[0]);
 }
 const fineOuter=new Set();
 if(terrain.highRes){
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
 const outerN=(a,b)=>{if(nearParents.has(key(a,b)))return 4;const q=parents.get(key(a,b));return q?(fineOuter.has(key(a,b))?8:q.d<2300||refinedOuter.has(key(a,b))?4:2):1;};
 for(const p of outer){const {a,b,st,hint}=p,rg=Math.floor(a/4)+','+Math.floor(b/4);
  if(rg!==outerKey){finish(outerStation,0,true);outerKey=rg;outerStation=st;}
  const X=a*256,Y=b*256,n=outerN(a,b),step=256/n,ns=[outerN(a,b-1),outerN(a+1,b),outerN(a,b+1),outerN(a-1,b)];
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const x=X+i*step,y=Y+j*step,edge=[[x,y,1,0,j===0?ns[0]:n],[x+step,y,0,1,i===n-1?ns[1]:n],[x+step,y+step,-1,0,j===n-1?ns[2]:n],[x,y+step,0,-1,i===0?ns[3]:n]],ring=[];
   for(const [ex,ey,dx,dy,m]of edge){const div=Math.max(1,m/n);for(let w=0;w<div;w++)ring.push(vert(ex+dx*step*w/div,ey+dy*step*w/div,hint));}
   const c=vert(x+step/2,y+step/2,hint),slope=Math.max(...ring.map(r=>Math.abs(r[2]-c[2])/Math.max(1,Math.hypot(r[0]-c[0],r[1]-c[1])))),cc=terrainTone,uv=r=>[Math.max(8,Math.hypot(r[0]-hint.row[0],r[1]-hint.row[1])),st];
   if(ring.length===4)quad(...ring,ring.map(uv),cc,2,true);else for(let k=0;k<ring.length;k++){const q=ring[k],r=ring[(k+1)%ring.length];quad(c,q,r,r,[uv(c),uv(q),uv(r),uv(r)],cc,2,true);}
  }
 }
 finish(outerStation,0,true);
 // Regional houses use the same Blender-authored kit as the existing game.
 // Their locations are illustrative where surveyed building footprints are not available.
 const houseSites=[];
 if(data.house?.length&&data.house.length%48===0){
  const mesh=data.house,houseDims=data.houseDims||[6,8,4],typSeed=seed>>>0;
  for(let st=650+(typSeed%380);st<N-300;st+=850+(Math.abs(Math.sin(st*.009))*940|0)){
   const j=st+50,r=rows[j],side=rnd()>.5?1:-1,offset=side*(r[5]+17+rnd()*22),p=pos(j,offset);
   const q=near(p[0],p[1],2);if(!q||q.d<q.row[5]+9)continue;
   const h=terrain.height(p[0],p[1],q),co=Math.cos(r[3])*side,si=Math.sin(r[3])*side,scale=.78+rnd()*.36;
   // Keep original authored vertices, normals, UVs, trim/material IDs.
   for(let i=0;i<mesh.length;i+=12){const x=mesh[i]*scale,y=mesh[i+1]*scale,z=mesh[i+2]*scale;geo.push(p[0]+co*x+si*y,p[1]-si*x+co*y,h+z,co*mesh[i+3]+si*mesh[i+4],-si*mesh[i+3]+co*mesh[i+4],mesh[i+5],...mesh.slice(i+6,i+12));}
   houseSites.push([p[0],p[1],7*scale]);finish(st,0);
  }
 }
 // Region-dependent forests/clumps along each road. Deterministic world
 // positions and clearance test against ALL road branches.
 const density={fin:1,swe:.92,wal:.74,por:.65,sar:.58,ger:.60,alp:.46}[kind]||.6;
 const used=new Set();
 function standTint(x,y,g,shade){
  if(g>=10)return [shade,shade,shade];
  const cohort=hillNoise(x/164+19,y/164-6),individual=hillHash(Math.round(x*2),Math.round(y*2));
  const warm=(cohort-.5)*.22+(individual-.5)*.08;
  const cool=(cohort-.5)*.10;
  const dim=shade*(.92+.13*cohort+.06*individual);
  return [clamp(dim*(1+warm),.56,1.12),clamp(dim*(1-cool*.34),.58,1.05),clamp(dim*(1-warm*.69+cool),.54,1.10)];
 }
 function plant(s,side,dist,g,size){
  const row=rows[s],p=pos(s,side*(row[5]+dist));const q=near(p[0],p[1],2);
  if(!q||q.d<q.row[5]+(g<10?1.7:.55)||houseSites.some(h=>(h[0]-p[0])**2+(h[1]-p[1])**2<h[2]**2))return;
  const floor=terrain.renderHeight(p[0],p[1],q,q);
  const k=Math.round(p[0]/(g<10?3:1))+','+Math.round(p[1]/(g<10?3:1))+','+(g<10?'t':'p');if(used.has(k))return;used.add(k);
  const angle=rnd()*Math.PI*2,shade=.80+rnd()*.2;
  const zscale=size*(.82+rnd()*.36),phase=.6+rnd()*.6,lc=landAt(p[0],p[1]);
  if(lc&&dist>=8&&g<10&&lc.tree+.35*lc.shrub<.22)return;
  if(lc&&dist>=8&&lc.water>.65)return;
  group[g].push(p[0],p[1],floor-.04,s-50,size*Math.cos(angle),size*Math.sin(angle),zscale,phase,...standTint(p[0],p[1],g,shade),1);
  if(g<10&&dist<6)c.solid.push([s-50,side*(row[5]+dist),.23*size]);
 }
 for(let s=50;s<N+50;s+=5){for(const side of [-1,1]){
  const field=.50+.50*Math.sin(rows[s][0]*.021+rows[s][1]*.013);
  if(rnd()<density*(.22+.78*field)){const g=(kind==='fin'||kind==='swe'||kind==='alp')?Math.floor(rnd()*6):4+Math.floor(rnd()*6);plant(s,side,3+rnd()*58,g,.75+rnd()*.52);}
  if(rnd()<density*.83*field+.13)plant(s,side,15+rnd()*104,Math.floor(rnd()*10),.75+rnd()*.58);
  if(rnd()<.76)plant(s,side,1.05+rnd()*10,10+Math.floor(rnd()*5),.62+rnd()*.65);
  if(kind!=='swe'){if(rnd()<.92)plant(s,side,.65+rnd()*3.5,15+Math.floor(rnd()*4),.37+rnd()*.64);if(rnd()<.72)plant(s+Math.floor(rnd()*4),side,1+rnd()*7,15+Math.floor(rnd()*4),.30+rnd()*.54);}
 }}
 // Regional forest belts, sampled in world-space patches, not identical
 // evenly spaced roadside saplings. Existing road-side trees/colliders are untouched.
 const beltProfiles={
   'finland':[.92,.91,1.35], 'estonia':[.85,.78,1.18],
   'sweden':[.90,.81,1.20], 'wales':[.85,.65,1.15],
   'portugal':[.79,.55,1.12], 'spain':[.56,.41,1.02],
   'corsica':[.64,.44,1.12], 'monte-carlo':[.63,.55,1.12],
   'germany':[.58,.44,1.10]
 },profile=beltProfiles[rallyRegion]||[.62,.60,1.05];
 for(let s=64;s<N+30;s+=4){const row=rows[s],x=row[0],y=row[1];
  for(const side of [-1,1])for(let lane=0;lane<2;lane++){
   // Stable large clearings and dense forest interiors. No camera dependence.
   const field=.68*hillNoise((x+side*65)/170,(y+lane*49)/170)+.32*hillNoise(x/43+side*13,y/58+lane*7);
   const offset=7.4+lane*25+rnd()*18;
   const location=pos(s,side*(row[5]+offset)),lc=landAt(location[0],location[1]);
   const canopy=lc?clamp(lc.tree+.18*lc.shrub,0,1):smooth((field-.23)/.42);
   if(rnd()>profile[0]*canopy)continue;
   const g=rnd()<profile[1]?Math.floor(rnd()*5):5+Math.floor(rnd()*5);
   const size=(.87+rnd()*.61)*profile[2];
   plant(s,side,offset,g,size);
  }
 }
 // Low, irregular roadside growth gives visible depth to gravel shoulders.
 // Avoid the ploughed Swedish snow and areas classified as bare/water.
 if(kind!=='swe')for(let s=57;s<N+35;s+=3)for(const side of [-1,1]){
  const row=rows[s],off=.95+rnd()*3.9,p=pos(s,side*(row[5]+off)),lc=landAt(p[0],p[1]);
  const cover=lc?Math.max(0,1-lc.water-lc.bare*.88):(.42+.58*hillNoise(row[0]/29,row[1]/29));
  if(rnd()<cover*.66)plant(s,side,off,15+Math.floor(rnd()*4),.43+rnd()*.68);
 }
 // Embedded, irregular exposed rock outcrops in the mountain/Atlantic
 // scenery. Use the existing rocky surface material; keep all branches clear.
 if(mountain||rallyRegion==='portugal'||rallyRegion==='spain'){
  for(let st=95;st<N-90;st+=28){
   const j=st+50,row=rows[j],side=rnd()>.5?1:-1;
   const field=hillNoise(row[0]/68+9,row[1]/64-4);
   if(field<(mountain?.37:.62)||rnd()>(mountain?.81:.47))continue;
   const off=16+rnd()*16,p=pos(j,side*(row[5]+off));
   const q=near(p[0],p[1],2);if(!q||q.d<q.row[5]+13||houseSites.some(h=>Math.hypot(h[0]-p[0],h[1]-p[1])<h[2]+5))continue;
   const lc=landAt(p[0],p[1]);if(lc&&lc.tree>.70)continue;
   const h=terrain.renderHeight(p[0],p[1],q,q),radius=2.1+rnd()*3.2,gradient=Math.max(Math.abs(terrain.height(p[0]+5,p[1])-h),Math.abs(terrain.height(p[0],p[1]+5)-h))/5;
   if(gradient<.19)continue;
   const height=radius*(.28+rnd()*.32),a=rnd()*6.283;
   // Asymmetric layered boulder silhouette, bevels and fractured faces
   // (four rings, individually irregular outline; no repeated upright prisms).
   const layers=Array.from({length:5},()=>[]),segments=13,aspect=.59+rnd()*.29;
   for(let k=0;k<segments;k++){const t=a+k*6.283/segments+(rnd()-.5)*.12,rr=radius*(.67+rnd()*.53),cx=Math.cos(t)*rr,cy=Math.sin(t)*rr*aspect;
    const skew=(rnd()-.5)*.4;
    for(let l=0;l<5;l++){const factor=[1.,.99,.86,.62,.22][l],shake=(rnd()-.5)*.33;layers[l].push([p[0]+cx*factor+shake+skew*l*.23,p[1]+cy*factor+shake,h+[-.95,.18,height*.37,height*.76,height*.96][l]+(rnd()-.5)*.48]);}
   }
   const baseTint=mountain?[.50,.49,.46]:[.53,.48,.41],uv=[[0,0],[1,0],[1,1],[0,1]];
   for(let k=0;k<segments;k++){const n=(k+1)%segments,col=baseTint.map(q=>q*(.92+rnd()*.16));
    for(let l=0;l<4;l++)quad(layers[l][k],layers[l][n],layers[l+1][n],layers[l+1][k],uv,col,21);
    const top=[p[0]+.12,p[1]-.28,h+height];quad(layers[4][k],layers[4][n],top,top,uv,col,21);
   }
   finish(st,0);
  }
 }
 // V135: compact world-space scattered copses beyond the roadside zone.
 // Existing tree impostors, culling, and HLOD handle the extra scenery;
 // no new geometry format, collider, or road modification.
 const forestDensity={fin:.83,swe:.72,wal:.67,por:.78,ger:.59,sar:.34,alp:.27}[kind]||.55,candidates=[];
 for(const tile of tiles.values()){
  const {a,b,hint}=tile;if(hint.d<115||hint.d>480)continue;
  const field=hillNoise(a*.43+11,b*.43-8)*.65+hillNoise(a*.17,b*.17)*.35;
  const tileCover=landAt((a+.5)*64,(b+.5)*64);if(tileCover?tileCover.tree+.20*tileCover.shrub<.30:field<.22+(1-forestDensity)*.55)continue;
  for(let j=0;j<(tileCover?9:5);j++){
   const u=hillHash(a*11+j,b*7+31),v=hillHash(a*7+21,b*13+j),x=(a+.08+.84*u)*64,y=(b+.08+.84*v)*64;
   const nearby=near(x,y,2);if(nearby&&nearby.d<110)continue;const lc=landAt(x,y);if(lc&&lc.tree+.24*lc.shrub<.35)continue;
   const shade=.68+.24*hillHash(a*5+j,b*9),size=.72+.48*hillHash(a*17,b+5*j),angle=hillHash(a*3+j,b*11)*Math.PI*2;
   const g=kind==='fin'||kind==='swe'||kind==='alp'?Math.floor(hillHash(a+j,b)*5):kind==='por'?Math.floor(hillHash(a+j,b)*7):Math.floor(hillHash(a+j,b)*10);
   candidates.push({hash:hillHash(a*19+j,b*23),x,y,g,size,angle,shade,hint,st:tile.st,tile});
  }
 }
 // Select a globally distributed fixed budget; all stages retain distant
 // woodland rather than exhausting the budget at the first kilometres.
 candidates.sort((a,b)=>a.hash-b.hash);
 const cap=Math.min(candidates.length,Math.ceil(N*(coverPixels?.25:.19)));
 const selected=candidates.slice(0,cap).sort((a,b)=>Math.floor(a.x/128)-Math.floor(b.x/128)||Math.floor(a.y/128)-Math.floor(b.y/128)||a.st-b.st);
 function canopyGround(p){
  const {a,b,n,hint}=p.tile,X=a*64,Y=b*64,step=64/n,i=clamp(Math.floor((p.x-X)/step),0,n-1),j=clamp(Math.floor((p.y-Y)/step),0,n-1),x=X+i*step,y=Y+j*step;
  const ns=[tiles.get(key(a,b-1))?.n||n,tiles.get(key(a+1,b))?.n||n,tiles.get(key(a,b+1))?.n||n,tiles.get(key(a-1,b))?.n||n];
  const edge=[[x,y,1,0,j===0?ns[0]:n],[x+step,y,0,1,i===n-1?ns[1]:n],[x+step,y+step,-1,0,j===n-1?ns[2]:n],[x,y+step,0,-1,i===0?ns[3]:n]],ring=[];
  for(const [ex,ey,dx,dy,m]of edge){const div=Math.max(1,m/n);for(let k=0;k<div;k++)ring.push(vert(ex+dx*step*k/div,ey+dy*step*k/div,hint));}
  const c=vert(x+step/2,y+step/2,hint),tris=ring.length===4?[[ring[0],ring[1],ring[2]],[ring[0],ring[2],ring[3]]]:ring.map((q,k)=>[c,q,ring[(k+1)%ring.length]]);
  for(const [a,b,d] of tris){const ux=b[0]-a[0],uy=b[1]-a[1],vx=d[0]-a[0],vy=d[1]-a[1],dx=p.x-a[0],dy=p.y-a[1],den=ux*vy-uy*vx;if(Math.abs(den)<1e-8)continue;const u=(dx*vy-dy*vx)/den,v=(ux*dy-uy*dx)/den;if(u>=-1e-6&&v>=-1e-6&&u+v<=1+1e-6)return a[2]+u*(b[2]-a[2])+v*(d[2]-a[2]);}
  return c[2];
 }
 for(const p of selected){const h=canopyGround(p);
  group[p.g].push(p.x,p.y,h-.12,p.st,p.size*Math.cos(p.angle),p.size*Math.sin(p.angle),p.size*(.86+.25*hillNoise(p.x/115,p.y/115)),.82,...standTint(p.x,p.y,p.g,p.shade),1);
 }
 
 // V138 agricultural identity. WorldCover class 40 = crop cover, not crop type.
 // ADAC documents the three Mosel wine stages; only confidently agricultural
 // parcels on those routes may contain vine-like rows. Les Garrigues Altes
 // has regionally documented olive agriculture; elsewhere use generic fields.
 // Never claims surveyed parcel geometry, planted species or precise positions.
 // RW_OSM_VINEYARD_V143: separable ODbL derived layer; only the mapped
 // pilot stage and valid authenticated source participate. Polygon edges,
 // not arbitrary world grid, constrain planting; direction is inferred.
 const osmLayerV143=data.osmVineyardV143;
 const osmPolygonsV143=(stage.id==='germany-ss17'&&osmLayerV143?.stage===stage.id&&osmLayerV143.version===1&&
  Array.isArray(osmLayerV143.origin)&&osmLayerV143.origin[0]===data.origin?.[0]&&osmLayerV143.origin[1]===data.origin?.[1]&&
  Array.isArray(osmLayerV143.vineyards)&&osmLayerV143.vineyards.length>0&&osmLayerV143.vineyards.length<=160&&
  osmLayerV143.vineyards.every(p=>Number.isSafeInteger(p.way)&&Number.isFinite(p.axis)&&p.axis>=0&&p.axis<=Math.PI&&Number.isFinite(p.area)&&p.area>50&&p.area<2000000&&
   Array.isArray(p.bbox)&&p.bbox.length===4&&p.bbox.every(v=>Number.isFinite(v)&&Math.abs(v)<100000)&&
   Array.isArray(p.ring)&&p.ring.length>=3&&p.ring.length<=1024&&p.ring.every(v=>Array.isArray(v)&&v.length===2&&v.every(x=>Number.isFinite(x)&&Math.abs(x)<100000))))
  ?osmLayerV143.vineyards:null;
 function mappedVineyardV143(x,y){
  if(!osmPolygonsV143)return null;
  for(const p of osmPolygonsV143){
   if(x<p.bbox[0]||x>p.bbox[2]||y<p.bbox[1]||y>p.bbox[3])continue;
   let inside=false;
   for(let i=0,j=p.ring.length-1;i<p.ring.length;j=i++){
    const a=p.ring[i],b=p.ring[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inside=!inside;
   }
   if(inside)return p;
  }return null;
 }
 let agricultureV138={vinePlots:0,vines:0,olivePlots:0,olives:0,postCount:0,minClearance:999,maxSeatError:0,plotStations:[],...(osmPolygonsV143?{mappedVineyardV143:true,mappedVineyardIds:[],mappedPlantCount:0}: {})};
 const wineStage=stage.rallyId==='germany'&&['germany-ss02','germany-ss03','germany-ss17'].includes(stage.id);
 const oliveStage=stage.id==='spain-ss03'&&stage.rallyId==='spain';
 const dhrBack=stage.id==='germany-ss17',agriReach=dhrBack?10:2,agriMax=dhrBack?300:90;
 if(coverPixels&&(wineStage||oliveStage)){
  const cells=new Map(),agriUsed=new Set(),grid=4;
  function occupancy(x,y,r){const k=Math.floor(x/grid)+','+Math.floor(y/grid);let b=cells.get(k);if(!b)cells.set(k,b=[]);b.push([x,y,r]);}
  function clear(x,y,r){const X=Math.floor(x/grid),Y=Math.floor(y/grid);for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)for(const p of cells.get((X+a)+','+(Y+b))||[])if((p[0]-x)**2+(p[1]-y)**2<(r+p[2])**2)return false;return true;}
  for(let g=0;g<group.length;g++)for(let i=0;i<group[g].length;i+=12){const a=group[g],size=Math.hypot(a[i+4],a[i+5]);occupancy(a[i],a[i+1],g<10?Math.min(3.5,1.6*size):Math.min(.85,.40*size));}
  function candidate(x,y,r,angle,polygon=null){
   if(polygon&&[ [x,y],[x-r,y],[x+r,y],[x,y-r],[x,y+r] ].some(p=>mappedVineyardV143(...p)?.way!==polygon.way))return null;
   const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64)));if(!tile||tile.n<2)return null;
   const lc=landAt(x,y),q=near(x,y,agriReach);if(!lc||(!polygon&&(lc.crop<.82||lc.tree>.12))||lc.water>.04||!q||q.d<q.row[5]+13+r||q.d>agriMax||!clear(x,y,r)||houseSites.some(h=>Math.hypot(x-h[0],y-h[1])<h[2]+r+2))return null;
   const k=Math.round(x*2)+','+Math.round(y*2);if(agriUsed.has(k))return null;
   const height=canopyGround({x,y,tile});if(!Number.isFinite(height))return null;
   return {x,y,height,tile,q,k,angle,r};
  }
  const plots=[];
  for(const tile of tiles.values()){
   if(tile.hint.d>(dhrBack?280:85)||tile.n<(dhrBack?2:4))continue;
   const a=tile.a,b=tile.b,x=(a+.5)*64,y=(b+.5)*64,lc=landAt(x,y);
   if(!lc||(!osmPolygonsV143&&(lc.crop<.84||lc.tree>.12))||lc.water>.04)continue;
   const q=near(x,y,agriReach);if(!q||q.d<q.row[5]+19||q.d>(dhrBack?275:76))continue;
   const ch=terrain.height(x,y,q),slope=Math.hypot(terrain.height(x+4,y,q)-ch,terrain.height(x,y+4,q)-ch)/4;
   if(!Number.isFinite(slope)||slope>(wineStage?.77:.24))continue;
   // Each approximate field has a stable axis matching its texture furrows.
   const polygon=osmPolygonsV143?mappedVineyardV143(x,y):null;
   if(osmPolygonsV143&&!polygon)continue;
   const axis=polygon?polygon.axis:(((a*17+b*31)%4+4)%4)*Math.PI*.25;
   plots.push({tile,x,y,axis,polygon,st:q.index-50,rand:hillHash(a+813,b-197)});
  }
  if(osmPolygonsV143){
   // Narrow real hillside parcels are frequently smaller than a 64 m
   // WorldCover tile. Sample deterministic interior plot candidates in
   // the actual polygons; the exact source polygon still protects all
   // individual stems. Actual OSM land-use wins over coarser raster
   // crop classification, but water/terrain/tree occupancy stay guarded.
   for(const polygon of osmPolygonsV143){
    const bb=polygon.bbox,step=Math.max(12,Math.sqrt(Math.max(1,polygon.area)/160));let local=[];
    for(let y=bb[1]+step*.5;y<bb[3];y+=step)for(let x=bb[0]+step*.5;x<bb[2];x+=step){
     if(mappedVineyardV143(x,y)?.way!==polygon.way)continue;
     const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64))),lc=landAt(x,y),q=near(x,y,agriReach);
     if(!tile||tile.n<2||!lc||lc.water>.04||!q||q.d<q.row[5]+17||q.d>agriMax)continue;
     const ch=terrain.height(x,y,q),slope=Math.hypot(terrain.height(x+4,y,q)-ch,terrain.height(x,y+4,q)-ch)/4;
     if(!Number.isFinite(slope)||slope>.77)continue;
     local.push({tile,x,y,axis:polygon.axis,polygon,st:q.index-50,rand:hillHash(Math.round(x),Math.round(y)),near:q.d});
    }
    local.sort((a,b)=>a.near-b.near||a.rand-b.rand);plots.push(...local.slice(0,24));
   }
  }
  plots.sort((a,b)=>a.st-b.st||((a.near??999)-(b.near??999))||a.rand-b.rand);
  const cap=Math.min(wineStage?85:36,Math.ceil(N/(wineStage?270:430))),accepted=[];
  let previous=-99999;
  function putPlant(p,g,hscale,wscale,shade){
   group[g].push(p.x,p.y,p.height-.055,p.q.index-50,wscale*Math.cos(p.angle),wscale*Math.sin(p.angle),hscale,.83,...standTint(p.x,p.y,g,shade),1);
   occupancy(p.x,p.y,p.r);agriUsed.add(p.k);
   agricultureV138.minClearance=Math.min(agricultureV138.minClearance,p.q.d-p.q.row[5]);
   agricultureV138.maxSeatError=Math.max(agricultureV138.maxSeatError,Math.abs((p.height-.055)-canopyGround({x:p.x,y:p.y,tile:p.tile})));
  }
  for(const f of plots){
   if(accepted.length>=cap||f.st-previous<(wineStage?154:280)||accepted.some(a=>(a.x-f.x)**2+(a.y-f.y)**2<48**2))continue;
   const dx=Math.cos(f.axis),dy=Math.sin(f.axis),sx=-dy,sy=dx,ready=[];
   const rowCount=f.polygon?7:wineStage?7:4,alongCount=f.polygon?12:wineStage?10:4,spacing=wineStage?3.2:7.0,alongPitch=wineStage?2.25:7.0;
   for(let j=0;j<rowCount;j++){
    const rr=(j-Math.floor(rowCount/2))*spacing;
    for(let i=0;i<alongCount;i++){
     const off=(i-(alongCount-1)*.5)*alongPitch;
     const jitter=(hillHash(f.tile.a*41+i,f.tile.b*47+j)-.5)*(wineStage?.22:.55);
     const x=f.x+dx*(off+jitter)+sx*rr,y=f.y+dy*(off+jitter)+sy*rr;
     const angle=f.axis+(wineStage?Math.PI*.5:(hillHash(f.tile.a+i,f.tile.b+j)-.5)*.45);
     const p=candidate(x,y,wineStage?.78:2.45,angle,f.polygon);if(p)ready.push({p,j,i});
    }
   }
   if(ready.length<(f.polygon?18:wineStage?22:7))continue;
   previous=f.st;accepted.push(f);agricultureV138.plotStations.push(f.st);if(f.polygon)agricultureV138.mappedVineyardIds.push(f.polygon.way);const rowPlanted=new Map();if(wineStage)agricultureV138.vinePlots++;else agricultureV138.olivePlots++;
   for(const rec of ready){const p=rec.p,j=rec.j,i=rec.i,variation=hillHash(f.tile.a*25+i,f.tile.b*29+j);
    if(!clear(p.x,p.y,p.r))continue;
    if(wineStage){putPlant(p,variation>.50?10:12,.53+.13*variation,.77+.10*variation,.94+.08*variation);agricultureV138.vines++;if(f.polygon)agricultureV138.mappedPlantCount++;rowPlanted.set(j,(rowPlanted.get(j)||0)+1);}
    else{putPlant(p,variation>.45?5:6,.48+.16*variation,.58+.13*variation,.88+.15*variation);agricultureV138.olives++;}
   }
   // Sparse physical end stakes clarify the vineyard silhouette without building
   // dense trellis geometry. Existing tag-20 grain and fixed terrain ranges.
   // Six quads per post; max. fourteen posts in a plot. No physics/collider.
   if(wineStage){
    const wood=[.37,.29,.20];
    for(let j=0;j<rowCount;j++)for(const sign of [-1,1]){
     if((rowPlanted.get(j)||0)<3)continue;const rr=(j-Math.floor(rowCount/2))*spacing,off=sign*((alongCount-1)*.5*alongPitch+1.45),x=f.x+dx*off+sx*rr,y=f.y+dy*off+sy*rr;
     const p=candidate(x,y,.20,f.axis,f.polygon);if(!p)continue;
     const z=p.height-.06,r=.047,h=1.08,ring=[[-r,-r],[r,-r],[r,r],[-r,r]],uv=[[0,0],[1,0],[1,1],[0,1]];
     const lo=ring.map(a=>[x+a[0],y+a[1],z]),hi=ring.map(a=>[x+a[0]+dx*.065*sign,y+a[1]+dy*.065*sign,z+h]);
     for(let k=0;k<4;k++)quad(lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k],uv,wood,20);
     quad(hi[0],hi[1],hi[2],hi[3],uv,wood,20);
     occupancy(x,y,.20);agriUsed.add(p.k);agricultureV138.postCount++;
    }
    finish(f.st,0);
   }
  }
 }
 // V138: ESA WorldCover built-up class (50) is a land-use envelope, not a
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
/* RW_FULL_WRC_ROADSIDE_V143 — procedural, visual-only roadside dressing.
 * Injected inside the existing full-stage builder after all authored
 * terrain/road/collider-bearing geometry and groves have been prepared.
 * Original RNG, road bounds, contact geometry and existing data untouched.
 */
 const roadsideKitV143=(()=>{
  const rows0=rows,roadCell=64,shopCell=8,stationPage=384,postParts=new Map(),occ=new Map(),roadPages=new Map();
  const stats={posts:0,chevrons:0,poles:0,fenceRuns:0,quads:0,pages:0,minimumRoadGap:999,maxSeatResidual:0,accepted:[]};
  const maxQ=Math.min(10000,Math.max(350,Math.ceil(N/7)));
  const pk=(x,y)=>x+','+y,random=(a,b=0)=>hillHash(a+seed,b-seed);
  const mat={white:[.88,.873,.814],red:[.78,.065,.041],black:[.083,.091,.084],metal:[.48,.50,.48],wood:[.45,.355,.25],woodDark:[.26,.23,.18],orange:[.91,.20,.052],yellow:[.87,.68,.16]};
  const p0={fin:[60,.56,'timber'],swe:[43,.94,'snow'],por:[73,.34,'dry'],sar:[64,.45,'dry'],ger:[52,.82,'white'],alp:[48,.88,'snow'],wal:[63,.43,'timber'],fir:[55,.51,'timber']}[kind]||[61,.52,'white'];
  const baseSpacing=Math.max(p0[0],N/635),profile=p0[2],uv=[[0,0],[1,0],[1,1],[0,1]];
  function addOcc(x,y,r){
   const o=[x,y,r];for(let i=Math.floor((x-r)/shopCell);i<=Math.floor((x+r)/shopCell);i++)for(let j=Math.floor((y-r)/shopCell);j<=Math.floor((y+r)/shopCell);j++){const k=pk(i,j);if(!occ.has(k))occ.set(k,[]);occ.get(k).push(o);}
  }
  function room(x,y,r){
   const seen=new Set();for(let i=Math.floor((x-r)/shopCell);i<=Math.floor((x+r)/shopCell);i++)for(let j=Math.floor((y-r)/shopCell);j<=Math.floor((y+r)/shopCell);j++)for(const o of occ.get(pk(i,j))||[]){if(seen.has(o))continue;seen.add(o);if((x-o[0])**2+(y-o[1])**2<(r+o[2])**2)return false;}
   return true;
  }
  for(let g=0;g<15;g++)for(let i=0;i<group[g].length;i+=12){
   const a=group[g],size=Math.hypot(a[i+4],a[i+5]);
   addOcc(a[i],a[i+1],g<10?Math.min(2.4,Math.max(.35,size*1.16)):Math.min(.85,size*.48));
  }
  for(const h of houseSites)addOcc(h[0],h[1],h[2]+.6);
  for(const h of mappedSettlementsV138)addOcc(h.x,h.y,h.radius+.5);
  for(let i=0;i<parts.length;i++){
   const raw=parts[i],r=ranges[i];
   if(raw.length&&raw[11]===21){const x=(r[4]+r[6])*.5,y=(r[5]+r[7])*.5;addOcc(x,y,Math.hypot(r[6]-x,r[7]-y)+.17);}
   if(!r[2])continue; // only real road / shoulder pages
   for(let a=Math.floor(r[4]/roadCell);a<=Math.floor(r[6]/roadCell);a++)for(let b=Math.floor(r[5]/roadCell);b<=Math.floor(r[7]/roadCell);b++){const k=pk(a,b);if(!roadPages.has(k))roadPages.set(k,[]);roadPages.get(k).push(raw);}
  }
  // Exact centreline-to-ribbon distance over adjacent original 1m road
  // segments. The existing spatial index stores every fourth row, so
  // neighbouring intervals are visited at most once and adjacent branches
  // are included, even on stacked switchbacks.
  function gap(x,y){
   const bins=terrain.sp.bins,cell=32,X=Math.floor(x/cell),Y=Math.floor(y/cell),seen=new Set();let min=Infinity;
   for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)for(const k of bins.get((X+i)*65536+Y+j)||[])for(let t=Math.max(0,k-4);t<Math.min(rows0.length-1,k+4);t++){
    if(seen.has(t))continue;seen.add(t);const a=rows0[t],b=rows0[t+1],dx=b[0]-a[0],dy=b[1]-a[1],ll=dx*dx+dy*dy,q=clamp(((x-a[0])*dx+(y-a[1])*dy)/Math.max(ll,1e-9),0,1);
    min=Math.min(min,Math.hypot(x-a[0]-dx*q,y-a[1]-dy*q)-lerp(a[5],b[5],q));
   }
   return min;
  }
  function floor(x,y){
   const tile=tiles.get(key(Math.floor(x/64),Math.floor(y/64)));if(!tile||tile.n<2)return NaN;
   let top=canopyGround({x,y,tile});
   for(const raw of roadPages.get(pk(Math.floor(x/roadCell),Math.floor(y/roadCell)))||[])for(let i=0;i<raw.length;i+=48){
    if(raw[i+11]!==1&&raw[i+11]!==2)continue;
    if(x<Math.min(raw[i],raw[i+12],raw[i+24],raw[i+36])-.001||x>Math.max(raw[i],raw[i+12],raw[i+24],raw[i+36])+.001||y<Math.min(raw[i+1],raw[i+13],raw[i+25],raw[i+37])-.001||y>Math.max(raw[i+1],raw[i+13],raw[i+25],raw[i+37])+.001)continue;
    for(const j of [i+12,i+24]){const k=j+12,ax=raw[j]-raw[i],ay=raw[j+1]-raw[i+1],bx=raw[k]-raw[i],by=raw[k+1]-raw[i+1],det=ax*by-ay*bx;if(Math.abs(det)<1e-8)continue;
     const dx=x-raw[i],dy=y-raw[i+1],u=(dx*by-dy*bx)/det,v=(ax*dy-ay*dx)/det;
     if(u>=-1e-5&&v>=-1e-5&&u+v<=1.00001)top=Math.max(top,raw[i+2]+u*(raw[j+2]-raw[i+2])+v*(raw[k+2]-raw[i+2]));
    }
   }return top;
  }
  function site(st,side,off){
   const i=clamp(Math.round(st)+50,50,N+49),r=rows0[i],p=pos(i,side*(r[5]+off));return {st,side,x:p[0],y:p[1],heading:r[3]};
  }
  function safe(p,r,minGap,maxSlope=.65){
   const d=gap(p.x,p.y);if(d<minGap+r||!room(p.x,p.y,r))return null;
   const lc=landAt(p.x,p.y);if(lc&&lc.water>.10)return null;
   const h=floor(p.x,p.y),h0=floor(p.x-r,p.y),h1=floor(p.x+r,p.y),h2=floor(p.x,p.y-r),h3=floor(p.x,p.y+r);
   if(![h,h0,h1,h2,h3].every(Number.isFinite)||Math.max(h,h0,h1,h2,h3)-Math.min(h,h0,h1,h2,h3)>maxSlope*Math.max(.34,r*2))return null;
   return {...p,z:Math.min(h,h0,h1,h2,h3)-.032,h,clearance:d-r};
  }
  function page(st){const k=Math.floor(st/stationPage);if(!postParts.has(k))postParts.set(k,[]);return postParts.get(k);}
  function q(dst,a,b,d,e,col,tag=40,tex=uv){
   if(stats.quads>=maxQ)return false;
   const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
   for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);
   stats.quads++;return true;
  }
  function rod(dst,a,b,width,color,tag=40){
   const d=b.map((x,i)=>x-a[i]),l=Math.hypot(...d);if(l<.001)return;
   const u=d.map(x=>x/l),ref=Math.abs(u[2])>.85?[1,0,0]:[0,0,1],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t0=cross(u,ref),t=t0.map(x=>x/Math.hypot(...t0)*width*.5),v=cross(u,t);
   const ring=p=>[p.map((x,i)=>x+t[i]+v[i]),p.map((x,i)=>x-t[i]+v[i]),p.map((x,i)=>x-t[i]-v[i]),p.map((x,i)=>x+t[i]-v[i])],A=ring(a),B=ring(b);
   for(let i=0;i<4;i++)q(dst,A[i],A[(i+1)%4],B[(i+1)%4],B[i],color,tag);
   q(dst,B[0],B[1],B[2],B[3],color,tag);
  }
  function pt(p,u,v,w){const co=Math.cos(p.heading),si=Math.sin(p.heading);return [p.x+co*u+si*v,p.y-si*u+co*v,p.z+w];}
  function face(dst,p,width,z0,z1,v,col,tag=40,flip=false){
   q(dst,pt(p,-width*.5,v,z0),pt(p,width*.5,v,z0),pt(p,width*.5,v,z1),pt(p,-width*.5,v,z1),col,tag,flip?[[1,0],[0,0],[0,1],[1,1]]:uv);
  }
  function record(p,r,type){stats.minimumRoadGap=Math.min(stats.minimumRoadGap,p.clearance);stats.maxSeatResidual=Math.max(stats.maxSeatResidual,p.h-p.z);stats.accepted.push([type,Math.round(p.st),p.x,p.y,p.z,p.clearance,r]);addOcc(p.x,p.y,r+.12);}
  function post(st,side,ordinal){
   if(stats.quads+30>maxQ)return;
   let p=null;
   for(const off of [2.45,3.05,3.75]){p=safe(site(st,side,off),.115,1.95);if(p)break;}
   if(!p)return;
   const dst=page(st),variation=random(ordinal,125),snow=profile==='snow',timber=profile==='timber',dry=profile==='dry';
   const h=snow?1.22+.38*variation:timber?.76+.22*variation:dry?.60+.18*variation:.82+.17*variation,w=snow?.060:timber?.078:dry?.084:.112;
   const color=snow?mat.orange:timber?mat.wood:dry?[.72,.65,.48]:mat.white;
   rod(dst,pt(p,0,0,0),pt(p,(variation-.5)*.027,0,h),w,color);
   const strip=snow?.14:timber?.115:.105;
   face(dst,p,w*.91,h-strip-.115,h-.115,-w*.51,mat.black);
   face(dst,p,w*.88,h-strip-.087,h-.087,-w*.54,snow?mat.white:mat.red,37);
   // The reverse side catches headlights on the same stage in replay.
   face(dst,p,w*.88,h-strip-.087,h-.087,w*.54,mat.white,37);
   record(p,.115,'post');stats.posts++;
  }
  // Country-specific marker rhythm. Snow poles are conspicuous in winter;
  // open dry gravel gets sparse local course stakes, not white highway
  // delineators at every metre. Hash is independent of existing RNG.
  let k=0;
  for(let st=55+random(89)*22;st<N-45;st+=baseSpacing*(.82+.36*random(k++,771))){
   const i=Math.round(st)+50,r=rows0[i],bend=Math.abs(rows0[Math.min(rows0.length-1,i+7)][3]-rows0[Math.max(0,i-7)][3]);
   const both=profile==='snow'||profile==='white'&&bend>.14;
   const side=random(k,37)<.5?-1:1,p=site(st,side,2.8),lc=landAt(p.x,p.y),open=lc?1-.48*lc.tree:1;
   if(random(k,43)>p0[1]*open&& !both)continue;
   post(st,side,k);if(both&&random(k,91)<.64)post(st+2.4,-side,k+819);
  }
  // Direction boards only on tight bends of paved/snow roads. Board is on
  // outside of approach, facing backward along actual road tangent.
  if(profile==='white'||profile==='snow'||rallyRegion==='corsica'){
   let last=-999,ordinal=0;
   for(const bend of c.bends){if(bend.grade>2||bend.at-last<105||bend.at<48||bend.at>N-35||stats.chevrons>=Math.min(65,Math.ceil(N/170))||stats.quads+28>maxQ)continue;
    const side=bend.dir==='right'?-1:1,st=bend.at-13;
    let p=null;for(const off of [3.25,4.05,5.15]){p=safe(site(st,side,off),.89,2.2);if(p)break;}
    if(!p)continue;
    const dst=page(st),vari=random(ordinal++,111),h=.96+.18*vari,width=1.36;
    for(const u of [-.47,.47]){
     const a=pt(p,u,0,0),f=floor(a[0],a[1]);rod(dst,[a[0],a[1],f-.045],pt(p,u,0,h+.12),.059,mat.metal);
    }
    face(dst,p,width,h-.13,h+.30,0,mat.black,34,bend.dir==='left');
    face(dst,p,width,h-.13,h+.30,.042,mat.black,40);
    const border=p0[2]==='snow'?mat.yellow:mat.white;
    face(dst,p,width+.03,h+.30,h+.335,-.013,border,37);
    face(dst,p,width+.03,h-.165,h-.13,-.013,border,37);
    record(p,.89,'chevron');stats.chevrons++;last=bend.at;
   }
  }
  // Rural wire fences around actual open land-cover only. Safely distant
  // from drivable road width; soft scenery silhouettes never act as hard
  // colliders. Ground anchor terrain is sampled per foot.
  function fieldFence(st,side,ordinal){
   if(stats.quads+100>maxQ)return;
   const nodes=[],off=14+random(ordinal,55)*5,len=17+random(ordinal,19)*7;
   for(let j=0;j<5;j++){
    const p=safe(site(st+j*len/4,side,off),.33,11.2,.48),lc=p&&landAt(p.x,p.y);
    if(!p||!lc||lc.water>.03||lc.tree>.19||lc.crop<.47&&lc.other<.70)return;
    if(nodes.length&&gap((p.x+nodes.at(-1).x)*.5,(p.y+nodes.at(-1).y)*.5)<11.5)return;nodes.push(p);
   }
   const dst=page(st),height=.87;
   for(let j=0;j<nodes.length;j++){
    const p=nodes[j];rod(dst,pt(p,0,0,0),pt(p,0,0,height+.11),j===0||j===4?.11:.080,mat.wood);
    if(j)for(const h of [.32,.64,.88]){const a=nodes[j-1];rod(dst,[a.x,a.y,a.z+h],[p.x,p.y,p.z+h],.017,mat.woodDark);}
    record(p,.33,'fence');
   }stats.fenceRuns++;
  }
  // Sparse utility line pairs in settled / agricultural terrain, never
  // crossing or appearing within the protected driving corridor.
  function utility(st,side,ordinal){
   if(stats.quads+150>maxQ)return;
   const off=22+random(ordinal,87)*7,a=safe(site(st,side,off),1.4,18.2,.46),b=safe(site(st+39,side,off),1.4,18.2,.46);
   if(!a||!b||Math.hypot(a.x-b.x,a.y-b.y)<28||Math.hypot(a.x-b.x,a.y-b.y)>48||Math.abs(a.h-b.h)>5)return;
   const l0=landAt(a.x,a.y),l1=landAt(b.x,b.y);if(!l0||!l1||l0.tree>.19||l1.tree>.19||l0.water>.02||l1.water>.02)return;
   const nearVillage=[...houseSites.map(h=>({x:h[0],y:h[1]})),...mappedSettlementsV138].some(h=>Math.hypot(h.x-a.x,h.y-a.y)<125);
   if(!nearVillage&& Math.min(l0.crop,l1.crop)<.60)return;
   const dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy),nx=-dy/len,ny=dx/len;
   // Both wire heights and full span road exclusion are checked, including
   // the midpoint and each of four intermediate samples.
   for(let j=0;j<=8;j++){const t=j/8,x=lerp(a.x,b.x,t),y=lerp(a.y,b.y,t),h=lerp(a.z,b.z,t)+6.65-Math.sin(Math.PI*t)*.47,f=floor(x,y);if(gap(x,y)<19.1||!Number.isFinite(f)||h<f+4.9)return;}
   const dst=page(st),ht=7.05;
   for(const p of [a,b]){
    rod(dst,[p.x,p.y,p.z],[p.x+.035,p.y-.035,p.z+ht],.21,mat.wood);
    rod(dst,[p.x-nx*.74,p.y-ny*.74,p.z+ht-.16],[p.x+nx*.74,p.y+ny*.74,p.z+ht-.16],.105,mat.woodDark);
    for(const q0 of [-.59,0,.59])rod(dst,[p.x+nx*q0,p.y+ny*q0,p.z+ht-.10],[p.x+nx*q0,p.y+ny*q0,p.z+ht+.055],.080,mat.white);
    record(p,1.4,'utility');stats.poles++;
   }
   for(const side0 of [-.59,0,.59])for(let j=0;j<6;j++){
    const pt=t=>[lerp(a.x,b.x,t)+nx*side0,lerp(a.y,b.y,t)+ny*side0,lerp(a.z,b.z,t)+ht+.045-Math.sin(Math.PI*t)*.51];
    rod(dst,pt(j/6),pt((j+1)/6),.019,mat.black);
   }
  }
  let fi=0;
  if(kind!=='swe'&&coverPixels)for(let st=340+random(29)*170;st<N-190;st+=Math.max(720,N/32)*(.82+.32*random(fi++,551))){
   const side=random(fi,931)<.5?-1:1;if(random(fi,39)<.68)fieldFence(st,side,fi);
   if(random(fi,441)<.42)utility(st+77,-side,fi);
  }
  for(const [p,v] of [...postParts].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);stats.pages++;}
  /* RW_STAGE_EVENT_V144: localized visual-only event pockets. Actual
   * stage positions and exact terrain/road/occupancy guards from V143.
   * All prior static geometry remains an exact prefix; append our own pages.
   * People reuse the original wardrobe atlas and billboard implementation.
   */
  const eventLimit=Math.min(1900,Math.max(180,Math.ceil(N/19))),eventPages=new Map();
  const events={pockets:0,start:0,finish:0,hairpin:0,marshals:0,spectators:0,tape:0,canopies:0,reflectors:0,quads:0,pages:0,accepted:[]};
  function eventPage(st){const k=Math.floor(st/stationPage);if(!eventPages.has(k))eventPages.set(k,[]);return eventPages.get(k);}
  function eventQuad(dst,a,b,d,e,col,tag=40,tex=uv){
   if(events.quads>=eventLimit)return false;
   const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
   for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);
   events.quads++;return true;
  }
  function eventPole(dst,p,h,w,col,tag=40){
   const a=[[p.x-w/2,p.y-w/2,p.z],[p.x+w/2,p.y-w/2,p.z],[p.x+w/2,p.y+w/2,p.z],[p.x-w/2,p.y+w/2,p.z]],b=a.map(v=>[v[0],v[1],v[2]+h]);
   for(let i=0;i<4;i++)eventQuad(dst,a[i],a[(i+1)%4],b[(i+1)%4],b[i],col,tag);
   eventQuad(dst,b[0],b[1],b[2],b[3],col,tag);
  }
  function fan(dst,p,style,size){if(events.quads>=eventLimit)return;
   const n=style%8,cold=kind==='swe'||kind==='alp',u0=(n+.012)/8,u1=(n+.988)/8,v0=(Number(cold)+.012)*.5,v1=(Number(cold)+.987)*.5,h=size*1.905,w=h*.225;
   const corners=[[-w,0,0],[w,0,0],[w,h,0],[-w,h,0]],tex=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]];
   for(let i=0;i<4;i++)dst.push(p.x,p.y,p.z,...corners[i],...tex[i],.97,.98,.96,30);
   events.quads++;
  }
  function eventRecord(p,r,type){events.accepted.push([type,Math.round(p.st),p.x,p.y,p.z,p.clearance,r]);addOcc(p.x,p.y,r+.03);}
  function shifted(p,u,v){const xyz=pt(p,u,v,0);return {...p,x:xyz[0],y:xyz[1]};}
  function eventSafe(p,r,minGap=4.4){return safe(p,r,minGap,.39);}
  function pocket(st0,type,bend=null){
   if(events.quads+120>eventLimit)return false;
   // Prefer outside of hairpin, and check actual nearby all-branch terrain.
   const side0=bend?(bend.dir==='right'?-1:1):(random(Math.round(st0),866)<.5?-1:1);
   let p=null,st=st0;
   for(const dx of [0,-3,3,-8,8,-14,14,-21,21]){
    const s=clamp(st0+dx,12,N-10);
    for(const side of [side0,-side0]){
     for(const off of [7.2,9,11,14,18,21,24]){
      const cand=eventSafe(site(s,side,off),1.15,4.3);
      if(cand){const l=landAt(cand.x,cand.y);if(!l||l.tree<.82&&l.water<.025){p=cand;st=s;break;}}
     }if(p)break;
    }if(p)break;
   }
   if(!p)return false;
   const dst=eventPage(st),marshals=type==='hairpin'?1:2,target=type==='hairpin'?5:9,front=[];
   // Try individual terrain-seated little groups, never a uniform strip.
   for(let j=0;j<target+marshals;j++){
    const row=j<marshals?0:1+Math.floor((j-marshals)/4),u=((j<marshals?j-.5:(j-marshals)%4-1.5)*.98+(random(j,Math.round(st))-.5)*.22),v=(.2+row*.95)*p.side,fp=eventSafe(shifted(p,u,v),.43,4.5);
    if(fp){const k=j<marshals?7:Math.floor(random(j,Math.round(st)+22)*7);fan(dst,fp,k,.87+.14*random(j,Math.round(st)+927));eventRecord(fp,.43,j<marshals?'marshal':'spectator');if(j<marshals)events.marshals++;else events.spectators++;}
   }
   // A short suspended safety tape, with each sample outside the road
   // envelope and both stakes seated on the original triangulated terrain.
   for(let j=0;j<5;j++){
    const t=eventSafe(shifted(p,(j-2)*1.38,-p.side*1.6),.085,4.5);
    if(!t){front.push(null);continue;}front.push(t);
    eventPole(dst,t,.88,.055,mat.metal);eventRecord(t,.085,'tapeStake');
    const a=[t.x-.038,t.y,t.z+.69],b=[t.x+.038,t.y,t.z+.69],d=[t.x+.038,t.y,t.z+.81],e=[t.x-.038,t.y,t.z+.81];
    eventQuad(dst,a,b,d,e,mat.white,37);events.reflectors++;
   }
   for(let j=1;j<5;j++){
    const a=front[j-1],b=front[j];if(!a||!b||gap((a.x+b.x)/2,(a.y+b.y)/2)<5)continue;
    for(let k=0;k<4;k++){
     const f=t=>[lerp(a.x,b.x,t),lerp(a.y,b.y,t),lerp(a.z,b.z,t)+.76-.04*Math.sin(t*Math.PI)];
     const A=f(k/4),B=f((k+1)/4);eventQuad(dst,A,B,[B[0],B[1],B[2]+.075],[A[0],A[1],A[2]+.075],k%2?mat.white:mat.red,32);
    }events.tape++;
   }
   // Sparse service/timing canopy beyond crowd pockets. No roadway arch
   // or barrier. All corner feet individually seated and clearance-checked.
   if(type!=='hairpin'&&events.quads+40<eventLimit){
    const center=eventSafe(shifted(p,0,p.side*5.2),2.1,9);
    if(center){
     const corners=[[-1.35,-1.08],[1.35,-1.08],[1.35,1.08],[-1.35,1.08]].map(([u,v])=>eventSafe(shifted(center,u,v),.11,8.4));
     if(corners.every(Boolean)&&Math.max(...corners.map(c=>c.h))-Math.min(...corners.map(c=>c.h))<.6){
      const top=Math.max(...corners.map(c=>c.h))+2.04,apex=[center.x,center.y,top+.46],rings=corners.map(c=>[c.x,c.y,top]);
      for(let i=0;i<4;i++){const c=corners[i],a=rings[i],b=rings[(i+1)%4];eventPole(dst,c,top-c.z,.055,mat.metal);eventQuad(dst,a,b,apex,apex,type==='start'?[.74,.095,.06]:[.1,.29,.50],40);eventRecord(c,.11,'canopyFoot');}
      eventRecord(center,2.10,'canopy');events.canopies++;
     }
    }
   }
   if(dst.length&&events.marshals+events.spectators>0){events.pockets++;events[type]++;return true;}
   return false;
  }
  pocket(28,'start');pocket(N-28,'finish');
  let previous=-999;
  for(const b of c.bends){if(b.grade>2||b.at<150||b.at>N-120||b.at-previous<550||events.hairpin>=Math.min(12,Math.ceil(N/1600)))continue;
   if(pocket(b.at-8,'hairpin',b))previous=b.at;
  }
  for(const [p,v] of [...eventPages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);events.pages++;}
  events.accepted=events.accepted.map(a=>a.map(x=>typeof x==='number'?Math.round(x*10000)/10000:x));
  stats.eventKitV144=events;
  if(["finland-ss02","portugal-ss02","germany-ss17","monte-carlo-ss04"].includes(stage.id)){
  /* RW_STAGE_SERVICE_V144 — independent sparse endpoint/turnaround service
   * adaptation of the original V113 practice folding timing canopy. No
   * downloaded external images or collision-bearing geometry. All props
   * have source-ground, all-branch road clearance and occupancy tests.
   */
  const service={endpointFallbacks:0,startFallbacks:0,finishFallbacks:0,canopies:0,marshals:0,reflectors:0,quads:0,pages:0,accepted:[]};
  const servicePages=new Map(),scap=220;
  function spage(st){const k=Math.floor(st/stationPage);if(!servicePages.has(k))servicePages.set(k,[]);return servicePages.get(k);}
  function sq(dst,a,b,d,e,col,tag=40,tex=uv){
   if(service.quads>=scap)return;
   const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
   for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);service.quads++;
  }
  function srod(dst,a,b,width,col,tag=40){
   const d=b.map((x,i)=>x-a[i]),l=Math.hypot(...d);if(l<.001)return;
   const u=d.map(x=>x/l),ref=Math.abs(u[2])>.85?[1,0,0]:[0,0,1],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t0=cross(u,ref),t=t0.map(x=>x/Math.hypot(...t0)*width*.5),v=cross(u,t);
   const ring=p=>[p.map((x,i)=>x+t[i]+v[i]),p.map((x,i)=>x-t[i]+v[i]),p.map((x,i)=>x-t[i]-v[i]),p.map((x,i)=>x+t[i]-v[i])],A=ring(a),B=ring(b);
   for(let i=0;i<4;i++)sq(dst,A[i],A[(i+1)%4],B[(i+1)%4],B[i],col,tag);sq(dst,B[0],B[1],B[2],B[3],col,tag);
  }
  function srecord(p,r,type){service.accepted.push([type,Math.round(p.st),p.x,p.y,p.z,p.clearance,r]);addOcc(p.x,p.y,r+.04);}
  function sfolk(dst,p){const n=7,cold=kind==='swe'||kind==='alp',u0=(n+.012)/8,u1=(n+.988)/8,v0=(Number(cold)+.012)*.5,v1=(Number(cold)+.987)*.5,h=1.88,w=h*.225,corners=[[-w,0,0],[w,0,0],[w,h,0],[-w,h,0]],tex=[[u0,v1],[u1,v1],[u1,v0],[u0,v0]];
   if(service.quads>=scap)return;
   for(let i=0;i<4;i++)dst.push(p.x,p.y,p.z,...corners[i],...tex[i],.97,.98,.96,30);service.quads++;service.marshals++;
  }
  function findEndpoint(at,fn){
   // Search only a finite localized endpoint window, not an arbitrary
   // distant scenic point. No flattening, roots removed, or track edit.
   for(const dx of [0,-8,8,-16,16,-24,24,-37,37,-51,51,-66,66]){
    const st=at+dx;if(st<9||st>N-9)continue;
    for(const off of [7,9,12,15,18,22,26,32])for(const side of [-1,1]){const p=fn(st,side,off);if(p)return p;}
   }
   return null;
  }
  function endpointMarshal(at,type){
   const p=findEndpoint(at,(st,side,off)=>safe(site(st,side,off),.45,4.5,.55));
   if(!p)return;
   const dst=spage(p.st);sfolk(dst,p);srecord(p,.45,'serviceMarshal');
   const t=safe(shifted(p,.9,-p.side*.88),.10,4.65,.60);
   if(t){srod(dst,[t.x,t.y,t.z],[t.x,t.y,t.z+.86],.065,mat.metal);const a=[t.x-.035,t.y-.039,t.z+.68],b=[t.x+.035,t.y-.039,t.z+.68],d=[b[0],b[1],b[2]+.115],e=[a[0],a[1],a[2]+.115];sq(dst,a,b,d,e,mat.white,37);srecord(t,.10,'serviceReflector');service.reflectors++;}
   service.endpointFallbacks++;service[type+'Fallbacks']++;
  }
  function timingTent(at,type){
   if(service.quads+105>scap)return;
   const A=1.03,B=.85,over=.13,R=1.57;
   const p=findEndpoint(at,(st,side,off)=>{
    if(off<15)return null;
    const q=safe(site(st,side,off),R,9,.38);if(!q)return null;
    const corners=[[-A,-B],[A,-B],[A,B],[-A,B]].map(([u,v])=>safe(shifted(q,u,v),.09,8.4,.50));
    if(!corners.every(Boolean)||Math.max(...corners.map(c=>c.h))-Math.min(...corners.map(c=>c.h))>.55)return null;
    return {...q,corners};
   });
   if(!p)return;
   const dst=spage(p.st),top=Math.max(...p.corners.map(c=>c.h))+1.88,roof=[[-A-over,-B-over],[A+over,-B-over],[A+over,B+over],[-A-over,B+over]].map(([u,v])=>{const q=shifted(p,u,v);return [q.x,q.y,top];}),apex=[p.x,p.y,top+.43];
   const cover=kind==='swe'||kind==='fin'?[.12,.33,.55]:type==='start'?[.70,.11,.07]:[.14,.28,.47];
   for(let i=0;i<4;i++){
    const c=p.corners[i],a=roof[i],b=roof[(i+1)%4],col=cover.map(x=>x*(.9+.055*i));
    srod(dst,[c.x,c.y,c.z],[c.x,c.y,top],.044,mat.metal);
    sq(dst,a,b,apex,apex,col);sq(dst,[a[0],a[1],top-.19],[b[0],b[1],top-.19],b,a,col.map(x=>x*.8));
   }
   // Original timing-shelter X braces and table/radio. Entire footprint
   // independently checked by the parent R-radius world occupancy circle.
   for(const i of [0,2]){
    const a=p.corners[i],b=p.corners[i+1];srod(dst,[a.x,a.y,top-.42],[b.x,b.y,top],.033,mat.metal);srod(dst,[b.x,b.y,top-.42],[a.x,a.y,top],.033,mat.metal);
   }
   const box=(u,v,w,d,h0,h1,col)=>{const bot=[[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]].map(([x,y])=>{const q=shifted(p,u+x,v+y);return [q.x,q.y,h0];}),up=bot.map(q=>[q[0],q[1],h1]);for(let i=0;i<4;i++)sq(dst,bot[i],bot[(i+1)%4],up[(i+1)%4],up[i],col);sq(dst,...up,col);};
   const th=top-1.14;
   for(const u of [-.39,.39])for(const v of [-.21,.21]){const t=shifted(p,u,v);srod(dst,[t.x,t.y,floor(t.x,t.y)-.035],[t.x,t.y,th],.037,mat.metal);}
   box(0,0,.95,.56,th,th+.04,[.55,.57,.51]);box(.13,.04,.30,.26,th+.04,th+.24,mat.black);
   const radio=shifted(p,.16,.04);srod(dst,[radio.x,radio.y,th+.24],[radio.x,radio.y,th+.46],.015,mat.black);
   srecord(p,R,'serviceTent');
   for(const c of p.corners)srecord(c,.09,'serviceTentFoot');service.canopies++;
   const opp=eventSafe(shifted(p,0,p.side*2.1),.45,8.4);if(opp){sfolk(dst,opp);srecord(opp,.45,'serviceMarshal');}
  }
  if(!events.start)endpointMarshal(28,'start');if(!events.finish)endpointMarshal(N-28,'finish');
  timingTent(35,'start');timingTent(N-35,'finish');
  for(const [p,v] of [...servicePages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);service.pages++;}
  service.accepted=service.accepted.map(a=>a.map(x=>typeof x==='number'?Math.round(x*10000)/10000:x));
  stats.serviceKitV144=service;

  }

  /* RW_MAPPED_REGIONAL_V145 — bounded source-specific visual scenery.
   * Original local physics/colliders, vegetation, old geometry and cull ranges
   * preserved. No new geometry inside the driving envelope. ODbL source layer
   * contains geographic evidence, not invented historical models.
   */
  const sourceV145=data.osmRegionalV145;
  const xyOK=p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<100000);
  if(sourceV145?.version===1&&sourceV145.stage===stage.id&&sourceV145.license==='ODbL-1.0'&&
     Array.isArray(sourceV145.origin)&&sourceV145.origin[0]===data.origin?.[0]&&sourceV145.origin[1]===data.origin?.[1]&&
     Array.isArray(sourceV145.buildings)&&sourceV145.buildings.length<=120&&Array.isArray(sourceV145.lines)&&sourceV145.lines.length<=40&&
     sourceV145.buildings.every(b=>Number.isSafeInteger(b.way)&&xyOK(b.center)&&Array.isArray(b.extent)&&b.extent.length===2&&b.extent.every(v=>Number.isFinite(v)&&v>=2.75&&v<=28)&&Number.isFinite(b.axis)&&b.axis>=0&&b.axis<=Math.PI&&Array.isArray(b.ring)&&b.ring.length>=3&&b.ring.length<=36&&b.ring.every(xyOK))&&
     sourceV145.lines.every(b=>Number.isSafeInteger(b.way)&&['wall','retaining_wall','guard_rail','fence','hedge','minor_line','line','rail'].includes(b.kind)&&Array.isArray(b.points)&&b.points.length>=2&&b.points.length<=4096&&b.points.every(xyOK)&&Array.isArray(b.supports)&&b.supports.every(v=>Number.isInteger(v)&&v>=0&&v<b.points.length))){
   const mapped={buildings:0,detailedBuildings:0,mediumBuildings:0,sourceLineWays:0,wallM:0,fenceM:0,guardrailM:0,wireM:0,poles:0,hedgeM:0,railM:0,quads:0,pages:0,accepted:[],acceptedSpans:[],fitVertexChecks:0,minGap:999};
   const pages=new Map(),mesh=data.house,vcap=Math.min(42000,Math.ceil(floats/12*.038)),qcap=Math.max(400,Math.floor(vcap/4));
   function pp(st){const k=Math.floor(st/stationPage);if(!pages.has(k))pages.set(k,[]);return pages.get(k);}
   function inside(p,poly){let inside=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;}return inside;}
   function mq(dst,a,b,d,e,col,tag=40,tex=uv){
    if(mapped.quads>=qcap)return;
    const u=b.map((x,i)=>x-a[i]),v=e.map((x,i)=>x-a[i]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],L=Math.hypot(...n)||1;
    for(let i=0;i<4;i++)dst.push(...[a,b,d,e][i],...n.map(x=>x/L),...tex[i],...col,tag);mapped.quads++;
   }
   function mrod(dst,a,b,width,col,tag=40){
    const d=b.map((x,i)=>x-a[i]),l=Math.hypot(...d);if(l<.001)return;
    const u=d.map(x=>x/l),ref=Math.abs(u[2])>.85?[1,0,0]:[0,0,1],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t0=cross(u,ref),t=t0.map(x=>x/Math.hypot(...t0)*width*.5),v=cross(u,t);
    const ring=p=>[p.map((x,i)=>x+t[i]+v[i]),p.map((x,i)=>x-t[i]+v[i]),p.map((x,i)=>x-t[i]-v[i]),p.map((x,i)=>x+t[i]-v[i])],A=ring(a),B=ring(b);
    for(let i=0;i<4;i++)mq(dst,A[i],A[(i+1)%4],B[(i+1)%4],B[i],col,tag);mq(dst,B[0],B[1],B[2],B[3],col,tag);
   }
   function rec(p,r,type,way,extra={}){mapped.minGap=Math.min(mapped.minGap,p.clearance);mapped.accepted.push({type,way,st:Math.round(p.st),x:p.x,y:p.y,z:p.h,clearance:Number.isFinite(p.clearance)?p.clearance:null,r,...extra});addOcc(p.x,p.y,r+.035);}
   // V143 gap helper is intentionally a near-road index. Mapped village
   // features extend up to 245 m away, so search all 32 m bins within
   // the full validated distance. Do not use a truncated clearance for
   // source provenance or budget decisions.
   function realGap(x,y){
    const bins=terrain.sp.bins,C=32,X=Math.floor(x/C),Y=Math.floor(y/C),seen=new Set();let min=Infinity;
    for(let i=-9;i<=9;i++)for(let j=-9;j<=9;j++)for(const k of bins.get((X+i)*65536+Y+j)||[])for(let t=Math.max(0,k-4);t<Math.min(rows0.length-1,k+4);t++){
     if(seen.has(t))continue;seen.add(t);const a=rows0[t],b=rows0[t+1],dx=b[0]-a[0],dy=b[1]-a[1],ll=dx*dx+dy*dy,q=clamp(((x-a[0])*dx+(y-a[1])*dy)/Math.max(ll,1e-9),0,1);
     min=Math.min(min,Math.hypot(x-a[0]-dx*q,y-a[1]-dy*q)-lerp(a[5],b[5],q));
    }return min;
   }
   function stable(x,y,r,required,slope=.62){
    const q=near(x,y,12);if(!q||q.d>245||q.d<q.row[5]+required+r)return null;
    const p=safe({x,y,st:q.index-50,heading:q.row[3],side:1},r,required,slope);
    if(!p||!Number.isFinite(p.h))return null;const g=realGap(x,y)-r;if(!Number.isFinite(g)||g<required)return null;return {...p,clearance:g};
   }
   const palettes={alp:{wall:[.80,.76,.63],roof:[.26,.25,.23],trim:[.53,.38,.25]},sar:{wall:[.82,.69,.52],roof:[.61,.27,.15],trim:[.40,.27,.19]},por:{wall:[.87,.81,.70],roof:[.66,.35,.18],trim:[.47,.29,.18]},ger:{wall:[.84,.79,.70],roof:[.32,.29,.26],trim:[.45,.30,.21]},wal:{wall:[.50,.48,.41],roof:[.23,.24,.25],trim:[.60,.54,.42]},swe:{wall:[.57,.18,.12],roof:[.30,.30,.28],trim:[.83,.83,.75]},fin:{wall:[.68,.31,.13],roof:[.31,.29,.28],trim:[.79,.77,.70]}}[kind]||{wall:[.70,.64,.53],roof:[.37,.30,.24],trim:[.48,.34,.24]};
   let meshBounds=null;
   if(mesh?.length&&mesh.length%48===0){const b=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];for(let i=0;i<mesh.length;i+=12)for(let j=0;j<3;j++){b[j]=Math.min(b[j],mesh[i+j]);b[j+3]=Math.max(b[j+3],mesh[i+j]);}if(b.every(Number.isFinite)&&b[3]>b[0]&&b[4]>b[1]&&b[2]<0&&b[5]>0)meshBounds=b;}
   // Each source footprint was geometrically fitted offline and the entire
   // mesh rectangle is checked again against its original polygon at runtime.
   // Actual orientation and location preserved; no roof/height survey implied.
   function building(b){
    if(mapped.buildings>=30||mapped.quads+220>qcap)return;
    const [cx,cy]=b.center,[W,L]=b.extent.map(v=>v*.985),co=Math.cos(b.axis),si=Math.sin(b.axis),r=Math.hypot(W,L)*.5+.12;
    const transform=(x,y)=>[cx+co*x-si*y,cy+si*x+co*y];
    const bpts=[[-W/2,-L/2],[W/2,-L/2],[W/2,L/2],[-W/2,L/2],[0,0],[W/2,0],[-W/2,0],[0,L/2],[0,-L/2]].map(p=>transform(...p));
    if(!bpts.every(p=>inside(p,b.ring)))return;
    for(let i=0;i<=10;i++)for(let j=0;j<=10;j++)if(!inside(transform(W*(i/10-.5),L*(j/10-.5)),b.ring))return;
    const p=stable(cx,cy,r,13,.64);if(!p)return;
    const z=bpts.map(q=>floor(...q));if(!z.every(Number.isFinite))return;
    const hi=Math.max(...z),lo=Math.min(...z);if(hi-lo>Math.min(2.8,.26*Math.min(W,L)))return;
    const H=hi+.025,fd=Math.max(.48,hi-lo+.38),seed0=(b.way%100000)+seed,
      estimated=clamp(4.0+.21*Math.sqrt(W*L)+random(seed0,2)*1.05,4.8,9.0),
      total=Number.isFinite(b.height)&&b.height>3.5&&b.height<20?clamp(b.height,4,14):Number.isFinite(b.levels)&&b.levels>=1&&b.levels<=5?clamp(b.levels*2.72+1.45,4,13):estimated;
    const dst=pp(p.st),start=dst.length,quadsBefore=mapped.quads,more=meshBounds&&p.clearance<85&&mapped.detailedBuildings<5&&mapped.quads+mesh.length/48+220<qcap;
    if(more){
     const [x0,y0,z0,x1,y1,z1]=meshBounds,sx=W/(x1-x0),sy=L/(y1-y0),sz=total/z1,mx=(x0+x1)/2,my=(y0+y1)/2;
     if(sx>=.4&&sx<2.6&&sy>=.4&&sy<2.6&&sz<2.7){
      const palette=.90+.16*random(seed0,87),safeTag={20:40,21:28,22:26,23:28,27:26,31:40,33:40,36:28,41:40,44:49,47:24};
      for(let i=0;i<mesh.length;i+=12){
       const a=transform((mesh[i]-mx)*sx,(mesh[i+1]-my)*sy),zz=mesh[i+2],n0=[mesh[i+3]/sx,mesh[i+4]/sy,mesh[i+5]/sz],nn=Math.hypot(...n0)||1,col=[mesh[i+8]*palette,mesh[i+9]*palette,mesh[i+10]*palette],tag=safeTag[mesh[i+11]]||mesh[i+11];
       dst.push(...a,H+(zz<0?zz*fd/(-z0):zz*sz),(co*n0[0]-si*n0[1])/nn,(si*n0[0]+co*n0[1])/nn,n0[2]/nn,mesh[i+6],mesh[i+7],...col,tag);
      }
      for(let i=start;i<dst.length;i+=12)if(!inside([dst[i],dst[i+1]],b.ring)){dst.length=start;return;}
      mapped.fitVertexChecks+=(dst.length-start)/12;mapped.quads+=mesh.length/48;mapped.buildings++;mapped.detailedBuildings++;rec(p,r,'mappedHouseDetailed',b.way,{extent:[W,L],axis:b.axis,foundationDepth:fd,roofHeight:total,footprintFit:true});return;
     }
    }
    // More distant source houses use economical facade geometry and the
    // original scanned stone/slate/tile/glass/wood shaders. Regional roof
    // silhouettes and window dimensions vary by the actual source aspect.
    const tint=.88+.23*random(seed0,55),wall=palettes.wall.map(v=>v*tint),roof=palettes.roof.map(v=>v*(.87+.23*random(seed0,76))),trim=palettes.trim,wallTag=kind==='wal'?28:kind==='swe'||kind==='fin'?26:49,
      roofRise=clamp(Math.min(W,L)*(kind==='alp'||kind==='swe'?.30:.22),.85,total*.38),eaves=H+total-roofRise,
      lower=H-fd,A=[[-W/2,-L/2],[W/2,-L/2],[W/2,L/2],[-W/2,L/2]],v=(u,z)=>[...transform(...u),z];
    for(let i=0;i<4;i++){
     const a=A[i],b0=A[(i+1)%4],dx=b0[0]-a[0],dy=b0[1]-a[1],len=Math.hypot(dx,dy),normal=[dy/len,-dx/len],ofs=(t,h,s=.035)=>v([a[0]+dx*t+normal[0]*s,a[1]+dy*t+normal[1]*s],h);
     mq(dst,v(a,lower),v(b0,lower),v(b0,eaves),v(a,eaves),wall,wallTag,[[0,0],[len,0],[len,eaves-lower],[0,eaves-lower]]);
     mq(dst,ofs(0,H-.05,.027),ofs(1,H-.05,.027),ofs(1,H+.32,.027),ofs(0,H+.32,.027),wall.map(v=>v*.65),28,[[0,0],[len,0],[len,.37],[0,.37]]);
     mq(dst,ofs(0,eaves-.11,.035),ofs(1,eaves-.11,.035),ofs(1,eaves,.035),ofs(0,eaves,.035),trim,26,[[0,0],[len,0],[len,.11],[0,.11]]);
     const floors=Math.min(3,Math.max(1,Math.floor((eaves-H)/2.35))),cols=Math.min(5,Math.max(1,Math.floor(len/2.25)));
     for(let f=0;f<floors;f++)for(let k=0;k<cols;k++){
      const t=(k+.5)/cols,h=H+.82+f*2.45,w=clamp(len/cols*.33,.65,1.20)/len,wh=.90+.25*random(seed0,i);
      if(h+wh+.25>eaves)continue;
      mq(dst,ofs(t-w*.58,h-.035,.021),ofs(t+w*.58,h-.035,.021),ofs(t+w*.58,h+wh+.035,.021),ofs(t-w*.58,h+wh+.035,.021),trim,26);
      mq(dst,ofs(t-w*.5,h,.048),ofs(t+w*.5,h,.048),ofs(t+w*.5,h+wh,.048),ofs(t-w*.5,h+wh,.048),[.085,.105,.108],25);
      mq(dst,ofs(t-w*.65,h-.10,.064),ofs(t+w*.65,h-.10,.064),ofs(t+w*.65,h-.03,.064),ofs(t-w*.65,h-.03,.064),trim,26);
     }
    }
    const ridgeW=W>L,peak=H+total;
    const p1=ridgeW?[-W/2,0]:[0,-L/2],p2=ridgeW?[W/2,0]:[0,L/2],R1=v(p1,peak),R2=v(p2,peak);
    if(ridgeW){mq(dst,v(A[0],eaves),v(A[1],eaves),R2,R1,roof,24);mq(dst,v(A[3],eaves),R1,R2,v(A[2],eaves),roof,24);mq(dst,v(A[1],eaves),v(A[2],eaves),R2,R2,wall,wallTag);mq(dst,v(A[3],eaves),v(A[0],eaves),R1,R1,wall,wallTag);}
    else{mq(dst,v(A[0],eaves),R1,R2,v(A[3],eaves),roof,24);mq(dst,v(A[1],eaves),v(A[2],eaves),R2,R1,roof,24);mq(dst,v(A[0],eaves),v(A[1],eaves),R1,R1,wall,wallTag);mq(dst,v(A[2],eaves),v(A[3],eaves),R2,R2,wall,wallTag);}
    for(let i=start;i<dst.length;i+=12)if(!inside([dst[i],dst[i+1]],b.ring)){dst.length=start;mapped.quads=quadsBefore;return;}
    mapped.fitVertexChecks+=(dst.length-start)/12;mapped.buildings++;mapped.mediumBuildings++;rec(p,r,'mappedHouseMedium',b.way,{extent:[W,L],axis:b.axis,foundationDepth:fd,roofHeight:total,footprintFit:true});
   }
   for(const b of sourceV145.buildings)building(b);
   // Exact source way centerlines. Sample each short source segment; do not
   // move mapped features closer to the road or connect across rejected runs.
   for(const line of sourceV145.lines){
    if(mapped.quads+45>qcap)break;
    let rendered=false;
    if(line.kind==='minor_line'||line.kind==='line'){
     const added=new Set(),height=7.0+random(line.way%100000,57)*.7;
     for(let j=1;j<line.supports.length;j++){
      let a=line.supports[j-1],b=line.supports[j];if(b!==a+1)continue;
      const A=line.points[a],B=line.points[b],len=Math.hypot(B[0]-A[0],B[1]-A[1]);if(len<13||len>85||mapped.quads+115>qcap)continue;
      const endpoints=[A,B].map(([x,y])=>stable(x,y,.40,18,.65));
      // Already emitted poles are legitimate occupancy; a span may reuse them.
      const p0=endpoints[0],p1=endpoints[1];if(!p0||!p1)continue;
      const nx=(B[1]-A[1])/len,ny=-(B[0]-A[0])/len,pieces=Math.ceil(len/5);let valid=true;
      for(let k=0;k<=pieces;k++){const t=k/pieces,x=lerp(A[0],B[0],t),y=lerp(A[1],B[1],t),h=lerp(p0.h,p1.h,t)+height-.53*Math.sin(Math.PI*t),f=floor(x,y);if(realGap(x,y)<18.8||!Number.isFinite(f)||h-f<5.5){valid=false;break;}}
      if(!valid)continue;const dst=pp((p0.st+p1.st)*.5);
      for(const [idx,p]of [[a,p0],[b,p1]])if(!added.has(idx)){mrod(dst,[p.x,p.y,p.z],[p.x,p.y,p.h+height],.18,mat.wood);mrod(dst,[p.x-nx*.65,p.y-ny*.65,p.h+height-.12],[p.x+nx*.65,p.y+ny*.65,p.h+height-.12],.08,mat.metal);rec(p,.40,'mappedPowerPole',line.way);added.add(idx);mapped.poles++;}
      for(const d0 of [-.45,.45])for(let k=0;k<5;k++){const f=t=>[lerp(A[0],B[0],t)+nx*d0,lerp(A[1],B[1],t)+ny*d0,lerp(p0.h,p1.h,t)+height-.53*Math.sin(Math.PI*t)];mrod(dst,f(k/5),f((k+1)/5),.018,mat.black);}
      mapped.acceptedSpans.push({way:line.way,pointA:A,pointB:B,required:18.8,samples:pieces+1});mapped.wireM+=len;rendered=true;
     }
    }else if(['wall','retaining_wall','guard_rail','fence'].includes(line.kind)){
     const width=line.kind==='guard_rail'?.12:line.kind==='fence'?.09:.34,required=line.kind==='guard_rail'?8.4:9.0,
      height=Number.isFinite(line.height)&&line.height>.3&&line.height<2.5?line.height:line.kind==='guard_rail'?.73:line.kind==='fence'?.86:.83;
     for(let j=1;j<line.points.length;j++){
      const A=line.points[j-1],B=line.points[j],len=Math.hypot(B[0]-A[0],B[1]-A[1]);if(len<.45)continue;
      const pieces=Math.ceil(len/3.0),nx=(B[1]-A[1])/len,ny=-(B[0]-A[0])/len;
      for(let k=0;k<pieces&&mapped.quads+40<qcap;k++){
       const a=[lerp(A[0],B[0],k/pieces),lerp(A[1],B[1],k/pieces)],b=[lerp(A[0],B[0],(k+1)/pieces),lerp(A[1],B[1],(k+1)/pieces)],C=[(a[0]+b[0])*.5,(a[1]+b[1])*.5],r=len/pieces*.5+width*.56,
         p=stable(C[0],C[1],r,required,.76);if(!p)continue;
       const zz=[floor(...a),floor(...b)];if(!zz.every(Number.isFinite)||Math.abs(zz[0]-zz[1])>1.9)continue;
       const dst=pp(p.st),pt=(v,z,s)=>[v[0]+nx*s,v[1]+ny*s,z];
       if(line.kind==='wall'||line.kind==='retaining_wall'){
        const h=height*(.93+.13*random(line.way%100000,j)),s=width*.5,c0=[.49,.46,.39],A0=pt(a,zz[0]-.06,-s),B0=pt(b,zz[1]-.06,-s),D0=pt(b,zz[1]+h,-s),E0=pt(a,zz[0]+h,-s),A1=pt(a,zz[0]-.06,s),B1=pt(b,zz[1]-.06,s),D1=pt(b,zz[1]+h,s),E1=pt(a,zz[0]+h,s);
        mq(dst,A0,B0,D0,E0,c0,28);mq(dst,B1,A1,E1,D1,c0,28);mq(dst,E0,D0,D1,E1,c0.map(v=>v*1.09),28);mq(dst,A1,A0,E0,E1,c0,28);mq(dst,B0,B1,D1,D0,c0,28);mapped.wallM+=len/pieces;
       }else if(line.kind==='guard_rail'){
        mrod(dst,pt(a,zz[0]+height,0),pt(b,zz[1]+height,0),.18,mat.metal);mrod(dst,pt(a,zz[0]-.04,0),pt(a,zz[0]+height+.1,0),.07,mat.metal);mapped.guardrailM+=len/pieces;
       }else{
        mrod(dst,pt(a,zz[0]-.04,0),pt(a,zz[0]+height+.1,0),.108,mat.wood);
        // Long field wires are subpixel cylinders at gameplay distance.
        // Two independent crossed slim ribbons preserve round silhouette
        // from either chase angle at 60% fewer wire vertices.
        for(const h of [.30,.59,.82]){
         const w=.0145,A0=pt(a,zz[0]+h-w,0),B0=pt(b,zz[1]+h-w,0),D0=pt(b,zz[1]+h+w,0),E0=pt(a,zz[0]+h+w,0);
         mq(dst,A0,B0,D0,E0,[.26,.245,.20],40);
         mq(dst,pt(a,zz[0]+h,-w),pt(b,zz[1]+h,-w),pt(b,zz[1]+h,w),pt(a,zz[0]+h,w),[.31,.29,.25],40);
        }mapped.fenceM+=len/pieces;
       }
       // No future independent segment may overlap the physical region, but
       // adjoining source-line pieces intentionally touch (not duplicates).
       mapped.minGap=Math.min(mapped.minGap,p.clearance);mapped.accepted.push({type:'mappedLine',kind:line.kind,way:line.way,st:Math.round(p.st),x:p.x,y:p.y,z:p.h,clearance:Number.isFinite(p.clearance)?p.clearance:null,r,segment:[a,b],required});rendered=true;
      }
     }
    }
    // Hedge/rail sources need a properly authored vegetation/rail material
    // pack; absent safe geometry is not faked with arbitrary boxes.
    if(rendered)mapped.sourceLineWays++;
   }
   for(const [p,v]of [...pages].sort((a,b)=>a[0]-b[0])){if(!v.length)continue;geo=v;finish(p*stationPage+stationPage*.5,0);mapped.pages++;}
   stats.osmRegionalV145=mapped;
  }

  // Non-collidable existing tags only: 34 direction board, 37 reflector,
  // 40 painted wood/metal and 32 original tape; no collision index additions.
  stats.accepted=stats.accepted.map(a=>a.map(x=>typeof x==='number'?Math.round(x*10000)/10000:x));
  return stats;
 })();

 const groves=group.map(g=>g.length/12),grove=new Float32Array(groves.reduce((a,b)=>a+b,0)*12);let ofs=0;
 for(const g of group){grove.set(g,ofs);ofs+=g.length;}
// RW_CANOPY_STAND_HEIGHT_V143 — physical geometry stays unchanged; the
// optional worker return is a small set of visual height targets only.
const canopySourceV143=data.canopyV143;
let canopyTargetsV143=null,canopyStatsV143=null;
if(stage.id==='finland-ss02'&&canopySourceV143?.stage===stage.id&&canopySourceV143.version===1&&
 canopySourceV143.origin?.[0]===data.origin?.[0]&&canopySourceV143.origin?.[1]===data.origin?.[1]&&
 canopySourceV143.step===8&&Number.isFinite(canopySourceV143.x0)&&Number.isFinite(canopySourceV143.y0)&&
 Number.isInteger(canopySourceV143.width)&&Number.isInteger(canopySourceV143.height)&&canopySourceV143.width>1&&canopySourceV143.height>1&&
 canopySourceV143.width*canopySourceV143.height<50000&&typeof canopySourceV143.values==='string'){
 const {x0,y0,step,width,height}=canopySourceV143;
 const raw=typeof atob==='function'?atob(canopySourceV143.values):Buffer.from(canopySourceV143.values,'base64').toString('binary');
 if(raw.length===width*height*2){
  const cells=new Uint8Array(raw.length);for(let i=0;i<cells.length;i++)cells[i]=raw.charCodeAt(i);
  function canopyAt(x,y){
   const X=(x-x0)/step-.5,Y=(y-y0)/step-.5;
   if(X<0||Y<0||X>=width-1||Y>=height-1)return null;
   const i=Math.floor(X),j=Math.floor(Y),u=X-i,v=Y-j,weights=[(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],ids=[i+j*width,i+1+j*width,i+(j+1)*width,i+1+(j+1)*width];
   let h=0,w=0,cov=0;
   for(let k=0;k<4;k++){const a=cells[ids[k]*2],b=cells[ids[k]*2+1]/254;if(a===255||a<6||b<.12)continue;const f=weights[k]*b;h+=a*.5*f;w+=f;cov+=weights[k]*b;}
   if(w<.24||cov<.28)return null;
   const edge=smooth(Math.min(X,Y,width-1-X,height-1-Y)/4); // soften fixed ROI edge, never camera-dependent.
   return [clamp(h/w,3.5,32),edge*smooth((cov-.17)/.56)];
  }
  const count=groves.slice(0,10).reduce((n,x)=>n+x,0);
  canopyTargetsV143=new Float32Array(count*2);let used=0,min=Infinity,max=-Infinity,sum=0;
  for(let j=0;j<count;j++){const p=canopyAt(grove[j*12],grove[j*12+1]);if(!p||p[1]<.05)continue;canopyTargetsV143[j*2]=p[0];canopyTargetsV143[j*2+1]=p[1];used++;min=Math.min(min,p[0]);max=Math.max(max,p[0]);sum+=p[0];}
  canopyStatsV143={source:'Meta/WRI CHMv2',matchedExistingRoots:used,targetMinMetres:used?min:0,targetMaxMetres:used?max:0,targetMeanMetres:used?sum/used:0,bytes:canopyTargetsV143.byteLength};
 }
}

 const earth=new Float32Array(floats);ofs=0;for(const p of parts){earth.set(p,ofs);ofs+=p.length;}
 // RW_FTW_DECLARED_FIELDS_V147: exact source parcel raster drives ONLY the
 // colour channel of existing off-road terrain vertices after all geometry,
 // vegetation, agricultural and physics structures have been emitted.
 let ftwStatsV147=null;
 const ftwSourceV147=data.ftwFieldsV147;
 if(stage.id==='finland-ss02'&&ftwSourceV147?.version===1&&ftwSourceV147.stage===stage.id&&ftwSourceV147.license==='CC-BY-4.0'&&ftwSourceV147.sourceYear===2021&&
    Array.isArray(ftwSourceV147.origin)&&ftwSourceV147.origin[0]===data.origin?.[0]&&ftwSourceV147.origin[1]===data.origin?.[1]&&
    ftwSourceV147.step===4&&ftwSourceV147.width===392&&ftwSourceV147.height===392&&Number.isFinite(ftwSourceV147.minX)&&Number.isFinite(ftwSourceV147.minY)&&
    Math.abs(ftwSourceV147.minX)<100000&&Math.abs(ftwSourceV147.minY)<100000&&typeof ftwSourceV147.mask==='string'&&ftwSourceV147.mask.length<215000){
  const encoded=typeof atob==='function'?atob(ftwSourceV147.mask):Buffer.from(ftwSourceV147.mask,'base64').toString('binary');
  if(encoded.length===392*392){
   const mask=new Uint8Array(encoded.length);let valid=true;
   for(let j=0;j<mask.length;j++){const v=encoded.charCodeAt(j);if(v>32){valid=false;break;}mask[j]=v;}
   if(valid){
    const changed=[0,0,0,0];let minGap=999,vertices=0,excludedTreeWater=0,excludedRoad=0;
    for(const range of ranges){
     if(range[2])continue; // no road or physical shoulder mesh range altered
     const start=range[1]*12,end=start+range[3]*12;
     if(range[6]<ftwSourceV147.minX||range[4]>ftwSourceV147.minX+1568||range[7]<ftwSourceV147.minY||range[5]>ftwSourceV147.minY+1568)continue;
     for(let i=start;i<end;i+=12){
      if(earth[i+11]!==2||earth[i+9]<1.99||earth[i+10]<1.99)continue;
      const x=earth[i],y=earth[i+1],X=Math.floor((x-ftwSourceV147.minX)/4),Y=Math.floor((y-ftwSourceV147.minY)/4);
      if(X<0||Y<0||X>=392||Y>=392)continue;
      const code=mask[Y*392+X];if(!code)continue;
      // Keep measured forest/water conflicts untouched; source is 2021 and
      // geometry is intact. No foliage erased or reclassified.
      if(earth[i+8]>.68||earth[i+8]<-.12){excludedTreeWater++;continue;}
      // Exact route protection over every real neighbouring branch. The
      // spatial index stores every fourth road row; inspect adjacent
      // 1m intervals, as original roadside protection already does.
      const bins=terrain.sp.bins,C=32,bx=Math.floor(x/C),by=Math.floor(y/C),seen=new Set();let gap=Infinity;
      for(let u=-2;u<=2;u++)for(let v=-2;v<=2;v++)for(const k of bins.get((bx+u)*65536+by+v)||[])for(let j=Math.max(0,k-4);j<Math.min(rows.length-1,k+4);j++){
       if(seen.has(j))continue;seen.add(j);const a=rows[j],b=rows[j+1],dx=b[0]-a[0],dy=b[1]-a[1],ll=dx*dx+dy*dy,t=clamp(((x-a[0])*dx+(y-a[1])*dy)/Math.max(ll,1e-9),0,1);
       gap=Math.min(gap,Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-lerp(a[5],b[5],t));
      }
      if(gap<10||Math.abs(earth[i+6])<12){excludedRoad++;continue;}
      // C.r previously encodes canopy/cover, range [-1,1] on Finland; use
      // distinguishable crop codes only on the exact source field raster.
      // Existing C.g wetness/C.b rock, all UV/normal/position unchanged.
      earth[i+8]=2.2+(code-1)*.075;changed[Math.floor((code-1)/8)]++;vertices++;minGap=Math.min(minGap,gap);
     }
    }
    ftwStatsV147={sourceYear:2021,licensor:'Finnish Food Authority / Fields of The World',changedVertices:vertices,cropCategoryVertices:changed,excludedTreeWater,excludedRoad,minimumRoadGap:Number.isFinite(minGap)?minGap:null,sourceRasterCells:ftwSourceV147.activeRasterCells,sourceParcelCount:ftwSourceV147.actualActiveParcelCount,onlyColorChannel:true};
   }
  }
 }

 return {"course.json":c,"ranges.json":ranges,"grove.json":groves,"earth.raw":earth.buffer,"grove.raw":grove.buffer,...(canopyTargetsV143?{canopyTargetsV143}:{}),fullWrcStats:{tiles:tiles.size+outer.length,vertices:floats/12,trees:groves.slice(0,10).reduce((a,b)=>a+b,0),dem:terrain.dem,highResVisualDEM:terrain.highRes,refinedDSMCells:fineOuter.size,...(ftwStatsV147?{ftwStatsV147}:{}),...(canopyStatsV143?{canopyStatsV143}:{}),mappedSettlementsV138,agricultureV138,roadsideKitV143}};
}
function attachHeight(course,data){const t=terrainModel(course,data);course.heightAt=(x,y)=>t.height(x,y);return course;}
G.RallyFullWRCBuilder={build,makeCourse,terrainModel,attachHeight};
if(typeof module==='object'&&module.exports)module.exports=G.RallyFullWRCBuilder;
else if(typeof WorkerGlobalScope!=='undefined'&&G instanceof WorkerGlobalScope){G.onmessage=e=>{try{const a=build(e.data.stage,e.data.data);G.postMessage({ok:true,a},[a["earth.raw"],a["grove.raw"]]);}catch(error){G.postMessage({ok:false,error:String(error?.stack||error)});}};}
})(globalThis);
