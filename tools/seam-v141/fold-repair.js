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
