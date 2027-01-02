#!/usr/bin/env python3
"""Rally World V143: third close sun cascade in unused V124 atlas quadrant,
and 8-directed world-hemisphere depth AO with edge-aware half-resolution
upsampling. Isolated exact-anchor patch; no extra sampler or geometry assets.
AO and CSM retain existing opt-in and hardware/profile fallback."""
import sys,hashlib
from pathlib import Path

def patch(s,csm=True,ao=True):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n != 1:raise ValueError(f'Expected one anchor, got {n}: {a[:100]}')
  s=s.replace(a,b,1)
 if csm:
  rep('let shadowGenerationV85=0,center=null,lastSun=null,farCenter=null,farSun=null,nearBasis=[x,y,z],farBasis=[x,y,z],farGenerationV124=0;',
      '''let shadowGenerationV85=0,center=null,lastSun=null,farCenter=null,farSun=null,nearBasis=[x,y,z],farBasis=[x,y,z],farGenerationV124=0;
 // RW_CSM_CLOSE_V143: use the otherwise vacant top-right V124 atlas quadrant.
 // Mid and far casters/resolution/cache behavior are untouched.
 let closeCenter=null,closeSun=null,closeBasis=[x,y,z],closeGenerationV143=0;
 const closeMatrix=new Float32Array(16),closeTransformV143=new Float32Array(16),closeExt=[20,20,156];
 closeMatrix[15]=1;closeTransformV143[0]=closeTransformV143[5]=closeTransformV143[10]=closeTransformV143[15]=1;''')
  rep('  if(!nearDue&&!farDue)return;',
      '''  const closeDue=cascade&&(!closeCenter||(dir&&(!closeSun||dot(dir,closeSun)<.99998629))||
   Math.hypot(eye[0]-closeCenter[0],eye[1]-closeCenter[1],eye[2]-closeCenter[2])>=6.);
  if(!nearDue&&!farDue&&!closeDue)return;''')
  rep('  if(cascade)RallyShadowCascadeV124.mapping(cascadeTransform,matrix,farMatrix,nearBasis,farBasis,nearExt,farExt);',
      '''  if(closeDue){
   closeBasis=basis(dir);closeSun=dir?Array.from(dir):null;closeCenter=eye.slice(0,3);
   project(closeMatrix,closeBasis,closeCenter,closeExt,farSize);
   renderCascade(frame,closeMatrix,farSize,size,132,farSize);closeGenerationV143++;
  }
  if(cascade){
   RallyShadowCascadeV124.mapping(cascadeTransform,matrix,farMatrix,nearBasis,farBasis,nearExt,farExt);
   RallyShadowCascadeV124.mapping(closeTransformV143,matrix,closeMatrix,nearBasis,closeBasis,nearExt,closeExt);
  }''')
  rep('function renderCascade(frame,projection,res,offset,extent){\n  const eye=frame.eye;\n  gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.viewport(0,offset,res,res);\n  if(cascade){gl.enable(gl.SCISSOR_TEST);gl.scissor(0,offset,res,res);}',
      '''function renderCascade(frame,projection,res,offset,extent,offsetX=0){
  const eye=frame.eye;
  gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.viewport(offsetX,offset,res,res);
  if(cascade){gl.enable(gl.SCISSOR_TEST);gl.scissor(offsetX,offset,res,res);}''')
  rep('get farGenerationV124(){return farGenerationV124;},get cascadeV124(){return cascade;}','get farGenerationV124(){return farGenerationV124;},get closeGenerationV143(){return closeGenerationV143;},get cascadeV124(){return cascade;}')
  rep('if(u.rwCSMTransform)gl.uniformMatrix4fv(u.rwCSMTransform,false,cascadeTransform);}',
      'if(u.rwCSMTransform)gl.uniformMatrix4fv(u.rwCSMTransform,false,cascadeTransform);if(u.rwCSMCloseTransformV143)gl.uniformMatrix4fv(u.rwCSMCloseTransformV143,false,closeTransformV143);}')
  rep('uniform highp mat4 rwCSMTransform;\nuniform highp vec4 rwCSMParams;',
      '''uniform highp mat4 rwCSMTransform,rwCSMCloseTransformV143;
uniform highp vec4 rwCSMParams;''')
  rep('float rwSunEdgeV124(vec3 q){',
      '''vec3 rwCloseCoordV143(vec3 q){return (rwCSMCloseTransformV143*vec4(q*2.-1.,1.)).xyz*.5+.5;}
float rwCloseBlendV143(vec3 cq){return smoothstep(.390,.484,rwNearEdgeV124(cq));}
float rwCloseKernelV143(vec3 q){
 if(rwCSMParams.x<.5)return 1.;
 // Close texels are 40/1024m vs mid 144/2048m. Maintain the same
 // nominal PCF footprint in units of local texels, blend at the seam.
 return mix(.5555556,1.,rwCloseBlendV143(rwCloseCoordV143(q)));
}
float rwSunEdgeV124(vec3 q){''')
  rep('float rwSunTapV124(vec3 q){\n if(rwCSMParams.x<.5)return texture(sunDepth,q);\n float e=rwNearEdgeV124(q),blend=smoothstep(.405,.486,e);',
      '''float rwSunTapV124(vec3 q){
 if(rwCSMParams.x<.5)return texture(sunDepth,q);
 vec3 cq=rwCloseCoordV143(q);float closeBlend=rwCloseBlendV143(cq),closeVis=1.;
 if(closeBlend<.999){
  // Texel-centre clamp prevents cross-tile hardware bilinear comparisons.
  float pixel=.5/(float(textureSize(sunDepth,0).x)*rwCSMParams.z);
  vec2 at=clamp(cq.xy,vec2(pixel),vec2(1.-pixel))*vec2(rwCSMParams.z,rwCSMParams.w)+vec2(rwCSMParams.z,rwCSMParams.y);
  closeVis=texture(sunDepth,vec3(at,cq.z));
  if(closeBlend<.001)return closeVis;
 }
 float e=rwNearEdgeV124(q),blend=smoothstep(.405,.486,e);''')
  rep(' return mix(near,far,blend);\n}\n\x60;\n function shade(src)', ' return mix(closeVis,mix(near,far,blend),closeBlend);\n}\n\x60;\n function shade(src)')
  rep(".replace(/textureSize\\(sunDepth,0\\)/g,'rwSunSizeV124()')",
      """.replace(/textureSize\\(sunDepth,0\\)/g,'rwSunSizeV124()')
         .replace('vec2 off=vec2(width)/vec2(rwSunSizeV124());','vec2 off=vec2(width*rwCloseKernelV143(q))/vec2(rwSunSizeV124());')
         .replace('vec2 t=vec2(width)/vec2(rwSunSizeV124());','vec2 t=vec2(width*rwCloseKernelV143(q))/vec2(rwSunSizeV124());')""")
 if ao:
  rep('uniform sampler2D rwHalfVisual;uniform sampler2D rwHistoryVisual;',
      '''uniform sampler2D rwHalfVisual;uniform sampler2D rwHistoryVisual;uniform float rwAOUpV143;
float rwDecodeAODepthV143(vec2 rg){return exp2((rg.x*255.*256.+rg.y*255.)/65535.*12.01)-1.;}
float rwAOResolveV143(vec2 uv){
 // Full-res depth matches the half target's packed centre depth. Do not
 // blur foreground foliage, car silhouettes or road contacts into sky.
 float dz=.086/(1.-texture(sceneDepth,uv).r*(1.-.086/4096.));
 if(dz>38.)return 0.;
 ivec2 dims=textureSize(rwHalfVisual,0);vec2 p=uv*vec2(dims)-.5;
 ivec2 cell=ivec2(floor(p));vec2 f=fract(p);float sum=0.,weights=0.;
 for(int j=0;j<4;j++){
  ivec2 o=ivec2(j&1,j>>1);vec4 v=texelFetch(rwHalfVisual,clamp(cell+o,ivec2(0),dims-1),0);
  float z=rwDecodeAODepthV143(v.rg);
  vec2 w=mix(1.-f,f,vec2(o));float weight=w.x*w.y*(1.-smoothstep(max(.07,dz*.014),max(.19,dz*.035),abs(z-dz)));
  sum+=v.a*weight;weights+=weight;
 }
 return weights>.0001?sum/weights:0.;
}''')
  rep(' if(rwVisualA.x>.5){vec4 fx=texture(rwHalfVisual,uv);c*=1.-.31*fx.a;c+=fx.rgb;}',
      ' if(rwVisualA.x>.5){if(rwAOUpV143>.5)c*=1.-.31*rwAOResolveV143(uv);else{vec4 fx=texture(rwHalfVisual,uv);c*=1.-.31*fx.a;c+=fx.rgb;}}')
  a=s.index(' float depth=dep(uv),z=linearD(depth);if(z>120.){pixel=vec4(0.);return;}\n vec2 ts=1./vec2(textureSize(sceneDepth,0));float ao=0.;')
  b=s.index(' vec3 reflection=vec3(0.);',a)
  old=s[a:b]
  new=''' float depth=dep(uv),z=linearD(depth);
 bool aoOnly=rwParams.x>.5&&rwParams.y<.5;
 float enc=round(clamp(log2(1.+z)/12.01,0.,1.)*65535.);
 vec2 aoDepthPackV143=vec2(floor(enc/256.),mod(enc,256.))/255.;
 if(z>120.){pixel=aoOnly?vec4(aoDepthPackV143,0.,0.):vec4(0.);return;}
 vec2 ts=1./vec2(textureSize(sceneDepth,0));float ao=0.;
 // RW_AO_HEMISPHERE_V143. Eight fixed directions, physically limited
 // world-space radius, surface hemisphere reconstructed from closest
 // same-surface neighbours. No noise or temporal accumulation required.
 if(rwParams.x>.5&&z<38.&&texture(frameTex,uv).a>.90){
  vec3 p=pos(uv,depth);
  vec2 sx=vec2(ts.x,0.),sy=vec2(0.,ts.y);
  float dl=dep(uv-sx),dr=dep(uv+sx),db=dep(uv-sy),dt=dep(uv+sy);
  vec3 dx=abs(linearD(dr)-z)<abs(linearD(dl)-z)?pos(uv+sx,dr)-p:p-pos(uv-sx,dl);
  vec3 dy=abs(linearD(dt)-z)<abs(linearD(db)-z)?pos(uv+sy,dt)-p:p-pos(uv-sy,db);
  vec3 norm=cross(dx,dy);float nl=length(norm);
  if(nl>1e-8){
   vec3 n=norm/nl;
   // Convert a true metre radius to screen pixels using the inverse
   // projection at this exact depth. Clamp tiny/far and giant/near rings.
   float radius=mix(.55,1.02,smoothstep(4.,30.,z));
   float metresPerPixel=max(length(pos(uv+sx,depth)-p),length(pos(uv+sy,depth)-p));
   float span=clamp(.82*radius/max(.003,metresPerPixel),2.,28.);
   for(int i=0;i<8;i++){
    float angle=float(i)*.78539816339;
    vec2 dir=vec2(cos(angle),sin(angle));
    vec2 q=uv+ts*dir*span*(i%2==0?.72:1.);
    if(any(lessThan(q,vec2(.002)))||any(greaterThan(q,vec2(.998))))continue;
    float sd=dep(q);float sz=linearD(sd);
    if(abs(sz-z)>radius*1.25||sd>=.999999)continue;
    vec3 d=pos(q,sd)-p;float dist=length(d);
    if(dist<.015||dist>radius)continue;
    // Pure plane has dot(n,d)=0; surfaces blocking the visible
    // hemisphere alone contribute. Bounded smooth contact and no halos.
    float hemi=max(0.,dot(n,d)/dist-.070);
    ao+=hemi*(1.-smoothstep(radius*.16,radius,dist));
   }
   ao=clamp(ao*.85,0.,1.)*(1.-smoothstep(24.,38.,z));
  }
 }
'''
  s=s[:a]+new+s[b:]
  rep(' pixel=vec4(reflection,ao);\n}\x60;\n const historyFS=', ' pixel=aoOnly?vec4(aoDepthPackV143,0.,ao):vec4(reflection,ao);\n}\x60;\n const historyFS=')
  rep(' return {half,history,wet,opts};',
      ' return {half,history,wet,opts,aoOnly:half&&ao&&!ssr};')
  rep(' if(output.u.rwVisualA){t.uniform4f(output.u.rwVisualA,',
      ' if(output.u.rwAOUpV143)t.uniform1f(output.u.rwAOUpV143,visualV124.aoOnly?1:0);\n if(output.u.rwVisualA){t.uniform4f(output.u.rwVisualA,')
 return s

if __name__=='__main__':
 src,out=map(Path,sys.argv[1:3]);text=src.read_text()
 mode=sys.argv[3] if len(sys.argv)>3 else 'both'
 result=patch(text,csm=mode in ('both','csm'),ao=mode in ('both','ao'))
 out.write_text(result)
 print('base',hashlib.sha256(src.read_bytes()).hexdigest(),'candidate',hashlib.sha256(out.read_bytes()).hexdigest())
