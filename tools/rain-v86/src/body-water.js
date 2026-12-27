// RALLY_BODY_WATER_V86_BEGIN
// Model-space Lagrangian running caps + pinned beads. Metric and material transitions
// are baked from the original six player meshes; no collision/physics mesh is changed.
// Dormant microbeads below the mobile-drop budget are resolved analytically in GLSL.
const RallyBodyRainV86=(()=>{
const BAKED=__BAKED_PROFILES__;
const W=48,H=64,F=5, AW=W*F, L=AW*H, STEP=1/24, CAP=820, TRAILS=1280, GW=17,GH=23,GN=GW*GH;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),sqr=x=>x*x;
const rays=(f,u,v,a)=>{let i=2*u-1,j=2*v-1;
 if(!f){a[0]=i;a[1]=j;a[2]=1;}else if(f<3){a[0]=f===1?-1:1;a[1]=i;a[2]=j;}else{a[0]=i;a[1]=f===3?-1:1;a[2]=j;}};
// A small portable decoder for the pre-baked 8-bit depth/material grids;
 // works in headless pre-warm, workers and browsers (no DOM/base64 globals).
 const abc='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
 function decodeShell(s){const pad=s.endsWith('==')?2:s.endsWith('=')?1:0,n=(s.length*3>>2)-pad,out=new Uint8Array(n);let word=0,bits=0,j=0;
  for(let i=0;i<s.length;i++){const v=abc.indexOf(s[i]);if(v<0)break;word=word<<6|v;bits+=6;if(bits>=8){bits-=8;out[j++]=word>>>bits&255;}}return out;}
const profiles=new Map();
function profile(id){
 if(profiles.has(id))return profiles.get(id);const b=BAKED[id];if(!b)return null;
 const bytes=decodeShell(b.shell),e=new Float32Array(b.e),c=new Float32Array(b.c);
 const grid=new Float32Array(F*GN*12),p=[0,0,0],l=[0,0,0],r=[0,0,0],lo=[0,0,0],hi=[0,0,0];
 function pos(f,u,v,a){let q=clamp(u,0,1)*(GW-1),s=clamp(v,0,1)*(GH-1),i=Math.min(GW-2,q|0),j=Math.min(GH-2,s|0),o=f*GN+j*GW+i;q-=i;s-=j;
  let dep=(((bytes[o]&127)*(1-q)+(bytes[o+1]&127)*q)*(1-s)+((bytes[o+GW]&127)*(1-q)+(bytes[o+GW+1]&127)*q)*s)/127;
  rays(f,u,v,a);for(let k=0;k<3;k++)a[k]=c[k]+e[k]*a[k]*dep;
 }
 for(let f=0;f<F;f++)for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){
  let u=i/(GW-1),v=j/(GH-1),ua=Math.max(0,u-.031),ub=Math.min(1,u+.031),va=Math.max(0,v-.022),vb=Math.min(1,v+.022);
  pos(f,u,v,p);pos(f,ua,v,l);pos(f,ub,v,r);pos(f,u,va,lo);pos(f,u,vb,hi);
  let ax=(r[0]-l[0])/(ub-ua),ay=(r[1]-l[1])/(ub-ua),az=(r[2]-l[2])/(ub-ua),bx=(hi[0]-lo[0])/(vb-va),by=(hi[1]-lo[1])/(vb-va),bz=(hi[2]-lo[2])/(vb-va);
  let aa=ax*ax+ay*ay+az*az,bb=bx*bx+by*by+bz*bz,ab=ax*bx+ay*by+az*bz,det=Math.max(.0001,aa*bb-ab*ab),q=(f*GN+j*GW+i)*12;
  grid[q]=(bb*ax-ab*bx)/det;grid[q+1]=(bb*ay-ab*by)/det;grid[q+2]=(bb*az-ab*bz)/det;
  grid[q+3]=(aa*bx-ab*ax)/det;grid[q+4]=(aa*by-ab*ay)/det;grid[q+5]=(aa*bz-ab*az)/det;
  let nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx,d=Math.hypot(nx,ny,nz)||1;
  if(nx*(p[0]-c[0])+ny*(p[1]-c[1])+nz*(p[2]-c[2])<0)d=-d;
  grid[q+6]=nx/d;grid[q+7]=ny/d;grid[q+8]=nz/d;grid[q+9]=Math.sqrt(aa);grid[q+10]=Math.sqrt(bb);grid[q+11]=p[2];
 }
 const out={e,c,grid,bytes,pos};profiles.set(id,out);return out;
}
const geoIndex=(f,u,v)=>f*GN+clamp((v*(GH-1)+.5)|0,0,GH-1)*GW+clamp((u*(GW-1)+.5)|0,0,GW-1);
function mapFace(x,y,z,o){
 let ax=Math.abs(x),ay=Math.abs(y),m=Math.max(ax,ay,Math.abs(z));if(z<0&&-z>=Math.max(ax,ay))return -1;
 let f=z>=Math.max(ax,ay)?0:ax>=ay?(x<0?1:2):(y<0?3:4);
 o[0]=.5+.5*(f===0||f>=3?x:y)/m;o[1]=.5+.5*(f===0?y:z)/m;return f;
}
function seedFor(id){let a=343583;for(let i=0;i<id.length;i++)a=Math.imul(a^id.charCodeAt(i),16777619);return a>>>0;}
function create(id){
 const pr=profile(id);if(!pr)return null;
 const s={id,pr,stamp:NaN,acc:0,seed:seedFor(id), births:0,trailIndex:0,drops:0,trailStep:0,lastWet:0,version:0,primed:false,
  power:0,rain:0,atlas:new Uint8Array(L*3*4),bins:new Int16Array(L),chain:new Int16Array(CAP),headRank:new Float32Array(L),trailRank:new Float32Array(L),
  face:new Uint8Array(CAP),u:new Float32Array(CAP),v:new Float32Array(CAP),du:new Float32Array(CAP),dv:new Float32Array(CAP),mass:new Float32Array(CAP),hold:new Float32Array(CAP),stick:new Float32Array(CAP),
  markU:new Float32Array(CAP),markV:new Float32Array(CAP),motion:new Uint8Array(CAP),tf:new Uint8Array(TRAILS),au:new Float32Array(TRAILS),av:new Float32Array(TRAILS),bu:new Float32Array(TRAILS),bv:new Float32Array(TRAILS),life:new Float32Array(TRAILS),width:new Float32Array(TRAILS),
  spare:[],tmp:new Float64Array(3),wind:new Float32Array(2),stats:{ticks:0,uploads:0,uploadedBytes:0,merged:0,edgeHolds:0,edgeReleased:0,transfer:0,shed:0,spawns:0,evaporated:0,supply:0,drained:0,storage:0,transportY:0,transportX:0,transportZ:0}};
 for(let i=CAP-1;i>=0;i--)s.spare.push(i);
 return s;
}
function rand(s){s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0;return s.seed/4294967296;}
function spawn(s,f,u,v,m,hold=0){
 if(!s.spare.length)return -1;let i=s.spare.pop();s.mass[i]=m;s.face[i]=f;s.u[i]=s.markU[i]=u;s.v[i]=s.markV[i]=v;s.du[i]=s.dv[i]=0;s.hold[i]=hold;s.motion[i]=0;
 s.stick[i]=.52+.94*rand(s);s.stats.supply+=m;s.stats.spawns++;s.drops++;return i;
}
function kill(s,i,drain){if(drain){s.stats.drained+=s.mass[i];s.stats.shed++;}s.mass[i]=0;s.motion[i]=0;s.spare.push(i);s.drops--;}
function addRain(s,n,rain,fx,fy){
 for(let k=0;k<n&&s.spare.length;k++){
  let f=rand(s)<.50?0:1+(rand(s)*4|0),u=rand(s),v=rand(s),g=geoIndex(f,u,v)*12,a=s.pr.grid;
  // Rain hits the windward surfaces first; rear wake still admits a mist.
  let exposure=clamp(.17+.83*Math.max(0,a[g+8]+.45*(a[g+6]*-fx+a[g+7]*-fy)),.12,1);
  if(rand(s)>exposure){if(k+1<n&&rand(s)<.6)k--;continue;}
  let q=rand(s),m=2+39*q*q+125*Math.pow(q,11);spawn(s,f,u,v,m);
 }
}
function record(s,i,f,u0,v0,u1,v1,r){
 let j=s.trailIndex;s.trailIndex=(j+1)%TRAILS;s.tf[j]=f;s.au[j]=u0;s.av[j]=v0;s.bu[j]=u1;s.bv[j]=v1;s.life[j]=1;s.width[j]=r;
 s.markU[i]=u1;s.markV[i]=v1;
}
const approxR=m=>Math.min(.0115,.00118*Math.cbrt(Math.max(0,m)));
function advance(s,dt,force,rain,wet){
 const a=s.pr.grid,t=s.stats;let fx=force[0],fy=force[1],fz=force[2];s.rain=rain;
 const total=fx*fx+fy*fy+fz*fz;t.ticks++;
 s.lastWet=rain>.012?Math.max(s.lastWet,wet*.86,rain):Math.max(0,s.lastWet-dt*(.051+.014*Math.sqrt(total)));
 s.births+=(rain*(106+30*Math.min(1,Math.abs(fy)))*dt);let births=Math.floor(s.births);s.births-=births;addRain(s,births,rain,fx,fy);
 s.bins.fill(-1);let massLeft=0;
 for(let i=0;i<CAP;i++){
  let m=s.mass[i];if(m<=0)continue;
  let f=s.face[i],u=s.u[i],v=s.v[i],g=geoIndex(f,u,v),q=g*12,glass=s.pr.bytes[g]>=128,nx=a[q+6],ny=a[q+7],nz=a[q+8];
  const normal=fx*nx+fy*ny+fz*nz,tan=Math.sqrt(Math.max(0,total-normal*normal)),pin=s.stick[i]*(glass?.62:.88)/Math.cbrt(Math.max(.1,m/13));
  const evap=Math.min(m,dt*(rain>.012?.015:.56+.21*Math.abs(fy))*Math.cbrt(m));m-=evap;t.evaporated+=evap;
  if(m<.40){t.evaporated+=m;kill(s,i,false);continue;}
  if(s.hold[i]>0){s.hold[i]-=dt;if(s.hold[i]<=0)t.edgeReleased++;}
  const mov=s.hold[i]<=0&&tan>pin*(s.motion[i]?.55:1);s.motion[i]=mov?1:0;
  let drive=mov?Math.min(.36,.11*Math.pow(m/20,.28)*Math.max(0,tan-.29*pin))/Math.max(.0001,tan):0;
  let gu=a[q]*fx+a[q+1]*fy+a[q+2]*fz,gv=a[q+3]*fx+a[q+4]*fy+a[q+5]*fz;
  // Contact line inertia smooths changes of direction; it does not remap or rotate the field.
  let du=s.du[i]+(gu*drive-s.du[i])*(mov?.26:.57),dv=s.dv[i]+(gv*drive-s.dv[i])*(mov?.26:.57);
  let nu=u+du*dt,nv=v+dv*dt;
  s.du[i]=du;s.dv[i]=dv;s.mass[i]=m;
  if(nu<0||nu>=1||nv<0||nv>=1){
   rays(f,nu,nv,s.tmp);let nf=mapFace(s.tmp[0],s.tmp[1],s.tmp[2],s.tmp);
   if(nf<0){kill(s,i,true);continue;}
   if(nf!==f){s.face[i]=f=nf;nu=s.tmp[0];nv=s.tmp[1];s.du[i]=s.dv[i]=0;s.markU[i]=nu;s.markV[i]=nv;t.transfer++;}
   nu=clamp(nu,.00003,.99997);nv=clamp(nv,.00003,.99997);
  }else{
   const g2=geoIndex(f,nu,nv),v2=g2*12;
   if(mov&&g!==g2&&!s.hold[i]&&((glass&&s.pr.bytes[g2]<128&&a[v2+11]<a[q+11])||(nz>.58&&a[v2+8]<.39&&a[q+11]<1.18))&&rand(s)<.81){
    s.hold[i]=.32+1.05*rand(s);s.du[i]*=.14;s.dv[i]*=.14;t.edgeHolds++;
   }else if(s.hold[i]<0)s.hold[i]=0;
   const mx=(nu-s.markU[i])*a[q+9],my=(nv-s.markV[i])*a[q+10];
   if(sqr(mx)+sqr(my)>.00020){record(s,i,f,s.markU[i],s.markV[i],nu,nv,approxR(m)*(.34+.11*s.stick[i]));}
   // Tangential physical transport components, for deterministic direction tests.
   const disp=dt*drive;t.transportX+=(fx-normal*nx)*disp;t.transportY+=(fy-normal*ny)*disp;t.transportZ+=(fz-normal*nz)*disp;
  }
  s.u[i]=nu;s.v[i]=nv;
  let ix=Math.min(W-1,nu*W|0),iy=Math.min(H-1,nv*H|0),bin=(f*H+iy)*W+ix;
  // Merge neighboring drops by mass; no O(N^2) all-pairs pass.
  let radius=approxR(m),merged=-1;const guM=Math.max(.7,a[q+9]),gvM=Math.max(.45,a[q+10]);
  for(let y=Math.max(0,iy-1);y<=Math.min(H-1,iy+1)&&merged<0;y++)for(let x=Math.max(0,ix-1);x<=Math.min(W-1,ix+1)&&merged<0;x++){
   for(let j=s.bins[(f*H+y)*W+x];j>=0;j=s.chain[j]){
    let dx=(nu-s.u[j])*guM,dy=(nv-s.v[j])*gvM,rr=(radius+approxR(s.mass[j]))*1.19;
    if(dx*dx+dy*dy<rr*rr){merged=j;break;}
   }
  }
  if(merged>=0){let j=merged,old=s.mass[j],sum=old+m;
   s.u[j]+=(nu-s.u[j])*(m/sum);s.v[j]+=(nv-s.v[j])*(m/sum);s.du[j]+=(s.du[i]-s.du[j])*(m/sum);s.dv[j]+=(s.dv[i]-s.dv[j])*(m/sum);
   s.mass[j]=sum;if(sum>350)s.hold[j]=0;t.merged++;kill(s,i,false);massLeft+=m;continue;}
  s.chain[i]=s.bins[bin];s.bins[bin]=i;massLeft+=m;
 }
 t.storage=massLeft;
 for(let i=0;i<TRAILS;i++)if(s.life[i]>0)s.life[i]=Math.max(0,s.life[i]-dt*(rain>.10?.43:.71));
}
const enc=x=>clamp(Math.round((x+.65)*(255/2.3)),0,255);
function raster(s){
 const dat=s.atlas,a=s.pr.grid,off1=L*4,off2=2*off1;dat.fill(0);s.headRank.fill(1e6);s.trailRank.fill(1e6);
 for(let i=0;i<CAP;i++){
  let m=s.mass[i];if(m<=0)continue;
  const f=s.face[i],u=s.u[i],v=s.v[i],q=geoIndex(f,u,v)*12,um=s.pr.e[f===1||f===2?1:0]*2,vm=s.pr.e[f===0?1:2]*2;
  let rad=approxR(m)*(s.hold[i]>0?1.22:1),xx=u*W,yy=v*H;
  const vu=s.du[i]*um,vv=s.dv[i]*vm,speed=Math.min(.45,Math.hypot(vu,vv)),angle=(Math.atan2(vv,vu)+Math.PI)/(2*Math.PI);
  const w=(rad*2.1+.046*speed)*W/Math.max(.65,um),h=(rad*2.1+.046*speed)*H/Math.max(.65,vm);
  for(let y=Math.max(0,Math.floor(yy-h));y<=Math.min(H-1,Math.floor(yy+h));y++)for(let x=Math.max(0,Math.floor(xx-w));x<=Math.min(W-1,Math.floor(xx+w));x++){
   let j=y*AW+f*W+x,o=j*4,rank=sqr((x+.5-xx)*um/W)+sqr((y+.5-yy)*vm/H)-sqr(rad);
   if(rank>=s.headRank[j])continue;s.headRank[j]=rank;dat[o]=enc(xx-x);dat[o+1]=enc(yy-y);dat[o+2]=clamp(Math.round(rad*17000),1,255);dat[o+3]=Math.round(angle*255);
   dat[o+off2]=Math.round(speed*(255/.45));dat[o+off2+3]=s.hold[i]>0?220:s.motion[i]?145:70;
  }
 }
 for(let i=0;i<TRAILS;i++){
  const fade=s.life[i];if(fade<=0)continue;
  const f=s.tf[i],ax=s.au[i]*W,ay=s.av[i]*H,bx=s.bu[i]*W,by=s.bv[i]*H,um=s.pr.e[f===1||f===2?1:0]*2/W,vm=s.pr.e[f===0?1:2]*2/H;
  const rad=s.width[i]*(.40+.60*fade),dx=(bx-ax)*um,dy=(by-ay)*vm,den=Math.max(1e-10,dx*dx+dy*dy);
  for(let y=Math.max(0,Math.floor(Math.min(ay,by)-rad*1.9/vm));y<=Math.min(H-1,Math.floor(Math.max(ay,by)+rad*1.9/vm));y++)for(let x=Math.max(0,Math.floor(Math.min(ax,bx)-rad*1.9/um));x<=Math.min(W-1,Math.floor(Math.max(ax,bx)+rad*1.9/um));x++){
   let j=y*AW+f*W+x,o=j*4,px=(x+.5-ax)*um,py=(y+.5-ay)*vm,t=clamp((px*dx+py*dy)/den,0,1),d2=sqr(px-dx*t)+sqr(py-dy*t),rank=d2-sqr(rad);
   if(rank>=s.trailRank[j])continue;s.trailRank[j]=rank;
   dat[o+off1]=enc(ax-x);dat[o+off1+1]=enc(ay-y);dat[o+off1+2]=enc(bx-x);dat[o+off1+3]=enc(by-y);
   dat[o+off2+1]=clamp(Math.round(rad*22500),1,255);dat[o+off2+2]=Math.round(fade*255);
  }
 }
 s.version++;return dat;
}
function update(s,time,Fv,rain,wet){
 if(!Number.isFinite(time))return false;
 let restart=!Number.isFinite(s.stamp)||time<s.stamp-.04,dt=restart?0:Math.max(0,time-s.stamp);s.stamp=time;
 // Replay seeks / a long time outside the camera deterministically re-prime the film
 // in its new weather; never fast-forward hundreds of particle steps on one frame.
 if(restart){
  s.seed=seedFor(s.id);s.mass.fill(0);s.motion.fill(0);s.life.fill(0);s.spare.length=0;for(let i=CAP-1;i>=0;i--)s.spare.push(i);
  s.drops=s.births=s.acc=s.trailIndex=0;s.lastWet=0;
  for(const k of Object.keys(s.stats))if(k!=='uploads'&&k!=='uploadedBytes')s.stats[k]=0;
  // An already wet forecast has a stocked surface at first sight; a genuinely dry
  // stage has none. Do not invent fresh rainfall from lingering road wetness.
  if(rain>.006){s.lastWet=Math.max(rain,.75*wet);addRain(s,Math.round(740*Math.sqrt(rain)*(.15+.85*wet)),rain,Fv[0],Fv[1]);}
  // Warm only a few existing large heads on sloping glass. They advance
  // over the baked surface; a parked wet forecast can already have short
  // nonlinear trails above a mobile drop instead of an unnaturally dry pane.
  if(rain>.15){const a=s.pr.grid;let remain=20;
   for(let i=0;i<CAP&&remain;i++){if(s.mass[i]<42)continue;let f=s.face[i],u=s.u[i],v=s.v[i],g=geoIndex(f,u,v),q=g*12;
    if(s.pr.bytes[g]<128||a[q+8]>.89||a[q+8]<-.05)continue;remain--;
    let steps=2+(rand(s)*3|0);for(let j=0;j<steps;j++){g=geoIndex(f,u,v);q=g*12;
     const tan=Math.sqrt(Math.max(0,1-a[q+8]*a[q+8])),dl=.013+.013*s.stick[i];if(tan<.26)break;
     let un=u-a[q+2]*dl/tan,vn=v-a[q+5]*dl/tan;
     if(un<0||un>=1||vn<0||vn>=1||s.pr.bytes[geoIndex(f,un,vn)]<128)break;
     record(s,i,f,u,v,un,vn,approxR(s.mass[i])*(.25+.14*j/steps));
     s.life[(s.trailIndex+TRAILS-1)%TRAILS]=.49+.45*(j+1)/steps;u=un;v=vn;
    }s.u[i]=u;s.v[i]=v;
   }
  }
  s.primed=true;s.rain=rain;s.power=s.lastWet;return true;
 }
 if(dt>1.8&&rain<.008){
  // No draws or catch-up loop while a car is out of view. Age stored mass
  // on return rather than waking a fully wet car in a dry environment.
  const drying=dt*.60;
  for(let i=0;i<CAP;i++)if(s.mass[i]>0){let lost=Math.min(s.mass[i],drying*Math.cbrt(s.mass[i]));s.stats.evaporated+=lost;s.mass[i]-=lost;if(s.mass[i]<=0)kill(s,i,false);}
  s.lastWet=Math.max(0,s.lastWet-.051*dt);s.life.fill(0);
 }
 s.acc+=Math.min(.17,dt);
 let stepped=false;while(s.acc>=STEP-1e-10){s.acc=Math.max(0,s.acc-STEP);advance(s,STEP,Fv,rain,wet);stepped=true;}
 s.power=clamp(Math.max(rain,s.lastWet),0,1);return stepped;
}
function forces(v,x,out){
 let m=v.model,wx=Number(x.weather?.wind?.[0]||0)+Number(x.weather?.extreme?.wind?.[0]||0),wy=Number(x.weather?.wind?.[1]||0)+Number(x.weather?.extreme?.wind?.[1]||0);
 let vx=(v.side||0)-(m[0]*wx+m[1]*wy),vy=(v.velocity||0)-(m[4]*wx+m[5]*wy),speed=Math.hypot(vx,vy);
 const drag=Math.min(3.05,.00248*speed*speed)/Math.max(.001,speed);
 out[0]=clamp(-m[2]-clamp(v.waterLateral||0,-18,18)*.070-vx*drag,-2.45,2.45);
 out[1]=clamp(-m[6]-clamp(v.waterAccel||0,-18,16)*.073-vy*drag,-3.9,3.9);
 out[2]=-Math.max(.16,m[10]);return out;
}
function renderer(gl,bind,k,qa,unit,stage){
 const states=new Map(),force=new Float32Array(3);let texture=null,wide=false,owner=null,lastV=-1;
 const fallback=typeof location!=='undefined'&&new URLSearchParams(location.search).get('bodyRain')==='legacy';
 const get=(id)=>{if(!states.has(id))states.set(id,create(id));return states.get(id);};
 function set(u,v,frame,id){
  if(u.rwRainMeta==null)return;
  // Sampler2DArray occupies the ARRAY target of the existing frameTex unit (the
  // body pass never samples frameTex). Other passes use its 2D target untouched.
  if(!texture){bind('frameTex');texture=gl.createTexture();if(texture){gl.bindTexture(gl.TEXTURE_2D_ARRAY,texture);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,1,1,3,0,gl.RGBA,gl.UNSIGNED_BYTE,null);}}
  const rain=clamp(frame.weather?.rain??((k!=='swe'&&(stage?.rain||k==='fir'))?.68:0),0,1),wet=clamp(frame.weather?.wetness??((k!=='swe'&&(stage?.rain||k==='fir'))?.88:0),0,1);
  const prior=states.get(id),active=rain>.005||prior&&prior.power>.002;
  gl.uniform1i(u.rwRainState,unit);
  if(fallback||!texture||!active){gl.uniform4f(u.rwRainMeta,0,0,0,fallback||!texture||k==='swe'&&!frame.weather?0:1);return;}
  const s=get(id);if(!s){gl.uniform4f(u.rwRainMeta,0,0,0,0);return;}
  const time=frame.t??frame.info?.[0]??0;forces(v,frame,force);
  const changed=update(s,time,force,rain,wet);
  if(changed||owner!==s||lastV!==s.version){
   bind('frameTex');gl.bindTexture(gl.TEXTURE_2D_ARRAY,texture);
   if(!wide){gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,AW,H,3,0,gl.RGBA,gl.UNSIGNED_BYTE,null);wide=true;}
   if(changed||!s.version)raster(s);
   gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,0,AW,H,3,gl.RGBA,gl.UNSIGNED_BYTE,s.atlas);s.stats.uploads++;s.stats.uploadedBytes+=s.atlas.byteLength;
   owner=s;lastV=s.version;
  }
  gl.uniform3fv(u.rwRainCenter,s.pr.c);gl.uniform3fv(u.rwRainExtent,s.pr.e);
  gl.uniform4f(u.rwRainMeta,s.acc,s.power,rain,1);
 }
 if(qa)globalThis.RallyWaterQA86={get(id){const s=states.get(id);return s?{...s.stats,count:s.drops,version:s.version,wet:s.power,active:owner===s}:null;}};
 return {set};
}
return {renderer,create,advance,update,raster,forces,profile,mapFace,geoIndex,spawn,STEP};
})();
// RALLY_BODY_WATER_V86_END
