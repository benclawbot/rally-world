/* RALLY_EXTREME_TORNADO_V81: curved core and stream-function radial/axial
 * field, stateful advected condensate/dust modes; real-time VFX, not weather prediction. */
globalThis.RallyExtremeV81Requested=typeof location!=='undefined'&&new URLSearchParams(location.search).get('extremeV81')==='1';
globalThis.RallyExtremeTornadoV81=(()=>{
 const TAU=2*Math.PI,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),
  smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t);},
  smoothD=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t>0&&t<1?6*t*(1-t)/(b-a):0;},
  mix=(a,b,t)=>a+(b-a)*t,period=x=>(x%TAU+TAU)%TAU;
 function shape(e,out){
  const t=e.phase??0;
  out[0]=119+29*Math.sin(t*.027)+12*Math.sin(t*.091);out[1]=64+39*Math.sin(t*.018+1.2);
  out[2]=-33+26*Math.sin(t*.044+1.4);out[3]=24+30*Math.cos(t*.039+.63);return out;
 }
 const axes=new Float64Array(4);
 function relativeFlow(e,x,z,metres,out){
  const h=Math.max(0,metres),H=Math.max(10,e.height||850),u=clamp(h/H),R0=Math.max(12,e.radius||72),s=clamp(e.strength||0);
  shape(e,axes);const cX=axes[0]*u*u+axes[2]*4*u*(1-u),cZ=axes[1]*u*u+axes[3]*4*u*(1-u),
   dx=x-e.x-cX,dz=z-e.z-cZ,r=Math.hypot(dx,dz),ux=r>1e-7?dx/r:0,uz=r>1e-7?dz/r:0,
   R=R0*(1+1.36*u*u),Rp=2.72*R0*u/H,q=r/R,q2=q*q,gauss=Math.exp(-.5*q2),
   boundary=s*(1-smooth(220,880,r)),top=1-smooth(.84,1.09,h/H),topD=-smoothD(.84,1.09,h/H)/H,
   groundRise=1-Math.exp(-h/38),groundD=Math.exp(-h/38)/38,profile=groundRise*top,
   profileD=groundD*top+groundRise*topD;
  // Psi=.5 W r² exp(-r²/2R²) f(h). vr=-dPsi/dh /r; vz=dPsi/dr /r.
  const W=37*boundary,vr=-.5*W*r*gauss*(profileD+profile*r*r*Rp/(R*R*R)),vz=W*gauss*profile*(1-.5*q2);
  const vt=63*boundary*(2*q/(1+q2))*(1-.22*u)*top;
  out[0]=ux*vr-uz*vt;out[1]=uz*vr+ux*vt;out[2]=vz;
  if(out.length>5){out[3]=vr;out[4]=vt;out[5]=r;}return out;
 }
 function velocity(e,x,z,height,out=new Float64Array(3)){
  relativeFlow(e,x,z,height-e.base,out);
  const influence=(e.strength||0)*(1-smooth(200,880,Math.hypot(x-e.x,z-e.z)));
  out[0]+=8*influence;out[1]+=(1.8+.65*Math.cos((e.phase??0)*.037))*influence;return out;
 }
 const ground=new Float64Array(3);
 function groundWind(e,x,z){if(!(e.strength>.001))return [0,0];velocity(e,x,z,e.base+2.2,ground);return [ground[0],ground[1]];}
 const glsl=`
 float rwTorHash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+31.32);return fract((p.x+p.y)*p.z);}
 float rwTorNoise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(mix(rwTorHash(i),rwTorHash(i+vec3(1,0,0)),f.x),mix(rwTorHash(i+vec3(0,1,0)),rwTorHash(i+vec3(1,1,0)),f.x),f.y),
   mix(mix(rwTorHash(i+vec3(0,0,1)),rwTorHash(i+vec3(1,0,1)),f.x),mix(rwTorHash(i+vec3(0,1,1)),rwTorHash(i+vec3(1,1,1)),f.x),f.y),f.z);}
 vec2 rwTorRotate(vec2 a,float v){float c=cos(v),s=sin(v);return vec2(c*a.x-s*a.y,s*a.x+c*a.y);}
 vec2 rwV81TornadoField(vec3 p){
  vec2 xy=p.xy-rwTor0.xy;
  float H=max(10.,rwTor0.w),R=max(12.,rwTor1.x),strength=rwTor1.y;
  float h0=p.z-rwTor0.z;
  float ground=clamp(dot(xy,rwTor2.zw),-65.,65.)*exp(-max(h0,0.)*.019);
  float groundH=h0-ground;float u=clamp(h0/H,0.,1.);
  vec2 core=rwTor1.zw*u*u+rwTor2.xy*(4.*u*(1.-u)),d=xy-core;
  float r=length(d),lo=smoothstep(.02,.46,u),hi=smoothstep(.48,.94,u);
  float radius=R*(.43+.83*lo+1.40*hi),rn=r/radius;
  if(h0>H+680.||groundH< -3.)return vec2(0.,1.);
  // Avoid empty ray samples. The denser, more legible condensation shell
  // includes a broad body, especially at the sky attachment.
  float ph=rwTor3.w,cloud=0.,dust=0.,wall=0.,deck=0.;
  if(rn<1.45){
   vec2 local=d/max(18.,radius);
   // At most two neighboring advected bands, rather than 3 per sample.
   float broad;
   if(u<.48){
    vec2 f0=rwTorRotate(local,-rwTor3.x),f1=rwTorRotate(local,-rwTor3.y);
    float n0=rwTorNoise(vec3(f0*2.3,h0/R*.51-ph)),n1=rwTorNoise(vec3(f1*3.1,h0/R*.63-ph*.85+8.));broad=mix(n0,n1,lo);
   }else{
    vec2 f1=rwTorRotate(local,-rwTor3.y),f2=rwTorRotate(local,-rwTor3.z);
    float n1=rwTorNoise(vec3(f1*3.1,h0/R*.63-ph*.85+8.)),n2=rwTorNoise(vec3(f2*2.2,h0/R*.57-ph*.72+21.));broad=mix(n1,n2,hi);
   }
   float shear=rwTorNoise(vec3(rwTorRotate(local,-rwTor4.z)*6.1,h0/R*2.1-ph*1.55));
   float contour=rn/(.73+.47*broad+.17*shear),shell=1.-smoothstep(.50,1.17,contour);
   float throat=smoothstep(-.012,.046,u)*(1.-smoothstep(.93,1.075,h0/H));
   cloud=shell*throat*(.32+.68*broad)*(.63+.45*shear)*rwTor4.x;
  }
  if(groundH<R*1.88&&length(xy)<R*3.20){
   vec2 g=rwTorRotate(xy/(R*1.3),-rwTor4.w);
   float groundNoise=rwTorNoise(vec3(g*2.4,groundH/R*.89-ph*.51+11.)),baseHeight=R*(.49+.92*groundNoise);
   float skirt=(1.-smoothstep(.91,3.03,length(xy)/R+.36*(groundNoise-.5)))*(1.-smoothstep(.12*R,baseHeight+R*.15,groundH))*smoothstep(-2.,4.,groundH);
   dust=rwTor4.y*skirt*(.38+.62*groundNoise);
  }
  // Local rotating wall-cloud base: a broad, flattened irregular bank
  // attached to and flowing into the condensation cone. It is a bounded
  // part of this storm, not a screen replacement or another global cloud.
  if(h0>H*.80){
   vec2 head=xy-rwTor1.zw;
   vec2 w=rwTorRotate(head,-rwTor3.z*.35)/vec2(R*4.85,R*3.90);
   float wr=length(w),v=h0-H;
   if(wr<1.36){
    float n=rwTorNoise(vec3(w*2.7,v/(R*.9)-ph*.31+18.));
    float fold=rwTorNoise(vec3(w*5.4,v/(R*.65)-ph*.47+32.));
    float lobed=wr/(.85+.29*n+.12*fold);
    float rim=1.-smoothstep(.54,1.16,lobed);
    // Lower cloud reaches toward the funnel near the center; the outer
    // bank rides higher. Slightly ragged underside and softly rolling dome.
    float lower=-H*.145+H*.115*wr+(n-.5)*R*.56;
    float upper=clamp(R*1.85+(fold-.4)*R*.65,82.,178.);
    float cap=smoothstep(lower-18.,lower+36.,v)*(1.-smoothstep(upper*.62,upper,v));
    wall=rim*cap*(.48+.52*n)*(.79+.22*fold)*rwTor4.x;
   }
  }
  // A real storm-scale LOCAL parent canopy, not an isolated circular
  // puff. The cloud-bearing circulation has a broad flat base, irregular
  // flanking cells, a higher main updraft and an asymmetric downstream
  // anvil. Artist-bounded overlap is smooth; no global sky colour change.
  if(h0>H*.88){
   float v=h0-H;
   float angle=atan(rwTor1.w,max(1.,rwTor1.z))*.37+.08;
   vec2 g=rwTorRotate(xy-rwTor1.zw,-angle)/R;
   if(abs(g.x)<36.&&abs(g.y)<21.&&v<672.){
    // Connected, uneven storm lobes. The longer downwind anvil blends
    // into the main updraft, and two shorter flanks break the UFO rim.
    float main=length((g-vec2(-1.5,.7))/vec2(14.,9.5));
    float anvil=length((g-vec2(10.4,-1.3))/vec2(19.8,8.7));
    float flankA=length((g-vec2(-7.6,5.4))/vec2(9.9,7.5));
    float flankB=length((g-vec2(4.8,-6.0))/vec2(11.0,6.3));
    float shape=min(min(main,anvil),min(flankA,flankB));
    if(shape<1.38){
     // A moving coarse volume and independent, smaller rolling billows.
     // Both material coordinates follow the integrated upper phase.
     vec2 adv=rwTorRotate(g,-rwTor3.z*.11);
     float n=rwTorNoise(vec3(adv*.26,v/(R*1.7)-ph*.12+50.));
     float fold=rwTorNoise(vec3(adv*.77,v/(R*.83)-ph*.24+71.));
     float rim=1.-smoothstep(.71,1.18,shape/(.87+.28*n+.12*fold));
     // Flattened cloud base outside the central mesocyclone; the attached
     // wall cloud still lowers into the funnel at the circulation centre.
     float nearCore=1.-smoothstep(2.,10.,length(g));
     float lower=-R*.53+R*.22*(n-.5)-R*.38*nearCore;
     float tower=(1.-smoothstep(.22,1.04,main));
     float flank=(1.-smoothstep(.25,1.04,min(flankA,flankB)));
     float top=clamp(R*(2.55+2.75*tower+1.05*flank+.95*n+.66*fold),160.,652.);
     float base=smoothstep(lower-18.,lower+32.,v);
     float vertical=base*(1.-smoothstep(top*.58,top,v));
     // Broad turrets and darker intervening seams rather than a smooth
     // rotational disk. The entire shape remains a single optical volume.
     float lobes=(.31+.69*n)*(.65+.42*fold);
     deck=rim*vertical*lobes*rwTor4.x;
    }
   }
  }
  float attached=max(cloud,.90*wall)+.14*min(cloud,wall);
  float cloudMatter=max(attached,.81*deck)+.12*min(attached,deck);
  float extinction=strength*(.038*cloudMatter+.020*dust);
  float shade=clamp(1.-strength*(.43*cloudMatter+.37*dust+.18*wall+.37*deck),.21,1.);
  return vec2(max(0.,extinction),shade);
 }`;
 const states=new WeakMap(),fallback={},vf=new Float64Array(6),core=new Float64Array(4);
 function prepareState(frame,world,e,time){
  const owner=world&&typeof world==='object'?world:fallback;
  let s=states.get(owner);
  if(!s){s={time:-Infinity,phase:[0,0,0],axial:0,radial:0,dustPhase:0,water:.52,dust:.35,slopeX:0,slopeZ:0,lastTerrain:-Infinity,dustSource:.52};states.set(owner,s);}
  const w=frame.weather||{},q=Math.max(0,e.phase??0),dT=time-s.time,seek=!Number.isFinite(s.time)||dT<0||dT>1.4;
  if(seek){
   s.phase[0]=period(q*.62);s.phase[1]=period(q*.43);s.phase[2]=period(q*.25);s.axial=q*.10;s.radial=period(q*.44);s.dustPhase=period(q*.62);
   s.water=.48+.33*clamp(w.cover??.65)+.14*clamp(w.rain||0);s.dust=.32;s.lastTerrain=-Infinity;
  }
  if(time-s.lastTerrain>.28&&world?.terrainHeight){
   const d=48,cX=e.x,cZ=e.z;
   s.slopeX=clamp((world.terrainHeight(cX+d,cZ)-world.terrainHeight(cX-d,cZ))/(2*d),-.38,.38);
   s.slopeZ=clamp((world.terrainHeight(cX,cZ+d)-world.terrainHeight(cX,cZ-d))/(2*d),-.38,.38);
   const b=world.biomeMix?.(cX,cZ)||{};
   s.dustSource=clamp(.63+.20*(b.desert||0)+.18*(b.canyon||0)-.27*(b.forest||0)-.56*(b.snow||0),.10,.95);s.lastTerrain=time;
  }
  const dt=seek?0:clamp(dT,0,.25),H=e.height;
  if(dt>0){
   shape(e,core);let axial=0,radial=0;
   for(let i=0;i<3;i++){
    const u=i===0?.08:i===1?.43:.82,R=e.radius*(1+1.36*u*u),x=e.x+core[0]*u*u+core[2]*4*u*(1-u)+R,z=e.z+core[1]*u*u+core[3]*4*u*(1-u);
    relativeFlow(e,x,z,u*H,vf);s.phase[i]=period(s.phase[i]+(vf[4]/Math.max(12,R))*dt);
    axial+=vf[2]*dt/(3*Math.max(18,e.radius));radial+=vf[3]*dt/(3*Math.max(18,R));
   }
   s.axial+=axial;s.radial=period(s.radial+radial+s.phase[1]*dt*.045);
   relativeFlow(e,e.x+e.radius,e.z,6,vf);s.dustPhase=period(s.dustPhase+vf[4]/Math.max(14,e.radius)*dt);
   const humidity=clamp(.40+.45*(w.cover??.65)+.21*(w.rain||0),.31,1),condense=humidity*(.62+.38*e.strength);
   const entrain=clamp((Math.abs(vf[4])+Math.abs(vf[3])-14)/52)*s.dustSource*(1-.68*(w.wetness||0))*(1-.83*(w.snowCover||0));
   s.water=mix(s.water,condense,1-Math.exp(-dt/3.1));s.dust=mix(s.dust,entrain,1-Math.exp(-dt/1.8));
  }
  s.time=time;return s;
 }
 function fill(frame,world,out){
  const e=frame.weather?.extreme?.tornado;if(!e||!(e.strength>.004)){out[3]=0;return false;}
  const time=frame.weather.elapsed??frame.t??0,s=prepareState(frame,world,e,time),R=Math.max(12,e.radius),H=Math.max(10,e.height);
  shape(e,core);// Conservative, oriented world AABB including the asymmetric anvil.
  // The shared compositor retains its much smaller lower interval.
  const a=Math.atan2(core[1],Math.max(1,core[0]))*.37+.08,ca=Math.cos(a),sa=Math.sin(a);
  const rx=R*(36*Math.abs(ca)+21*Math.abs(sa))+12,rz=R*(36*Math.abs(sa)+21*Math.abs(ca))+12,
   minX=Math.min(e.x-rx,e.x+core[0]-rx),maxX=Math.max(e.x+rx,e.x+core[0]+rx),
   minZ=Math.min(e.z-rz,e.z+core[1]-rz),maxZ=Math.max(e.z+rz,e.z+core[1]+rz);
  out[0]=minX;out[1]=minZ;out[2]=e.base-85;out[3]=e.strength;out[4]=maxX;out[5]=maxZ;out[6]=e.base+H+690;out[7]=0;
  out[8]=e.x;out[9]=e.z;out[10]=e.base;out[11]=H;out[12]=R;out[13]=e.strength;out[14]=core[0];out[15]=core[1];out[16]=core[2];out[17]=core[3];out[18]=s.slopeX;out[19]=s.slopeZ;
  out[20]=s.phase[0];out[21]=s.phase[1];out[22]=s.phase[2];out[23]=s.axial;out[24]=s.water;out[25]=s.dust;out[26]=s.radial;out[27]=s.dustPhase;
  out[28]=.86-.075*s.dust;out[29]=.885-.103*s.dust;out[30]=.91-.135*s.dust;out[31]=.44;return true;
 }
 return {glsl,shape,relativeFlow,velocity,groundWind,fill};
})();
