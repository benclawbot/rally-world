/* RALLY_EXTREME_HABOOB_V81
 * Advected density current; a low, persistent dusty wake plus a taller,
 * non-planar, rolling turbulent head. Reduced physical model, not an LES.
 * World coordinates are metres (x, map-z, elevation). See README.
 */
globalThis.RallyExtremeHaboobV81=(()=>{
 const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),
  mix=(a,b,t)=>a+(b-a)*t,
  smooth=(a,b,x)=>{let t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
 const QMIN=-4350,QMAX=1100,GRID_DT=8;
 const cache=new WeakMap();
 const fallback={};
 function boundedTerrain(world,x,y,base=0){
  if(!world?.terrainHeight)return base;
  const b=world.bounds;
  if(b){x=clamp(x,b.minX,b.maxX);y=clamp(y,b.minZ,b.maxZ);}
  const h=world.terrainHeight(x,y);
  return Number.isFinite(h)?h:base;
 }
 function drySource(world,x,y){
  if(!world?.biomeMix)return 1;
  const b=world.bounds;
  if(b){x=clamp(x,b.minX,b.maxX);y=clamp(y,b.minZ,b.maxZ);}
  if(world.lakeAt?.(x,y)?.water)return 0;
  const m=world.biomeMix(x,y);
  return clamp((m.desert||0)+(m.canyon||0)*.74+(m.meadow||0)*.22+(m.forest||0)*.055+(m.alpine||0)*.13);
 }
 // Terrain-following means a geographically fixed, coarse 3×3 height model
 // sampled over the complete moving front, NOT the height at the camera.
 // Cache adjacent time knots. Interpolating a shared knot keeps motion C0
 // continuous across the 8 second refresh. Only inactive→active/seek rebuild.
 function makeGrid(world,s,region,front){
  const a=new Float64Array(12),south=region[0],north=region[3];
  for(let j=0;j<3;j++){
   let dust=0,y=mix(south,north,j*.5);
   for(let i=0;i<3;i++){
    const q=mix(QMIN,QMAX,i*.5),x=(front+q-y*s.nz)/s.nx;
    a[4*j+i]=boundedTerrain(world,x,y,s.base||0);
    dust+=drySource(world,x,y);
   }
   a[4*j+3]=dust/3;
  }
  return a;
 }
 function fill(frame,world,out){
  const w=frame?.weather??frame,s=w?.extreme?.sandstorm,region=w?.extreme?.southBounds;
  if(!s||!region||!(s.strength>.001)){
   out.fill(0);return false;
  }
  const elapsed=w.elapsed||0,cycle=((elapsed%10800)+10800)%10800,
   phase=cycle-1010,knot=Math.floor(phase/GRID_DT),p=clamp(phase/GRID_DT-knot),
   front0=s.front-34*(phase-knot*GRID_DT),front1=front0+34*GRID_DT;
  const key=world||fallback,old=cache.get(key);
  let record=old;
  if(!record||record.knot!==knot||record.region!==region[3]||Math.abs(record.front-front0)>.001){
   const a=old&&old.knot+1===knot&&old.region===region[3]&&Math.abs(old.front+34*GRID_DT-front0)<.001?
    old.b:makeGrid(world,s,region,front0);
   record={knot,front:front0,region:region[3],a,b:makeGrid(world,s,region,front1)};
   cache.set(key,record);
  }
  let lo=Infinity,hi=-Infinity;
  for(let j=0;j<12;j++){
   const value=mix(record.a[j],record.b[j],p);
   out[16+j]=value;
   if(j%4!==3){lo=Math.min(lo,value);hi=Math.max(hi,value);}
  }
  // Conservative volume support in each axis, covering the irregular nose
  // and all elevations represented by the field's sampled base.
  out[0]=(s.front+QMIN-Math.max(region[0]*s.nz,region[3]*s.nz))/s.nx-15;
  out[1]=region[0];out[2]=lo-210;out[3]=s.strength;
  out[4]=(s.front+QMAX-Math.min(region[0]*s.nz,region[3]*s.nz))/s.nx+15;
  out[5]=region[3];out[6]=hi+850;out[7]=0;
  out[8]=s.front;out[9]=s.nx;out[10]=s.nz;out[11]=s.strength;
  out[12]=region[0];out[13]=region[1];out[14]=region[3];out[15]=s.height||340;
  // Linear mineral-scattering albedo; reduced warm red/orange, not hot white.
  out[28]=.69;out[29]=.43;out[30]=.23;out[31]=.49;
  return true;
 }
 function soil(world,x,y,wetness,wind){
  // Fine aerosols do not need a fresh dust source under the viewer. Saltating
  // visible grains do: wet soil, lakes and vegetation inhibit emission.
  const dry=drySource(world,x,y)*(1-clamp(wetness||0)*.9),
   speed=Math.hypot(wind[0],wind[1]),threshold=7,
   salt=clamp((speed-threshold)/17)**1.45*dry,
   h=boundedTerrain(world,x,y,0);
  let sx=0,sy=0;
  if(salt>.005){
   sx=clamp((boundedTerrain(world,x+9,y,h)-boundedTerrain(world,x-9,y,h))/18,-.7,.7);
   sy=clamp((boundedTerrain(world,x,y+9,h)-boundedTerrain(world,x,y-9,h))/18,-.7,.7);
  }
  return {x,y,h,sx,sy,dry,salt};
 }
 const glsl=`
 // Continuous low-resolution optical-density field, advected by the original
 // deterministic moving front. Fine aerosol is volume extinction, not dots.
 float rwHabInterp(vec3 row,float u){
  return u<.5?mix(row.x,row.y,2.*u):mix(row.y,row.z,2.*u-1.);
 }
 vec2 rwHabGround(float q,float y){
  float u=clamp((q+4350.)/5450.,0.,1.),v=clamp((y-rwHab1.x)/(rwHab1.z-rwHab1.x),0.,1.);
  vec2 a=vec2(rwHabInterp(rwHab2.xyz,u),rwHab2.w),
       b=vec2(rwHabInterp(rwHab3.xyz,u),rwHab3.w),
       c=vec2(rwHabInterp(rwHab4.xyz,u),rwHab4.w);
  return v<.5?mix(a,b,2.*v):mix(b,c,2.*v-1.);
 }
 vec2 rwV81HaboobField(vec3 p){
  vec2 n=rwHab0.yz;
  float q0=dot(p.xy,n)-rwHab0.x;
  if(q0<=-4350.||q0>=1100.||p.y<rwHab1.x||p.y>rwHab1.z)return vec2(0.,1.);
  float lateral=dot(p.xy,vec2(-n.y,n.x)),t=stormTime;
  vec2 ground=rwHabGround(q0,p.y);
  // Preserve support over dunes between coarse geographic height knots.
  float h=max(-95.,p.z-ground.x);
  float lobe=sin(lateral*.0057+t*.038),rag=sin(lateral*.0133-t*.072+lobe*.83);
  float H=rwHab1.w*(.96+.19*lobe+.08*rag);
  float hn=h/max(65.,H);
  // The nose rolls back with height. Low-level advancing gusts reach out
  // ahead of the billowing lifted head; the turbulent front is lobed.
  float frontWarp=164.*lobe+66.*rag+34.*sin(lateral*.026+t*.22+hn*3.);
  float q=q0-frontWarp,band=smoothstep(rwHab1.x,rwHab1.y,p.y);
  band*=1.-smoothstep(rwHab1.z-430.,rwHab1.z,p.y);
  float along=smoothstep(-4350.,-2550.,q)*(1.-smoothstep(420.,870.,q));
  // Recirculation around the head: cross section is an open, warped roll,
  // with continuously moving arcs instead of a single sliding noise mask.
  vec2 R=vec2((q+225.+140.*hn*hn)/575.,(hn-.49)/.82);
  float angle=atan(R.y,R.x),phase=angle*3.-.57*t+lateral*.009;
  float radial=length(R),angularMix=smoothstep(.06,.34,radial);
  float radius=radial+angularMix*(.08*sin(phase)+.065*sin(angle*5.+.38*t+lateral*.021));
  float head=(1.-smoothstep(.66,1.12,radius))*smoothstep(-1010.,-540.,q)*(1.-smoothstep(.97,1.59,hn));
  float folds=.65+.19*angularMix*sin(phase+3.*radius)+.11*sin(lateral*.017+q*.011-hn*4.2-.23*t);
  float wakeHeight=.28+.14*exp(-abs(q+1050.)/1550.);
  float wake=(1.-smoothstep(wakeHeight*.58,wakeHeight+.37,hn))*
             smoothstep(-3920.,-2500.,q)*(1.-smoothstep(-260.,430.,q));
  // Lofted material seeded by the head, advected back across the shallow wake.
  float loft=(1.-smoothstep(-.2,.67,abs(hn-(.66-.000065*q))))*
             smoothstep(-3400.,-1950.,q)*(1.-smoothstep(-610.,-100.,q));
  loft*=.60+.18*sin(q*.007+lateral*.005+hn*5.6+.11*t);
  float groundMix=.77+.23*ground.y;
  float body=along*band*rwHab0.w*groundMix;
  float density=body*(.0148*head*folds+.0074*wake*(.83+.16*lobe)+.0029*loft);
  // Soft lower boundary avoids flat colour sheets at coarse terrain-grid
  // interpolation; opaque terrain/depth already masks sub-ground density.
  density*=smoothstep(-105.,-25.,h);
  // Cheap approximate overlying optical mass for the key light. The denser
  // and deeper core is darker, but the warm sunlit top stays readable.
  float keyT=exp(-density*(35.+max(0.,H-h)*.47));
  return vec2(clamp(density,0.,.035),clamp(keyT,.045,1.));
 }`;
 return {glsl,fill,soil,drySource};
})();
