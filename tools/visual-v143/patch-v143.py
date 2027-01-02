"""Native optical V143 isolated patch. No new textures fetched, sampler units
or physics changes. Reapply via patch(src), using exact source anchors.
"""
from pathlib import Path
import hashlib,sys
P=Path(__file__).resolve().parent

def patch(s):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n!=1:raise RuntimeError(f'anchor {n}: {a[:90]}')
  s=s.replace(a,b,1)
 rep('/* CAMERA_EXPOSURE_V40 */',r'''
/* RW_PHOTO_V143: small HDR bright-pass before AgX and persistent GPU exposure.
   Mips operate on already thresholded linear light (not brightened SDR averages).
   Intermediate alpha holds log2 luminance; a 1x1 history adapts without readPixels.
   Own borrowed units restored before next scene. RGBA8/low fallback exact. */
const RallyPhotoV143=(()=>{
 const enabled=(()=>{try{return new URLSearchParams(location.search).get('photo143')!=='0'}catch{return true}})();
 const brightFS=`#version 300 es
 precision highp float;
 in vec2 uv;out vec4 pixel;uniform sampler2D frameTex;
 uniform float rwPhotoAuthoredV143;
 vec4 sampleBright(vec2 at){
   vec3 L=max(vec3(0.),texture(frameTex,at).rgb);
   float y=dot(L,vec3(.2126,.7152,.0722));
   // Scene-linear soft knee. Threshold is exposed radiance; chroma preserved.
   float exposed=y*rwPhotoAuthoredV143;
   float knee=.35,T=1.0,soft=clamp(exposed-T+knee,0.,2.*knee);
   float amount=max(exposed-T,soft*soft/(4.*knee+1e-5))/max(exposed,1e-4);
   return vec4(min(vec3(4.),L*amount),clamp((log2(max(y,.00390625))+8.)/12.,0.,1.));
 }
 void main(){
   vec2 step=1.125/vec2(textureSize(frameTex,0));
   vec4 a=sampleBright(uv-step),b=sampleBright(uv+step);
   vec4 d=sampleBright(uv+step*vec2(-1.,1.)),e=sampleBright(uv+step*vec2(1.,-1.));
   pixel=.25*(a+b+d+e);
 }`;
 const evFS=`#version 300 es
 precision highp float;
 in vec2 uv;out vec4 pixel;
 uniform sampler2D rwPhotoBloomV143,rwPhotoExposureV143;
 uniform vec4 rwPhotoAdaptV143;
 void main(){
   vec2 dims=vec2(textureSize(rwPhotoBloomV143,0));
   float level=floor(log2(max(dims.x,dims.y)));
   float logY=textureLod(rwPhotoBloomV143,vec2(.5),level).a*12.-8.;
   // Avoid metering a spark/headlight into a dark night scene. Daylight only
   // allows a small correction about authored EV; prevents tunnel pumping.
   float night=rwPhotoAdaptV143.w;
   float lo=mix(-.32,-.07,night),hi=mix(.34,.055,night);
   float goal=clamp(.42*(log2(mix(.23,.09,night))-logY-rwPhotoAdaptV143.z),lo,hi);
   float was=texelFetch(rwPhotoExposureV143,ivec2(0),0).r;
   float rate=goal>was?.82:2.35;
   float ev=rwPhotoAdaptV143.y>.5?goal:mix(was,goal,1.-exp(-min(.12,rwPhotoAdaptV143.x)*rate));
   pixel=vec4(ev,0.,0.,1.);
 }`;
 function shade(name,E,hdr){
  if(!hdr||!enabled||!['Lens','Chase lens'].includes(name))return E;
  const header='uniform sampler2D rwPhotoBloomV143,rwPhotoExposureV143;\n uniform float rwPhotoActiveV143;\n';
  E=E.replace('vec3 photoGrade(vec3 rgb,float gain){',header+'vec3 photoGrade(vec3 rgb,float gain){\n if(rwPhotoActiveV143>.5)gain*=exp2(texelFetch(rwPhotoExposureV143,ivec2(0),0).r/2.2);');
  E=E.replace('if(photoOptics.y<.5){','if(rwPhotoActiveV143<.5&&photoOptics.y<.5){');
  E=E.replace(/ vec3 (?:halo|glow)=textureLod\(frameTex,uv,[^;]+;\n vec3 wide=textureLod\(frameTex,uv,[^;]+;\n c\+=\([^\n]+;/,old=>' if(rwPhotoActiveV143<.5){'+old+'\n}');
  return E.replace('c=photoGrade(c,photoOptics.x);',`if(rwPhotoActiveV143>.5){
   vec3 halo=textureLod(rwPhotoBloomV143,uv,1.65).rgb;
   // Broad, low-energy halo. Preserve hard contrast and dark sky.
   c+=halo*mix(.095,.16,photoOptics.y);
  }
  c=photoGrade(c,photoOptics.x);`);
 }
 // One already allocated 32^3 film LUT, regraded once on stage load. Each
 // regional look shifts chromatic (not neutral) values, avoids fake sky tint
 // and preserves white paint, snow and achromatic specular highlights.
 function regionalLUT(source,stage){
   if(!enabled||!stage||stage.world||!stage.fullWrc)return source;
   const looks={finland:[1.040,[-.003,.004,.006]],estonia:[1.035,[-.002,.004,.003]],sweden:[1.025,[-.002,.001,.008]],portugal:[1.052,[.007,.002,-.006]],sardinia:[1.035,[.008,.001,-.006]],italy:[1.035,[.008,.001,-.006]],germany:[1.020,[.003,.002,-.003]],wales:[1.035,[-.002,.005,.001]],corsica:[1.040,[.004,.002,-.005]],spain:[1.045,[.007,.001,-.006]],montecarlo:[1.018,[-.002,.001,.004]],'monte-carlo':[1.018,[-.002,.001,.004]]};
   const [sat,tint]=looks[stage.rallyId]||[1.018,[0,0,0]],out=new Uint8Array(source.length);
   for(let i=0;i<source.length;i+=4){
    const rgb=[source[i]/255,source[i+1]/255,source[i+2]/255];
    const y=.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2],chroma=Math.max(...rgb)-Math.min(...rgb);
    const mask=Math.min(1,chroma*4)*Math.min(1,4*y,4*(1-y));
    for(let c=0;c<3;c++)out[i+c]=Math.round(255*Math.max(0,Math.min(1,y+(rgb[c]-y)*(1+(sat-1)*mask)+tint[c]*mask)));
    out[i+3]=source[i+3];
   }
   return out;
 }
 return {enabled,shade,brightFS,evFS,regionalLUT};
})();
 /* CAMERA_EXPOSURE_V40 */''')
 # Shader hooks are independent from temporal pass and use existing sampler aliases.
 rep('E=RallyVisualV124.cloudShade(x,RallyVisualV124.roadMask(x,RallyVisualV124.shade(x,E),worldMode),worldMode);if(cascadeWantedV124)',
     'E=RallyVisualV124.cloudShade(x,RallyVisualV124.roadMask(x,RallyVisualV124.shade(x,E),worldMode),worldMode);E=RallyPhotoV143.shade(x,E,hdr);if(cascadeWantedV124)')
 rep('t.texImage3D(t.TEXTURE_3D,0,t.RGBA8,lutSize,lutSize,lutSize,0,t.RGBA,t.UNSIGNED_BYTE,colors);',
     't.texImage3D(t.TEXTURE_3D,0,t.RGBA8,lutSize,lutSize,lutSize,0,t.RGBA,t.UNSIGNED_BYTE,RallyPhotoV143.regionalLUT(colors,terrain));')
 # Scoped creation/mipmap state: bind only wiperTex/drops; no texture unit new.
 rep('RallyVisualV124.install();\nlet visualHalfV124',r'''RallyVisualV124.install();
let rwPhotoV143=null,rwPhotoFailedV143=false;
function rwPhotoReleaseV143(){
 if(!rwPhotoV143)return;
 for(const a of [rwPhotoV143.bloom,...rwPhotoV143.ev]){
  t.deleteFramebuffer(a.fb);t.deleteTexture(a.tex);
 }
 rwPhotoV143=null;
}
function rwPhotoTargetV143(w,h,mips,unit){
 const tex=t.createTexture(),fb=t.createFramebuffer();$e(unit);t.bindTexture(U,tex);
 t.texParameteri(U,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE);t.texParameteri(U,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE);
 t.texParameteri(U,t.TEXTURE_MIN_FILTER,mips?t.LINEAR_MIPMAP_LINEAR:t.NEAREST);t.texParameteri(U,t.TEXTURE_MAG_FILTER,mips?t.LINEAR:t.NEAREST);
 t.texImage2D(U,0,t.RGBA16F,w,h,0,t.RGBA,t.HALF_FLOAT,null);
 if(mips)t.generateMipmap(U);
 t.bindFramebuffer(t.FRAMEBUFFER,fb);t.framebufferTexture2D(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0,U,tex,0);
 if(t.checkFramebufferStatus(t.FRAMEBUFFER)!==t.FRAMEBUFFER_COMPLETE){
   t.deleteFramebuffer(fb);t.deleteTexture(tex);throw Error('V143 optical framebuffer incomplete');
 }
 return {tex,fb,w,h};
}
function rwPhotoRestoreV143(){
 $e('wiperTex');t.bindTexture(U,Ni.sceneColor);$e('drops');t.bindTexture(U,Fn.sceneColor);
}
function rwPhotoPrepareV143(x,cut,night,authored,output){
 const u=output.u;
 if(u.rwPhotoActiveV143==null)return false;
 t.useProgram(output.p);t.uniform1f(u.rwPhotoActiveV143,0);
 if(!RallyPhotoV143.enabled||!hdr||rwPhotoFailedV143||GraphicsSettings.level()===0){if(rwPhotoV143)rwPhotoV143.valid=false;return false;}
 try{
  const w=Math.max(1,Nn.sceneWidth>>2),hgt=Math.max(1,Nn.sceneHeight>>2);
  if(!rwPhotoV143||rwPhotoV143.bloom.w!==w||rwPhotoV143.bloom.h!==hgt){
   rwPhotoReleaseV143();const targets=[];
   try{
    targets.push(rwPhotoTargetV143(w,hgt,true,'wiperTex'));
    targets.push(rwPhotoTargetV143(1,1,false,'drops'));
    targets.push(rwPhotoTargetV143(1,1,false,'drops'));
    rwPhotoV143={bloom:targets[0],ev:[targets[1],targets[2]],index:0,valid:false,time:0,
      bright:h('RW HDR soft-knee V143',Ii,RallyPhotoV143.brightFS),
      adapt:h('RW exposure V143',Ii,RallyPhotoV143.evFS)};
   }catch(err){for(const a of targets){t.deleteFramebuffer(a.fb);t.deleteTexture(a.tex);}throw err;}
  }
  const r=rwPhotoV143,b=r.bloom,old=r.ev[r.index],next=r.ev[1-r.index];
  const dt=Math.max(0,x.t-r.time),reset=!r.valid||dt>.4||x.t<r.time||(cut&&!!x.replayReset);
  // 1/16-resolution bright-pass; samples original HDR scene, threshold BEFORE averaging.
  t.bindFramebuffer(t.FRAMEBUFFER,b.fb);t.viewport(0,0,b.w,b.h);t.disable(t.DEPTH_TEST);
  $e('frameTex');t.bindTexture(U,Nn.sceneColor);t.useProgram(r.bright.p);
  t.uniform1f(r.bright.u.rwPhotoAuthoredV143,Math.pow(2,authored.ev));zn(r.bright);
  // Detach the framebuffer before generating the bright/log-luminance mip chain.
  t.bindFramebuffer(t.FRAMEBUFFER,null);$e('wiperTex');t.bindTexture(U,b.tex);t.generateMipmap(U);
  // Adaptation stored in a 1x1 ping-pong target. No CPU readback/stall.
  $e('drops');t.bindTexture(U,old.tex);t.bindFramebuffer(t.FRAMEBUFFER,next.fb);t.viewport(0,0,1,1);
  t.useProgram(r.adapt.p);t.uniform1i(r.adapt.u.rwPhotoBloomV143,textureUnit('wiperTex'));t.uniform1i(r.adapt.u.rwPhotoExposureV143,textureUnit('drops'));
  t.uniform4f(r.adapt.u.rwPhotoAdaptV143,dt,reset?1:0,authored.ev,night?1:0);zn(r.adapt);
  t.bindFramebuffer(t.FRAMEBUFFER,null);t.viewport(0,0,ot,lt);$e('drops');t.bindTexture(U,next.tex);
  t.useProgram(output.p);t.uniform1i(u.rwPhotoBloomV143,textureUnit('wiperTex'));t.uniform1i(u.rwPhotoExposureV143,textureUnit('drops'));t.uniform1f(u.rwPhotoActiveV143,1);
  r.index=1-r.index;r.valid=true;r.time=x.t;
  return true;
 }catch(err){
  rwPhotoFailedV143=true;rwPhotoReleaseV143();rwPhotoRestoreV143();
  t.bindFramebuffer(t.FRAMEBUFFER,null);t.viewport(0,0,ot,lt);t.useProgram(output.p);t.uniform1f(u.rwPhotoActiveV143,0);
  console.warn('Optional photographic optical chain disabled:',err);return false;
 }
}
let visualHalfV124''')
 rep('photoExposure=photoExposureStep(photoExposure,x,night,cut);\n const focus=',
     'photoExposure=photoExposureStep(photoExposure,x,night,cut);\n const photoActiveV143=rwPhotoPrepareV143(x,cut||!!x.chase!==!!je?.chase,night,photoExposure,output);\n const focus=')
 rep('zn(output);if(visualV124.half||visualV124.history)visualRestoreV124();je=x;',
     'zn(output);if(photoActiveV143)rwPhotoRestoreV143();if(visualV124.half||visualV124.history)visualRestoreV124();je=x;')
 return s

if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:]);s=src.read_text();out=patch(s);dst.write_text(out)
 print(hashlib.sha256(src.read_bytes()).hexdigest(),hashlib.sha256(dst.read_bytes()).hexdigest())
