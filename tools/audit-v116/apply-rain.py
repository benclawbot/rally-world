from pathlib import Path
import sys
src=Path(sys.argv[1]).read_text()
def rep(a,b,n=1):
 global src
 assert src.count(a)==n,(a[:140],src.count(a),n)
 src=src.replace(a,b)
# Explicitly model actual spatial, world-space rain in a small persistent pool.
# Each drop is a representative particle for a cluster of unresolved natural drops;
# terminal velocity depends on realistic diameter. Spawn boundaries fade naturally.
block=r'''
/* RALLY_RAIN_PARTICLES_V115_BEGIN
 * Bounded actual XYZ + velocity droplets. World space (not camera sprites).
 * Terminal fall speed follows diameter-dependent air drag. Falling drops
 * respawn above local ground; lateral boundaries wrap with invisible fades.
 * Existing single precipitation draw, no textures, no per-frame GL resources.
 */
const RallyRainParticlesV115=(()=>{
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 const smooth=(a,b,t)=>{const x=clamp((t-a)/(b-a),0,1);return x*x*(3-2*x);};
 // Diameter in millimetres, Atlas terminal velocity approximation (m/s).
 function terminal(d){return Math.max(.75,9.65-10.3*Math.exp(-.6*d));}
 function pool(cap){
  const data=new Float32Array(cap*8),span=new Float32Array(cap),height=new Float32Array(cap),target=new Float32Array(cap);
  const basePhase=new Float32Array(cap);let seed=0x90ba5ec1,active=0,previous=NaN,ex=0,ey=0,ez=0;
  const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  function init(i,x,y,z,ground,wx,wy){
   const q=i*8,r=rand(),s=span[i]=r<.77?13.5:38,h=height[i]=r<.77?8.5:17;
   const diameter=.65+3.15*Math.pow(rand(),1.9),vt=target[i]=terminal(diameter);
   basePhase[i]=rand();data[q]=x+(rand()-.5)*s;data[q+1]=y+(rand()-.5)*s;
   data[q+2]=Math.max(ground-.25,z-h*.35)+(rand()*h);data[q+3]=diameter;
   data[q+4]=wx;data[q+5]=wy;data[q+6]=-vt;data[q+7]=0;
  }
  function update(count,frame,wx,wy,cut){
   const x=frame.eye[0],y=frame.eye[1],z=frame.eye[2],t=frame.t??0;
   // Exterior uses actual wheel/terrain contact height. Cabin approximates
   // the immediate road from its real chassis transform, never screen Y.
   let ground=frame.vehicle?.ground;
   if(!Number.isFinite(ground))ground=(frame.chassis?.[14]??z)-1.334;
   const dt=t-previous,reset=cut||!Number.isFinite(previous)||dt<-.001||dt>.32||Math.hypot(x-ex,y-ey,z-ez)>45;
   if(reset){seed=0x90ba5ec1;active=0;}
   for(let i=active;i<count;i++)init(i,x,y,z,ground,wx,wy);
   active=count;
   const hdt=reset?0:clamp(dt,0,.12),response=1-Math.exp(-hdt*3.5);
   let impacts=0,wrapped=0,mean=0;
   for(let i=0;i<count;i++){
    const q=i*8,s=span[i],h=height[i],vt=target[i],p=basePhase[i],low=Math.max(ground-.25,z-h*.35),top=low+h;
    // Terminal settling is the result of gravity balanced by quadratic drag.
    // Real rain entering the local field has mostly reached terminal speed.
    const down=-data[q+6],g=9.81*(1-down*Math.abs(down)/(vt*vt));
    data[q+6]=-clamp(down+g*hdt,vt*.60,vt*1.25);
    const gust=.33*Math.sin(t*.91+p*6.283+data[q+2]*.07);
    data[q+4]+=(wx+gust-data[q+4])*response;
    data[q+5]+=(wy+.29*Math.cos(t*.77+p*6.283)-data[q+5])*response;
    data[q]+=data[q+4]*hdt;data[q+1]+=data[q+5]*hdt;data[q+2]+=data[q+6]*hdt;
    // Translating the volume never drags particles along with the car;
    // wrapping happens only outside its faded edge. The wet road hides
    // below-grade drops; the local ground anchor also recycles them.
    const dx=data[q]-x,dy=data[q+1]-y;
    if(Math.abs(dx)>s*.5){data[q]-=Math.floor(dx/s+.5)*s;wrapped++;}
    if(Math.abs(dy)>s*.5){data[q+1]-=Math.floor(dy/s+.5)*s;wrapped++;}
    if(data[q+2]<low){if(data[q+2]<ground+.08)impacts++;data[q+2]+=h*Math.ceil((low-data[q+2])/h);}
    else if(data[q+2]>top)data[q+2]-=h*Math.ceil((data[q+2]-top)/h);
    const relX=data[q]-x,relY=data[q+1]-y,relZ=data[q+2]-z;
    const edge=1-smooth(s*.39,s*.50,Math.max(Math.abs(relX),Math.abs(relY)));
    const floor=smooth(low,low+.52,data[q+2]),ceil=1-smooth(top-.72,top,data[q+2]);
    const near=smooth(.9,1.75,Math.hypot(relX,relY,relZ));
    data[q+7]=edge*floor*ceil*near;
    mean+=-data[q+6];
   }
   previous=t;ex=x;ey=y;ez=z;
   return {data,count,impacts,wrapped,meanTerminal:count?mean/count:0};
  }
  return {update};
 }
 return {pool,terminal};
})();
// RALLY_RAIN_PARTICLES_V115_END
'''
rep('function rallyAirWeatherV80(gl,stage,small){',block+'\nfunction rallyAirWeatherV80(gl,stage,small){')
# New attribute path for rain only: physical cross-section and projected start/end.
rep('uniform vec4 eyeTime,windOffset,airCounts,viewportTime;','uniform vec4 eyeTime,windOffset,airCounts,viewportTime;\n layout(location=0) in vec4 rainPosition;\n layout(location=1) in vec4 rainVelocity;',2)
rep('  float a=seed(id,1u),b=seed(id,2u),c=seed(id,3u),d=seed(id,4u);',r'''  float a=seed(id,1u),b=seed(id,2u),c=seed(id,3u),d=seed(id,4u);
  if(kind==0){
   vec3 pos=rainPosition.xyz,v=rainVelocity.xyz-vec3(windOffset.zw,viewportTime.w);
   // Each quad spans the actual 3D head and trailing position during the
   // effective camera exposure. Perspective/depth differ at either end.
   float shutter=mix(.022,.031,d);
   vec4 head=vp*vec4(pos,1.),tail=vp*vec4(pos-v*shutter,1.);
   vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));
   if(head.w<.16||tail.w<.16||rainVelocity.w<.003){gl_Position=vec4(2.,2.,2.,1.);look=vec4(0.);uv=vec2(0.);return;}
   vec2 from=pixels(head),motion=pixels(tail)-from;
   float travel=length(motion),unit=clamp(viewportTime.y/720.,.65,1.65);
   vec2 axis=travel>.0001?motion/travel:vec2(0.,1.);
   // Camera is translating, but there is no screen-space rotational smear.
   // Keep intense near drops measured in perspective rather than giant lines.
   float cap=viewportTime.y*.077,keep=min(1.,cap/max(.001,travel));
   vec4 end=mix(head,tail,keep),p=mix(head,end,q.y);
   vec2 projected=pixels(p);
   float focal=length(vec3(vp[0].y,vp[1].y,vp[2].y))*viewportTime.y*.5;
   float dia=rainPosition.w*.001,diamPx=dia*focal/max(.20,p.w);
   float halfWidth=max(.55*unit,min(1.28*unit,.5*diamPx+.22*unit));
   vec2 perpendicular=vec2(axis.y,-axis.x);
   // Antialias unresolved diameters by conserving integrated coverage;
   // vary optical brightness naturally with droplet size, sky and headlamp.
   float opacity=rainVelocity.w*mix(.49,.95,c)*clamp(diamPx/(halfWidth*2.)+.44,.40,1.);
   opacity*=mix(.22,.96,airCounts.w)*mix(.72,1.,smoothstep(0.,7.*unit,travel));
   float lamp=rwWxLampV85(pos);
   vec2 dp=projected+perpendicular*(q.x*2.-1.)*halfWidth+axis*(q.y<.5?-1.:1.)*.42*unit;
   gl_Position=vec4(dp*(2./viewportTime.xy)*p.w,p.z,p.w);
   uv=q*2.-1.;look=vec4(0.,opacity*(1.+lamp*1.6),d,airCounts.w+lamp*.88);
   return;
  }''',2)
# Remove legacy branch for rain from generic non-rain path for clarity/compilers.
orig1='''  if(kind==0){
   // Physical shutter trail. Width is subpixel-to-one pixel independent of
   // screen aspect; projected fall length increases naturally near the eye.
   float unit=clamp(viewportTime.y/720.,.72,1.35);
   float lengthPx=clamp(travel,5.0*unit,viewportTime.y*.105);
   float widthPx=max(.62,unit*mix(.53,1.02,d));
   delta=vec2(axis.y,-axis.x)*quad.x*widthPx+axis*(quad.y+.72)*lengthPx*.5;
   opacity=volumeFade*mix(.28,.59,c)*mix(.45,1.,ambient);
  }else'''
# First has else{ and second else if(...); replace leading condition.
rep(orig1+'{','  {',1)
rep(orig1+' if(kind==1){','  if(kind==1){',1)
rep('''   float profile=1.-smoothstep(.08,1.,abs(uv.x));
   float tip=smoothstep(-1.,-.48,uv.y)*(1.-smoothstep(.44,1.,uv.y));
   a=look.y*profile*tip;c=vec3(.68,.76,.84)*(.62+.38*look.w);''','''   float profile=1.-smoothstep(.02,1.,abs(uv.x));
   // Bright refractive head and a smoothly tapered transparent tail.
   float tip=smoothstep(-1.,-.74,uv.y)*(1.-smoothstep(.48,1.,uv.y));
   float streak=mix(1.,.44,smoothstep(-.65,.94,uv.y));
   a=look.y*profile*tip*streak;c=mix(vec3(.60,.67,.72),vec3(.83,.87,.90),look.z)*(.52+.48*min(1.5,look.w));''',2)
# VB created once per renderer, never add texture slot or pass.
rep(''' const wind=new Float64Array(2),prev=new Float32Array(16),prevEye=new Float64Array(2),uniforms={};''',''' const rainCap=small?512:1152,rainPool=RallyRainParticlesV115.pool(rainCap);
 let rainBuffer=null;
 const wind=new Float64Array(2),prev=new Float32Array(16),prevEye=new Float64Array(3),uniforms={};''',2)
rep('''  vao=gl.createVertexArray();ready=true;
 }catch(err){if(program)gl.deleteProgram(program);if(vao)gl.deleteVertexArray(vao);console.warn('Airborne weather renderer unavailable',err);}''','''  vao=gl.createVertexArray();rainBuffer=gl.createBuffer();
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,rainBuffer);
  gl.bufferData(gl.ARRAY_BUFFER,rainCap*8*4,gl.DYNAMIC_DRAW);
  for(let j=0;j<2;j++){gl.enableVertexAttribArray(j);gl.vertexAttribPointer(j,4,gl.FLOAT,false,32,j*16);gl.vertexAttribDivisor(j,1);}
  gl.bindVertexArray(null);ready=true;
 }catch(err){if(program)gl.deleteProgram(program);if(vao)gl.deleteVertexArray(vao);if(rainBuffer)gl.deleteBuffer(rainBuffer);console.warn('Airborne weather renderer unavailable',err);}''',2)
rep('''  let cvx=0,cvy=0;''','''  let cvx=0,cvy=0,cvz=0;''',2)
rep('''  else {cvx=clamp((frame.eye[0]-prevEye[0])/dt,-85,85);cvy=clamp((frame.eye[1]-prevEye[1])/dt,-85,85);}''','''  else {cvx=clamp((frame.eye[0]-prevEye[0])/dt,-85,85);cvy=clamp((frame.eye[1]-prevEye[1])/dt,-85,85);cvz=clamp((frame.eye[2]-prevEye[2])/dt,-22,22);}
  if(nr){
   const drops=rainPool.update(nr,frame,wind[0],wind[1],reset);
   gl.bindBuffer(gl.ARRAY_BUFFER,rainBuffer);gl.bufferSubData(gl.ARRAY_BUFFER,0,drops.data,0,nr*8);
   stats.uploadedBytes+=nr*32;stats.rainMeanFall=drops.meanTerminal;stats.rainLocalImpacts=drops.impacts;
  }else rainPool.update(0,frame,wind[0],wind[1],reset);''',2)
rep('''reset?.030:dt,0);''','''reset?.030:dt,cvz);''',2)
rep('''prevEye[1]=frame.eye[1];last=frame.t;''','''prevEye[1]=frame.eye[1];prevEye[2]=frame.eye[2];last=frame.t;''',2)
# Actual rolling surface event rings in existing road reflection shader:
# one spatially stratified impact, independently timed/jittered, radial expansion
# and damped amplitude rather than endless sine across a regular cell.
rep('''    vec2 dropCell=floor(P.xy*2.4),drop=fract(P.xy*2.4)-.5;
    float phase=poolRand(dot(dropCell,vec2(17.2,47.9)))*6.283185;
    float radius=length(drop),wave=sin(37.*radius-7.1*info.x+phase);
    vec2 waveNormal=drop/max(.08,radius)*wave*(1.-smoothstep(.34,.70,radius));
    ripple=mix(ripple,.027*waveNormal,.94*puddle);''','''    vec2 rainGrid=P.xy*3.1,dropCell=floor(rainGrid);
    float salt=dot(dropCell,vec2(17.2,47.9)),phase=poolRand(salt);
    float age=fract(info.x*(1.25+.8*phase)+phase);
    float cycle=floor(info.x*(1.25+.8*phase)+phase);
    vec2 origin=.24+.52*vec2(poolRand(salt+11.9+cycle*.927),poolRand(salt+47.2+cycle*.927));
    vec2 drop=(fract(rainGrid)-origin)/3.1;
    float radius=length(drop),front=age*.144,band=(radius-front)*94.;
    float attenuation=(1.-age)*(1.-smoothstep(.008,.055,footprintM));
    float pulse=sin(band)*exp(-.19*band*band)*attenuation;
    vec2 waveNormal=drop/max(.001,radius)*pulse;
    ripple+=.044*waveNormal*puddle;''')
# Open World road ring uses actual rainfall not residual wetness; existing sampled
# grit values are reused for jitter (no extra fetch). Wheel-based wakes unchanged.
rep(''' vec2 perturb=slope*mix(.17,.026,water)+ripples*.042*worldWeather.y+rwWetWakeV102(P,depth,foot);''',''' vec2 perturb=slope*mix(.17,.026,water)+ripples*.025*worldWeather.y+rwWetWakeV102(P,depth,foot);
 if(worldWeather.y>.01&&depth>.035&&dist<48.){
  vec2 grid=point*3.1,cell=floor(grid);
  float h=fract(sin(dot(cell,vec2(17.2,47.9)))*43758.5453),tau=worldSky.w*(1.25+.8*h)+h;
  float age=fract(tau),cycle=floor(tau),seed=dot(cell,vec2(113.71,31.97))+cycle*.927;
  vec2 origin=.24+.52*fract(sin(seed+vec2(11.9,47.2))*43758.5453);
  vec2 r=(fract(grid)-origin)/3.1;float radius=length(r),band=(radius-age*.144)*94.;
  float atten=(1.-age)*(1.-smoothstep(.008,.055,foot));
  perturb+=r/max(.001,radius)*(sin(band)*exp(-.19*band*band))*atten*.064*worldWeather.y*depth;
 }''')

# Longer connected rivulets on the actual baked material shell: more mobile
# capillary heads cross a centimetre before a trail is retained (was 14mm).
# The same fixed 820-head/1280-mark pool, 24Hz solver and one existing atlas.
rep('Math.min(.36,.11*Math.pow(m/20,.28)*Math.max(0,tan-.29*pin))','Math.min(.45,.137*Math.pow(m/20,.28)*Math.max(0,tan-.29*pin))')
rep('sqr(mx)+sqr(my)>.00020','sqr(mx)+sqr(my)>.00011')
rep('approxR(m)*(.34+.11*s.stick[i])','approxR(m)*(.38+.13*s.stick[i])')
rep('dt*(rain>.10?.43:.71)','dt*(rain>.10?.34:.71)')
# Motion is relative to ambient wind and includes measured body loading; the
# interior existing windscreen solver continues to consume true wiper contact.
rep('It.glassMotion={forward:this.vel,side:this.side,yawRate:this.slip,roll:this.roll,steer:this.steer,motor:glassMotorV85};',"""const wind=this.c.weather?.wind,storm=this.c.weather?.extreme?.wind,wx=(wind?.[0]||0)+(storm?.[0]||0),wy=(wind?.[1]||0)+(storm?.[1]||0),m=It.chassis;
 It.glassMotion={forward:this.vel-(m[4]*wx+m[5]*wy),side:this.side-(m[0]*wx+m[1]*wy),yawRate:this.slip,roll:this.roll,steer:this.steer,motor:glassMotorV85,accel:Y(-this.pitch/.0028,-15,15)};""")
rep('dy=slide*((side?.015:.403)*ff-.062-drag*.205);','dy=slide*((side?.015:.403)*ff-.062-drag*.205+(side?0:.0038*wn(motion?.accel||0,-15,15)));')
rep('((m.side?.015:.403)*c-.062-y*.205+.012*St(m.age*4+m.key*25))-m.dy)', '((m.side?.015:.403)*c-.062-y*.205+.012*St(m.age*4+m.key*25)+(m.side?0:.0038*wn(motion?.accel||0,-15,15)))-m.dy)')
# Pinned fine beads remain at rest but recede in high-flow areas, making
# elongated water paths and the wet clearcoat dominate instead of stippling.
rep('mpx,exist*(1.-wake*.93));','mpx,exist*(1.-wake*.93)*(1.-.35*smoothstep(.065,.17,bodyWaterFlow.w)));')
rep('clamp(.68*run*aux.z+.62*mic.z+.83*cap.z,0.,1.)','clamp(.95*run*aux.z+.52*mic.z+.83*cap.z,0.,1.)')
Path(sys.argv[2]).write_text(src)
