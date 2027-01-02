"""V143 sky, deterministic cloud plane and moving shadows. Existing photo
source retained. One cheap world-space field, no sliced cloud raymarch.
World and WRC share same mask; authored night/overcast still control light.
This is a photographed/analytic hybrid, not a full Hillaire LUT port.
"""
from pathlib import Path
import sys,hashlib

def patch(s):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n!=1:raise ValueError(f'anchor count {n}: {a[:90]}')
  s=s.replace(a,b,1)
 # Morph between actual sky-only plates as the stage weather clock changes;
 # same direction in camera and world environment-capture rays.
 rep("  return replaceFn(replaceFn(src,'vec3 tourLandscape(vec3 r)',pure),'vec3 capturedOvercast(vec3 r)','vec3 capturedOvercast(vec3 r){return tourLandscape(r);}');",r'''  const dynamic=pure.replace('vec3 tourLandscape(vec3 r)','vec3 rwStaticWrcSkyV143(vec3 r)')+`
 // RW_PHOTOGRAPHIC_STAGE_SKY_V143. Live cloud cover and solar state select
 // and blend the same five genuine, sky-only HDR source plates as Open World.
 // Sky, mirror/probe capture and scenery share the exact sunlight/key/air.
 uniform vec4 rwWrcSkyV143; // cover, daylight, elapsed, enable
 vec3 tourLandscape(vec3 r){
   vec3 original=rwStaticWrcSkyV143(r);
   if(rwWrcSkyV143.w<.5||r.z<-.035)return original;
   float cover=clamp(rwWrcSkyV143.x,0.,1.),daylight=clamp(rwWrcSkyV143.y,0.,1.);
   float az=atan(r.y,r.x)*.159154943,h=clamp(r.z,0.,1.);
   float v=clamp(1.-asin(h)*.636619772,.002,.998);
   float drift=rwWrcSkyV143.z*.000022;
   float nightWeight=1.-daylight;
   vec3 L=vec3(0.);
   if(daylight>.002){
     if(cover<.50){
       vec3 a=textureLod(skyMap,vec2(az+.30+drift,v/5.),.05).rgb;
       vec3 b=textureLod(skyMap,vec2(az+.30+drift*.7,(v+1.)/5.),.05).rgb;
       L=mix(a*a*3.96,b*b*3.84,smoothstep(.10,.50,cover));
     }else{
       vec3 a=textureLod(skyMap,vec2(az+.30+drift*.7,(v+1.)/5.),.05).rgb;
       vec3 b=textureLod(skyMap,vec2(az+.32+drift*.44,(v+2.)/5.),.05).rgb;
       L=mix(a*a*3.84,b*b*7.5,smoothstep(.50,.90,cover));
     }
     float mu=max(0.,dot(r,sunlight)),clear=1.-smoothstep(.32,.94,cover);
     // Rayleigh angular lobe plus a bounded Mie forward aureole. Keep the
     // one actual sun source; never put a second disk into the panorama.
     float g=.76,den=1.+g*g-2.*g*mu;
     float mie=(1.-g*g)/(den*sqrt(max(.015,den)));
     float lowSun=(1.-smoothstep(.16,.54,sunlight.z))*clear;
     L*=mix(vec3(1.),vec3(1.14,.94,.72),lowSun*(.28+.28*(1.-h)));
     L+=keyLight*clear*(.045*mie+.08*pow(mu,64.)+.80*pow(mu,7200.))*smoothstep(-.01,.085,r.z);
   }
   if(nightWeight>.002){
     vec3 n=textureLod(skyMap,vec2(az+.30,(v+4.)/5.),.05).rgb;
     vec3 N=(exp2(n*8.)-1.)*.25*vec3(.00314,.00365,.00468);
     L=mix(L,N,nightWeight);
   }
   vec3 C=pow(max(L,vec3(0.)),vec3(1./2.2));
   #ifndef RALLY_HDR
   C/=max(1.,max(C.r,max(C.g,C.b))*.86);
   #endif
   return mix(air,C,smoothstep(-.035,.09,r.z));
 }`;
  return replaceFn(replaceFn(src,'vec3 tourLandscape(vec3 r)',dynamic),'vec3 capturedOvercast(vec3 r)','vec3 capturedOvercast(vec3 r){return tourLandscape(r);}');''')
 # Replace only the pre-existing opt-in four-slice volumetric code with a
 # single cloud-plane model. No per-pixel loop, no extra sampler or volume.
 a=s.index(' function cloudShade(name,E,world){',s.index('const RallyVisualV124='))
 b=s.index(' function shade(name,E){',a)
 assert 'rwVolumeCloudV124' in s[a:b]
 s=s[:a]+r''' function cloudShade(name,E,world){
  const decl=world?'uniform vec4 worldSun,worldLight,worldAmbient,worldKey,worldAir,worldWeather,worldSky,worldSnow;':'uniform vec3 sunlight;uniform vec4 rwStageWx,rwStageClock;';
  if(!E.includes(decl)||(name!=='Clouds'&&!E.includes('return fill+key')))return E;
  const sun=world?'worldSun.xyz':'sunlight';
  const shared=`uniform float rwCloudQualityV124;
uniform vec4 rwCloudFrameV143; // cover, daylight, seconds, precipitation
uniform vec3 rwCloudKeyV143;
// Cheap smooth deterministic field in absolute scene metres. No time- or
// camera-based screen noise, world-space shadow and sky plane share drift.
float rwCloudHashV143(vec2 p){
 vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
float rwCloudNoiseV143(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(rwCloudHashV143(i),rwCloudHashV143(i+vec2(1.,0.)),f.x),
 mix(rwCloudHashV143(i+vec2(0.,1.)),rwCloudHashV143(i+1.),f.x),f.y);
}
vec2 rwCloudUVV143(vec2 p){return (p+vec2(4.8,1.7)*rwCloudFrameV143.z)/900.;}
float rwCloudDensityV143(vec2 p){
 float value=rwCloudNoiseV143(rwCloudUVV143(p)),cover=rwCloudFrameV143.x;
 float cutoff=mix(.88,.19,cover);
 return smoothstep(cutoff-.105,cutoff+.12,value);
}
float rwCloudBrokenV143(){
 return smoothstep(.20,.36,rwCloudFrameV143.x)*(1.-smoothstep(.72,.97,rwCloudFrameV143.x))*
    smoothstep(.25,.70,rwCloudFrameV143.y)*(1.-smoothstep(.15,.65,rwCloudFrameV143.w));
}
float rwCloudShadowV124(vec3 p){
 float broken=rwCloudBrokenV143();vec3 sun=${sun};
 if(rwCloudQualityV124<.5||sun.z<.12||broken<.001)return 1.;
 vec2 at=p.xy+sun.xy/max(.12,sun.z)*max(120.,4200.-p.z);
 return 1.-.26*broken*rwCloudDensityV143(at);
}
`;
  const sky=name==='Clouds'?`
vec3 rwPlaneCloudV143(vec3 base,vec3 ray,vec3 origin){
 float broken=rwCloudBrokenV143();vec3 sun=${sun};
 if(rwCloudQualityV124<.5||ray.z<.07||sun.z<.12||broken<.001)return base;
 vec2 at=origin.xy+ray.xy/max(.08,ray.z)*max(120.,4200.-origin.z);
 float density=rwCloudDensityV143(at),edge=rwCloudNoiseV143(rwCloudUVV143(at)*2.9+vec2(.27,.61));
 // Two projected 2D frequencies, NO raymarch. Genuine panorama still
 // supplies broad photographic structure; a translucent dynamic deck
 // adds coherent moving cumulus tongues and solar-side highlights.
 float shape=density*smoothstep(.22,.72,edge);
 float shade=rwCloudDensityV143(at+sun.xy*160.);
 float forward=pow(max(0.,dot(ray,sun)),4.);
 vec3 lit=mix(vec3(.63,.71,.80),vec3(1.12,1.10,1.04),1.-shade);
 lit+=rwCloudKeyV143*.09*forward*(1.-shape);
 vec3 cloud=pow(max(vec3(0.),lit),vec3(1./2.2));
 float opacity=.38*broken*shape*smoothstep(.075,.19,ray.z);
 return mix(base,cloud,opacity);
}`:'';
  E=E.replace(decl,decl+'\n'+shared+sky);
  E=E.replace('return fill+key','return fill+key*rwCloudShadowV124(p)');
  if(name==='Clouds')E=E.replace(/vec3 colour\s*=\s*([^;]+);/,'vec3 colour=$1;colour=rwPlaneCloudV143(colour,r,eye.xyz);');
  return E;
 }
'''+s[b:]
 # Defaults on for non-low automatic/integrated, with existing user's explicit
 # opt-out respected and no scene effect in heavy precipitation/night.
 rep('grain:false,lens:false,clouds:false,csm:false','grain:false,lens:false,clouds:true,csm:false')
 rep('if(E.rwCloudQualityV124)t.uniform1f(E.rwCloudQualityV124,RallyVisualV124.opts.clouds?1:0);',
     '''if(E.rwCloudQualityV124)t.uniform1f(E.rwCloudQualityV124,RallyVisualV124.opts.clouds&&GraphicsSettings.level()>0?1:0);
     if(E.rwCloudFrameV143){const w=x.weather;t.uniform4f(E.rwCloudFrameV143,w?.cover??0,w?.daylight??1,w?.elapsed??x.t??0,(w?.rain??0)+(w?.snow??0));}
     if(E.rwCloudKeyV143)t.uniform3f(E.rwCloudKeyV143,...(x.weather?.key||[0.4,0.4,0.4]));
     if(E.rwWrcSkyV143){const w=x.weather;t.uniform4f(E.rwWrcSkyV143,w?.cover??0,w?.daylight??1,w?.elapsed??x.t??0,GraphicsSettings.level()>0?1:0);}''')
 return s

if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:]);s=src.read_text();out=patch(s);dst.write_text(out)
 print(hashlib.sha256(src.read_bytes()).hexdigest(),hashlib.sha256(dst.read_bytes()).hexdigest())
