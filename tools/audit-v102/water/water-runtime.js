// RW_ROAD_WATER_V102_BEGIN. Render-only history; no grip, input or weather forcing.
// Inspired by Rainline's road-water.ts / wheel-wake.ts (MIT, Rainline contributors).
// Our wetted tracks follow continuous wheel segments, not particles or geometry.
const RallyRoadWaterV102=(()=>{
 const N=6,life=.72,interval=.14,limit=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
 function integrate(level,rain,seconds){
  return level+(rain-level)*-Math.expm1(-Math.max(0,seconds)/(rain>level?9:115));
 }
 // A location samples the actual cyclic rain forecast, not the weather the
 // driver saw elsewhere. Replay seeks, teleports and first spawn are determinate.
 function bake(schedule){
  const period=schedule[schedule.length-1][0],lut=new Float32Array(period);let level=0;
  for(let run=0;run<3;run++){let j=1;for(let i=0;i<period;i++){
   const p=i+.5;while(j<schedule.length-1&&p>schedule[j][0])j++;
   const a=schedule[j-1],b=schedule[j],t=limit((p-a[0])/(b[0]-a[0])),f=t*t*(3-2*t);
   lut[i]=level;level=integrate(level,limit((a[2]+(b[2]-a[2])*f-.055)/.72),1);
  }}
  return lut;
 }
 function sample(lut,elapsed,x,y,liquid){
  const n=lut.length,t=((elapsed+18*Math.sin(x*.00041)+12*Math.sin(y*.00029))%n+n)%n,i=Math.floor(t);
  const water=(lut[i]+(lut[(i+1)%n]-lut[i])*(t-i))*limit(liquid);
  return limit((water-.055)/.945);
 }
 function path(){
  const a=new Float32Array(4*N),b=new Float32Array(4*N),m=new Float32Array(4*N),box=new Float32Array(4);
  const start=new Float64Array(N),end=new Float64Array(N).fill(-Infinity);
  let slot=-1,writer=-1,prev=false,haveClock=false,last=0,lx=0,ly=0,rx=0,ry=0,z=0,oldAlive=false;
  function update(f,world){
   const now=f.t,dt=now-last,weather=f.weather;
   if(!Number.isFinite(now))return false;
   const awake=!world||!!weather&&(Math.max(weather.standingWater||0,weather.wetness||0)>.055&&(weather.snowCover||0)<.88);
   const v=f.vehicle,c=f.chassis,sgn=(f.rwSignedV102??v?.velocity??f.vel)<0?-1:1,speed=Math.abs(v?.speed??f.rwSignedV102??f.vel??0);
   let ax=0,ay=0,bx=0,by=0,hz=0,hasPose=false;
   if(awake&&f.rwContactV102!==false&&v?.grounded!==false&&!(v?.off>.7)&&speed>=1.45){
    const idx=sgn>0?0:2,p=v?.pivots;
    if(p?.[idx]&&p[idx+1]){
     ax=p[idx][0];ay=p[idx][1];bx=p[idx+1][0];by=p[idx+1][1];hz=(p[idx][2]+p[idx+1][2])*.5;hasPose=true;
    }else if(c){
     // Untranslate the cockpit's fixed (.137,-.43) offset before applying
     // the real model's track and wheelbase. No screen/camera coordinates.
     const track=RallyStage.sedan.track??.785,half=RallyStage.sedan.half??1.275;
     const cx=c[12]-.137*c[0]+(.43-sgn*half)*c[4],cy=c[13]-.137*c[1]+(.43-sgn*half)*c[5];
     ax=cx-track*c[0];ay=cy-track*c[1];bx=cx+track*c[0];by=cy+track*c[1];
     hz=c[14]-.137*c[2]+(.43-sgn*half)*c[6]-1.334;hasPose=true;
    }
   }
   if(hasPose)hasPose=Number.isFinite(ax+ay+bx+by+hz);
   const cut=!haveClock||f.replayReset||dt<0||dt>.55||(prev&&hasPose&&Math.hypot(ax-lx,ay-ly)>Math.max(7,3+speed*Math.max(0,dt)*1.65));
   if(cut){end.fill(-Infinity);prev=false;writer=-1;}
   else if(dt===0)return false; // Extra render passes or a paused game do not age water.
   if(hasPose&&prev&&dt>0){
    if(writer<0||last-start[writer]>=interval){
     writer=slot=(slot+1)%N;start[writer]=last;
     const i=writer*4;a[i]=lx;a[i+1]=ly;b[i]=rx;b[i+1]=ry;m[i+2]=z;
    }
    const i=writer*4;a[i+2]=ax;a[i+3]=ay;b[i+2]=bx;b[i+3]=by;
    end[writer]=now;m[i+1]=now-start[writer];m[i+3]=hz;
   }else writer=-1;
   haveClock=true;last=now;prev=hasPose;
   if(hasPose){lx=ax;ly=ay;rx=bx;ry=by;z=hz;}
   let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity,alive=false;
   for(let i=0;i<N;i++){
    const k=i*4,age=now-end[i];m[k]=age>=0&&age<life?age:-1;
    if(m[k]<0)continue;alive=true;
    minX=Math.min(minX,a[k],a[k+2],b[k],b[k+2]);minY=Math.min(minY,a[k+1],a[k+3],b[k+1],b[k+3]);
    maxX=Math.max(maxX,a[k],a[k+2],b[k],b[k+2]);maxY=Math.max(maxY,a[k+1],a[k+3],b[k+1],b[k+3]);
   }
   if(alive){box[0]=minX-1.7;box[1]=minY-1.7;box[2]=maxX+1.7;box[3]=maxY+1.7;}
   else {box[0]=box[1]=1;box[2]=box[3]=-1;}
   const dirty=oldAlive||alive||cut;oldAlive=alive;return dirty;
  }
  function upload(gl,u){
   const pos=u.rwWakeBoxV102;if(pos==null)return;
   gl.uniform4fv(pos,box);
   if(!oldAlive)return;
   gl.uniform4fv(u['rwWakeLeftV102[0]'],a);gl.uniform4fv(u['rwWakeRightV102[0]'],b);gl.uniform4fv(u['rwWakeAgeV102[0]'],m);
  }
  return {update,upload};
 }
 const glsl=`
uniform vec4 rwWakeBoxV102, rwWakeLeftV102[6], rwWakeRightV102[6], rwWakeAgeV102[6];
vec2 rwWheelSlopeV102(vec3 point,vec4 ends,vec4 timing){
 vec2 d=ends.zw-ends.xy,to=point.xy-ends.xy;float l2=dot(d,d);
 if(l2<.0001) return vec2(0.);
 float u=dot(to,d)/l2;
 if(u<0.||u>=1.)return vec2(0.);
 float age=timing.x+(1.-u)*timing.y;
 if(age>.72||abs(point.z-mix(timing.z,timing.w,u))>.72)return vec2(0.);
 vec2 delta=to-d*u;float r=length(delta);
 float crest=r-(.095+1.63*age);
 if(abs(crest)>.245)return vec2(0.);
 float envelope=1.-smoothstep(.025,.245,abs(crest));
 float force=mix(.32,1.,smoothstep(1.,16.,sqrt(l2)/max(.002,timing.y)));
 return delta/max(.018,r)*sin(crest*22.)*envelope*(1.-age/.72)*force;
}
vec2 rwWetWakeV102(vec3 p,float pool,float footprint){
 if(pool<.07||footprint>.21||any(lessThan(p.xy,rwWakeBoxV102.xy))||any(greaterThan(p.xy,rwWakeBoxV102.zw)))return vec2(0.);
 vec2 slope=vec2(0.);
 for(int i=0;i<6;i++){vec4 tm=rwWakeAgeV102[i];if(tm.x<0.)continue;
  slope+=rwWheelSlopeV102(p,rwWakeLeftV102[i],tm)+rwWheelSlopeV102(p,rwWakeRightV102[i],tm);
 }
 return clamp(slope,vec2(-1.),vec2(1.))*.105*smoothstep(.07,.48,pool)*(1.-smoothstep(.075,.21,footprint));
}
`;
 return {integrate,bake,sample,path,glsl};
})();
// RW_ROAD_WATER_V102_END
