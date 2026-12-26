/* RALLY_EXTREME_SHARED_VOLUME_V81 - controlled World-only volume renderer.
 * One bounded ray integration at reduced resolution, one depth-aware RGB
 * blend. Never alters geometry, scene depth, semantic alpha or dry output. */
const RallyExtremeSharedV81=(()=>{
 const vs=`#version 300 es
 precision highp float;out vec2 uv;
 void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,0.,1.);}`;
 const header=`#version 300 es
 precision highp float;precision highp sampler2D;
 in vec2 uv;out vec4 pixel;
 uniform sampler2D sceneDepth;
 uniform mat4 stormInverse;
 uniform vec4 stormEye,stormLight,stormAmbient,stormKey;
 uniform float stormTime;
 uniform vec4 rwTorMin,rwTorMax,rwTor0,rwTor1,rwTor2,rwTor3,rwTor4,rwTor5;
 uniform vec4 rwHabMin,rwHabMax,rwHab0,rwHab1,rwHab2,rwHab3,rwHab4,rwHab5;
 uniform int stormActive,stormStepCap,stormHDR;
 vec3 rayDirection(vec2 st){vec4 f=stormInverse*vec4(st*2.-1.,1.,1.);return normalize(f.xyz-stormEye.xyz*f.w);}
 float sceneLimit(vec2 st,vec3 rd){
  float z=texture(sceneDepth,st).r;if(z>=.9999998)return 15000.;
  vec4 h=stormInverse*vec4(st*2.-1.,z*2.-1.,1.);
  return clamp(dot(h.xyz-stormEye.xyz*h.w,rd)/max(h.w,1e-8),0.,15000.);
 }
 vec2 stormSlab(float o,float d,float a,float b){
  if(abs(d)<1.e-7)return o<a||o>b?vec2(1.,-1.):vec2(-200000.,200000.);
  vec2 q=(vec2(a,b)-o)/d;return vec2(min(q.x,q.y),max(q.x,q.y));
 }
 vec2 rangeBox(vec3 rd,vec3 lo,vec3 hi,float limit){
  vec3 o=stormEye.xyz;vec2 a=stormSlab(o.x,rd.x,lo.x,hi.x),b=stormSlab(o.y,rd.y,lo.y,hi.y),c=stormSlab(o.z,rd.z,lo.z,hi.z);
  return vec2(max(0.,max(a.x,max(b.x,c.x))),min(limit,min(a.y,min(b.y,c.y))));
 }
 float phaseHG(float mu,float g){float a=1.+g*g-2.*g*mu;return clamp((1.-g*g)/max(.07,a*sqrt(max(a,.01))),.23,3.40);}
 `;
 const march=`
 // Both source fields are extinction/metre and local optical key visibility.
 // Use actual weather-light irradiance, bounded single-scatter, early
 // termination. No extra shadow march or per-material storm invocation.
 void accumulate(vec2 r,int which,int steps,vec3 rd,inout vec3 L,inout float T){
  if(r.y<=r.x||T<.018||steps<1)return;float st=(r.y-r.x)/float(steps);
  vec4 scatter=which==1?rwTor5:rwHab5;float phase=phaseHG(dot(rd,stormLight.xyz),scatter.w);
  for(int i=0;i<24;i++){
   if(i>=steps||T<.018)break;
   vec3 p=stormEye.xyz+rd*(r.x+(float(i)+.5)*st);
   vec2 field=which==1?rwV81TornadoField(p):rwV81HaboobField(p);
   float sigma=clamp(field.x,0.,1.);
   if(sigma<=.000001)continue;
   float a=1.-exp(-sigma*st);
   vec3 lit=scatter.rgb*(stormAmbient.rgb*(.69+.31*field.y)+stormKey.rgb*field.y*(.40+.58*phase));
   if(which==1){
    // Optically thick water vapour below the storm deck receives much
    // less direct illumination than the open sky. Neutral-gray edge
    // scattering and a shaded density core, never a glowing white cone.
    // Preserve actual current weather illuminant hue and night dimming.
    vec3 incident=stormAmbient.rgb+stormKey.rgb*.24;
    float energy=dot(incident,vec3(.2126,.7152,.0722));
    vec3 hue=clamp(incident/max(.035,energy),vec3(.65),vec3(1.38));
    float keyT=clamp(field.y,0.,1.);
    float diffuse=(.095+.32*keyT*keyT)*clamp(energy/.82,.025,1.);
    diffuse*=mix(.90,1.10,clamp(phase/3.4,0.,1.));
    lit=scatter.rgb*diffuse*mix(vec3(1.),hue,.43);
   }
   L+=T*a*clamp(lit,vec3(.003),vec3(1.));T*=1.-a;
  }
 }
 // Split the wide attached cloud deck from the thin lower core. The
 // cloud's larger footprint cannot steal all the lower funnel samples.
 // Intervals share the same total hard step budget, no second draw/pass.
 void accumulateTornado(float depth,int steps,vec3 rd,inout vec3 L,inout float T){
  float span=rwTor1.x*3.25+length(rwTor1.zw)+length(rwTor2.xy)+16.;
  float splitZ=rwTor0.z+.80*rwTor0.w;
  vec2 a=rangeBox(rd,vec3(rwTor0.xy-span,rwTorMin.z),vec3(rwTor0.xy+span,splitZ),depth);
  vec2 b=rangeBox(rd,vec3(rwTorMin.xy,splitZ),rwTorMax.xyz,depth);
  bool lower=a.y>a.x,upper=b.y>b.x;
  if(lower&&upper){int n=max(1,int(float(steps)*.64));if(a.x<=b.x){accumulate(a,1,n,rd,L,T);accumulate(b,1,steps-n,rd,L,T);}else{accumulate(b,1,steps-n,rd,L,T);accumulate(a,1,n,rd,L,T);}}
  else if(lower)accumulate(a,1,steps,rd,L,T);else if(upper)accumulate(b,1,steps,rd,L,T);
 }
 void main(){
  vec3 rd=rayDirection(uv);float depth=sceneLimit(uv,rd);
  vec2 a=vec2(1.,0.),b=vec2(1.,0.);
  if((stormActive&1)!=0)a=rangeBox(rd,rwTorMin.xyz,rwTorMax.xyz,depth);
  if((stormActive&2)!=0)b=rangeBox(rd,rwHabMin.xyz,rwHabMax.xyz,depth);
  bool ta=a.y>a.x,hb=b.y>b.x;vec3 L=vec3(0.);float T=1.;
  if(ta&&hb){int n=stormStepCap/2;if(a.x<=b.x){accumulateTornado(depth,n,rd,L,T);accumulate(b,2,stormStepCap-n,rd,L,T);}else{accumulate(b,2,n,rd,L,T);accumulateTornado(depth,stormStepCap-n,rd,L,T);}}
  else if(ta)accumulateTornado(depth,stormStepCap,rd,L,T);else if(hb)accumulate(b,2,stormStepCap,rd,L,T);
  float opacity=1.-T;if(stormHDR==0&&opacity>.00001)L=pow(clamp(L/opacity,vec3(0.),vec3(1.)),vec3(1./2.2))*opacity;
  pixel=vec4(L,opacity);
 }
 `;
 const comp=`#version 300 es
 precision highp float;precision highp sampler2D;in vec2 uv;out vec4 pixel;
 uniform sampler2D sceneDepth,stormVolume;
 float sameDepth(float a,float b){return 1.-smoothstep(.055,.25,abs(a-b)/max(.000002,max(1.-a,1.-b)));}
 void main(){
  ivec2 sz=textureSize(stormVolume,0);vec2 at=uv*vec2(sz)-.5;
  ivec2 base=ivec2(floor(at));vec2 f=fract(at);
  float z=texture(sceneDepth,uv).r,total=0.;vec4 color=vec4(0.);
  for(int j=0;j<4;j++){ivec2 o=ivec2(j&1,j>>1),p=clamp(base+o,ivec2(0),sz-1);vec2 center=(vec2(p)+.5)/vec2(sz);
   float w=(o.x==0?1.-f.x:f.x)*(o.y==0?1.-f.y:f.y)*sameDepth(z,texture(sceneDepth,center).r);
   color+=texelFetch(stormVolume,p,0)*w;total+=w;}
  pixel=total>.001?color/total:vec4(0.);
 }`;
 // Reflect the actual dust-lit atmosphere in pre-existing low-resolution
 // cube face and mirror captures. Main camera remains one depth-aware
 // volume render: no material-side marches, no paint tint, no extra capture.
 // Analytic slab length, one smooth optical mean, V80 mineral radiance.
 // The body material receives its original physically based probe sample.
 function probeShade(src){
  const anchor='pixel=vec4(colour,1.);';
  if(!src.includes(anchor)||!src.includes('uniform int skyCapture;'))throw Error('Extreme sky capture anchors changed');
  const fn=`
 uniform vec4 rwHaboob,rwSevere,rwSevereBounds;
 vec2 rwV81ProbeSlab(float a,float b,float lo,float hi){
  if(abs(b)<1.e-6)return a<lo||a>hi?vec2(1.,-1.):vec2(-1.e5,1.e5);
  vec2 q=(vec2(lo,hi)-a)/b;return vec2(min(q.x,q.y),max(q.x,q.y));
 }
 vec3 rwV81ProbeDust(vec3 col,vec3 o,vec3 rd){
  if(skyCapture==0||rwHaboob.w<=.001)return col;
  vec2 n=rwHaboob.yz;
  vec2 x=rwV81ProbeSlab(dot(o.xy,n)-rwHaboob.x,dot(rd.xy,n),-4200.,880.);
  vec2 y=rwV81ProbeSlab(o.y,rd.y,rwSevereBounds.x,rwSevereBounds.w);
  vec2 z=rwV81ProbeSlab(o.z,rd.z,rwSevere.y-200.,rwSevere.y+650.);
  float lo=max(0.,max(x.x,max(y.x,z.x))),hi=min(35000.,min(x.y,min(y.y,z.y)));
  if(hi<=lo)return col;
  // The mean optical column uses the original V80 envelope. Single
  // evaluation is smooth and cheap even on six-face refresh frames.
  vec3 p=o+rd*(.5*(lo+hi));float q=dot(p.xy,n)-rwHaboob.x;
  float envelope=smoothstep(-4200.,-1250.,q)*(1.-smoothstep(120.,880.,q))*smoothstep(rwSevereBounds.x,rwSevereBounds.y,p.y);
  float density=envelope*(1.-smoothstep(130.,418.,p.z-rwSevere.y))*rwHaboob.w*.675;
  float opacity=1.-exp(-density*(hi-lo)*.0035);
  return mix(col,vec3(.62,.43,.23)*mix(.20,.95,rwSevere.z),opacity);
 }`;
  return src.replace('void main(){',fn+'\nvoid main(){').replace(anchor,'pixel=vec4(rwV81ProbeDust(colour,eye.xyz,r),1.);');
 }
 function create(gl,world,small,hdr,depthUnit,volumeUnit){
  const tor=globalThis.RallyExtremeTornadoV81,hab=globalThis.RallyExtremeHaboobV81;
  if(!tor?.glsl||!hab?.glsl||typeof tor.fill!=='function'||typeof hab.fill!=='function'||depthUnit<0||volumeUnit<0||depthUnit===volumeUnit)return null;
  const stats={enabled:true,frames:0,volumeDraws:0,compositeDraws:0,lastDraws:0,activeMask:0,culledMask:0,width:0,height:0,volumePixels:0,estimatedStepBudget:0,maxSteps:0,allocationBytes:0,allocationCount:0,cpuMs:0,failures:0,particleDraws:0,particleStats:null};
  const t=new Float32Array(32),h=new Float32Array(32),inverse=new O(),aRect=new Float64Array(4),bRect=new Float64Array(4),rect=new Float64Array(4);
  let vProg=null,cProg=null,vao=null,texture=null,vFbo=null,cFbo=null,vw=0,vh=0,cTarget=null,cW=0,cH=0,failed=false,torParticles=null,habParticles=null;
  const torNames=['rwTorMin','rwTorMax','rwTor0','rwTor1','rwTor2','rwTor3','rwTor4','rwTor5'],habNames=['rwHabMin','rwHabMax','rwHab0','rwHab1','rwHab2','rwHab3','rwHab4','rwHab5'];
  function shader(k,src){const a=gl.createShader(k);if(!a)throw Error('storm shader allocation');gl.shaderSource(a,src);gl.compileShader(a);if(!gl.getShaderParameter(a,gl.COMPILE_STATUS)){const err=gl.getShaderInfoLog(a);gl.deleteShader(a);throw Error(err);}return a;}
  function program(frag,names){let a=null,b=null,p=null;try{a=shader(gl.VERTEX_SHADER,vs);b=shader(gl.FRAGMENT_SHADER,frag);p=gl.createProgram();if(!p)throw Error('storm program allocation');gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const u=Object.create(null);for(const n of names)u[n]=gl.getUniformLocation(p,n);return {p,u};}catch(err){if(p)gl.deleteProgram(p);throw err;}finally{if(a)gl.deleteShader(a);if(b)gl.deleteShader(b);}}
  try{
   vProg=program(header+tor.glsl+hab.glsl+march,['sceneDepth','stormInverse','stormEye','stormLight','stormAmbient','stormKey','stormTime','stormActive','stormStepCap','stormHDR',...torNames,...habNames]);
   cProg=program(comp,['sceneDepth','stormVolume']);
   vao=gl.createVertexArray();if(!vao)throw Error('storm VAO allocation');
   gl.useProgram(vProg.p);gl.uniform1i(vProg.u.sceneDepth,depthUnit);gl.uniform1i(vProg.u.stormHDR,hdr?1:0);
   gl.useProgram(cProg.p);gl.uniform1i(cProg.u.sceneDepth,depthUnit);gl.uniform1i(cProg.u.stormVolume,volumeUnit);
   torParticles=tor.createParticles?.(gl,world)||null;habParticles=hab.createParticles?.(gl,world)||null;
  }catch(err){if(vProg)gl.deleteProgram(vProg.p);if(cProg)gl.deleteProgram(cProg.p);if(vao)gl.deleteVertexArray(vao);console.warn('Extreme V81 volume unavailable; original storms retained:',err?.message||err);return null;}
  function project(m,v,out){
   let left=0,right=0,below=0,above=0,back=0,loX=1,loY=1,hiX=-1,hiY=-1;
   for(let i=0;i<8;i++){
    const x=v[(i&1)?4:0],y=v[(i&2)?5:1],z=v[(i&4)?6:2],px=m[0]*x+m[4]*y+m[8]*z+m[12],py=m[1]*x+m[5]*y+m[9]*z+m[13],w=m[3]*x+m[7]*y+m[11]*z+m[15];
    if(px< -w)left++;if(px>w)right++;if(py< -w)below++;if(py>w)above++;if(w<=.03){back++;continue;}loX=Math.min(loX,px/w);hiX=Math.max(hiX,px/w);loY=Math.min(loY,py/w);hiY=Math.max(hiY,py/w);
   }
   if(back===8||left===8||right===8||above===8||below===8)return false;
   if(back){out[0]=out[1]=0;out[2]=out[3]=1;return true;}
   out[0]=Math.max(0,(loX+1)*.5);out[1]=Math.max(0,(loY+1)*.5);out[2]=Math.min(1,(hiX+1)*.5);out[3]=Math.min(1,(hiY+1)*.5);
   return out[2]>out[0]&&out[3]>out[1];
  }
  function allocate(w,h){
   if(w===vw&&h===vh&&texture)return;
   if(!texture){texture=gl.createTexture();vFbo=gl.createFramebuffer();cFbo=gl.createFramebuffer();if(!texture||!vFbo||!cFbo)throw Error('storm buffer allocation');}
   gl.activeTexture(gl.TEXTURE0+volumeUnit);gl.bindTexture(gl.TEXTURE_2D,texture);
   for(const pair of [[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,pair[0],pair[1]);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
   gl.bindFramebuffer(gl.FRAMEBUFFER,vFbo);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,texture,0);
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('storm volume FBO incomplete');
   vw=w;vh=h;stats.width=w;stats.height=h;stats.allocationBytes=4*w*h;stats.allocationCount++;
  }
  function send(u,names,data){for(let i=0;i<8;i++){const j=i*4;if(u[names[i]]!=null)gl.uniform4f(u[names[i]],data[j],data[j+1],data[j+2],data[j+3]);}}
  function selection(frame){
   let mask=0,culled=0;t[3]=h[3]=0;
   if(tor.fill(frame,world,t)&&t[3]>.001){if(project(frame.world,t,aRect))mask|=1;else culled|=1;}
   if(hab.fill(frame,world,h)&&h[3]>.001){if(project(frame.world,h,bRect))mask|=2;else culled|=2;}
   stats.activeMask=mask;stats.culledMask=culled;
   if(mask===1)rect.set(aRect);else if(mask===2)rect.set(bRect);else if(mask===3){rect[0]=Math.min(aRect[0],bRect[0]);rect[1]=Math.min(aRect[1],bRect[1]);rect[2]=Math.max(aRect[2],bRect[2]);rect[3]=Math.max(aRect[3],bRect[3]);}
   return mask;
  }
  function restore(target,previousTexture){
   gl.disable(gl.SCISSOR_TEST);gl.colorMask(true,true,true,true);gl.disable(gl.BLEND);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);
   gl.bindFramebuffer(gl.FRAMEBUFFER,target.sceneFramebuffer);gl.viewport(0,0,target.sceneWidth,target.sceneHeight);
   gl.activeTexture(gl.TEXTURE0+volumeUnit);gl.bindTexture(gl.TEXTURE_2D,previousTexture);target.bindOpticsDepth();
  }
  function draw(frame,target,previousTexture,cut){
   stats.frames++;stats.lastDraws=0;stats.particleDraws=0;stats.volumePixels=0;stats.estimatedStepBudget=0;stats.cpuMs=0;
   if(failed||!frame.weather?.extreme?.active||!frame.world||!frame.eye||!target?.sceneDepth){stats.activeMask=0;stats.culledMask=0;return false;}
   const start=performance.now(),mask=selection(frame),w=frame.weather;if(!mask)return false;
   const W=target.sceneWidth,H=target.sceneHeight;if(!(W>0&&H>0))return false;
   // Actual scene resolution unchanged. Hard volume cap ~130K integrated,
   // ~230K desktop. At most 20/24 tornado or 14/20 haboob samples, combined interval cap.
   const ratio=Math.min(small?.333:.50,(small?480:640)/W,(small?270:360)/H),Vw=Math.max(1,Math.round(W*ratio)),Vh=Math.max(1,Math.round(H*ratio)),stepCap=mask===1?(small?20:24):(small?14:20);
   const x0=Math.max(0,Math.floor(rect[0]*Vw)-3),y0=Math.max(0,Math.floor(rect[1]*Vh)-3),x1=Math.min(Vw,Math.ceil(rect[2]*Vw)+3),y1=Math.min(Vh,Math.ceil(rect[3]*Vh)+3);
   if(x1<=x0||y1<=y0)return false;stats.maxSteps=stepCap;stats.volumePixels=(x1-x0)*(y1-y0);stats.estimatedStepBudget=stats.volumePixels*stepCap;
   target.resolveScene();target.bindOpticsDepth();
   try{
    allocate(Vw,Vh);gl.bindFramebuffer(gl.FRAMEBUFFER,vFbo);gl.viewport(0,0,Vw,Vh);gl.disable(gl.SCISSOR_TEST);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.depthMask(false);gl.colorMask(true,true,true,true);
    gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.SCISSOR_TEST);gl.scissor(x0,y0,x1-x0,y1-y0);gl.useProgram(vProg.p);gl.bindVertexArray(vao);
    const u=vProg.u;inverse.fromArray(frame.world).invert();gl.uniformMatrix4fv(u.stormInverse,false,inverse.elements);
    gl.uniform4f(u.stormEye,frame.eye[0],frame.eye[1],frame.eye[2],1);
    const ld=w.lightDir||w.sun,am=w.ambient,k=w.key;gl.uniform4f(u.stormLight,ld[0],ld[1],ld[2],w.daylight||0);gl.uniform4f(u.stormAmbient,am[0],am[1],am[2],1);gl.uniform4f(u.stormKey,k[0],k[1],k[2],1);
    gl.uniform1f(u.stormTime,(w.elapsed??frame.t??0)%10800);gl.uniform1i(u.stormStepCap,stepCap);gl.uniform1i(u.stormActive,mask);if(mask&1)send(u,torNames,t);if(mask&2)send(u,habNames,h);
    gl.drawArrays(gl.TRIANGLES,0,3);stats.volumeDraws++;stats.lastDraws++;
    // Composite into color-only FBO while reading original depth: avoids
    // attached sampler feedback. Original scene texture is only a blend
    // destination; semantic alpha untouched for chase motion filtering.
    gl.bindFramebuffer(gl.FRAMEBUFFER,cFbo);
    if(cTarget!==target.sceneColor||cW!==W||cH!==H){gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,target.sceneColor,0);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('storm composite FBO incomplete');cTarget=target.sceneColor;cW=W;cH=H;}
    gl.viewport(0,0,W,H);const xx=Math.max(0,Math.floor(x0*W/Vw)-2),yy=Math.max(0,Math.floor(y0*H/Vh)-2),xr=Math.min(W,Math.ceil(x1*W/Vw)+2),yr=Math.min(H,Math.ceil(y1*H/Vh)+2);
    gl.scissor(xx,yy,xr-xx,yr-yy);gl.colorMask(true,true,true,false);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(cProg.p);gl.activeTexture(gl.TEXTURE0+volumeUnit);gl.bindTexture(gl.TEXTURE_2D,texture);gl.drawArrays(gl.TRIANGLES,0,3);stats.compositeDraws++;stats.lastDraws++;
   }catch(err){stats.failures++;failed=true;console.warn('Extreme V81 volume paused after render error:',err?.message||err);}finally{restore(target,previousTexture);}
   // Optional near debris shader reads the same actual world inverse,
   // including cockpit outside camera; no use of local cockpit matrix.
   if(!failed&&(torParticles||habParticles)){
    const original=frame.inv;frame.inv=inverse.elements;
    try{if((mask&1)&&torParticles){const before=torParticles.stats?.draws||0;torParticles.draw(frame,cut,W,H);stats.particleDraws+=(torParticles.stats?.draws||0)-before;}if((mask&2)&&habParticles){const before=habParticles.stats?.draws||0;habParticles.draw(frame,cut,W,H);stats.particleDraws+=(habParticles.stats?.draws||0)-before;}}
    finally{frame.inv=original;}
    stats.particleStats={tornado:torParticles?.stats||null,haboob:habParticles?.stats||null};
   }
   stats.cpuMs=performance.now()-start;return !failed;
  }
  return {draw,stats};
 }
 return {create,probeShade};
})();
