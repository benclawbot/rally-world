"""V144 spherical atmosphere LUT MVP, apply after V143 optical/cloud patch."""
from pathlib import Path
import hashlib,sys
P=Path(__file__).resolve().parent

def patch(s):
 def rep(a,b):
  nonlocal s
  n=s.count(a)
  if n!=1:raise ValueError(f'anchor {n}: {a[:120]}')
  s=s.replace(a,b,1)
 atlas=(P/'atmosphere-atlas.b64').read_text()
 module=r'''
/* RW_ATMOSPHERE_LUT_V144: independent offline spherical single scattering,
   transmittance, isotropic multiscatter feedback, sky and finite-path aerial
   transmittance. 22 bordered tiles in a single 132x374 RGBA8 atlas. The actual
   scene uses a photo/physical sky hybrid; no cloud volume/real-time raymarch.
   Physics/weather clock untouched; optical weather clone shared by sky, lamps,
   ambient material shading, capture and ground geometry. */
const RallyAtmosphereV144=(()=>{
 let selected;const enabled=()=>{
  if(selected!==undefined)return selected;
  let forced=null;try{forced=new URLSearchParams(location.search).get('atmosphere144')}catch{}
  // The scene renderer compiles the final shader variants only when enabled.
  // The setting is latched for this renderer, restart required to change.
  return selected=forced==='1'?true:forced==='0'?false:!!RallyVisualV124.opts.atmosphere;
 };
 const degrees=[-12,-6,0,5,12,25,45,65,90],W=132,H=374,TW=64,TH=32;
 let bytes=null;const data=()=>bytes||(bytes=decodeRallyBytes("ATLAS_DATA"));
 const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
 const luma=a=>.2126*a[0]+.7152*a[1]+.0722*a[2],m3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)),norm=a=>{const n=Math.hypot(...a);return n>1e-7?a.map(v=>v/n):[0,0,1]};
 const invMu=m=>.5+.5*Math.sign(m)*Math.sqrt(Math.abs(clamp(m,-1,1))),hcoord=h=>Math.sqrt(clamp(h/80));
 function tex(tile,u,v,log=false){
  const d=data(),ox=(tile%2)*66+1,oy=Math.floor(tile/2)*34+1;
  const fx=clamp(u)*63,fy=clamp(v)*31,x=Math.floor(fx),y=Math.floor(fy),xx=Math.min(63,x+1),yy=Math.min(31,y+1),a=fx-x,b=fy-y;
  const read=(i,j,k)=>d[((oy+j)*W+ox+i)*4+k]/255;
  return [0,1,2].map(k=>{const v=mix(mix(read(x,y,k),read(xx,y,k),a),mix(read(x,yy,k),read(xx,yy,k),a),b);return log?(Math.pow(2,v*8)-1)/64:v;});
 }
 function skyTile(lo,blend,h,u,v){
  return m3(m3(tex(2+lo,u,v,true),tex(3+lo,u,v,true),blend),
    m3(tex(11+lo,u,v,true),tex(12+lo,u,v,true),blend),h);
 }
 const spectrum=(actual,physical,weight)=>{
  const Y=Math.max(1e-6,luma(actual)),pY=Math.max(1e-6,luma(physical));
  const ratios=physical.map(v=>clamp(v/pY,.65,1.40));
  const out=actual.map((v,i)=>v*mix(1,ratios[i],weight));
  const gain=Y/Math.max(1e-6,luma(out));return out.map(v=>v*gain);
 };
 const cache=new WeakMap();
 function prepare(x,world,terrain,baseElevation){
  const w=x.weather;if(!enabled()||!w||w.rwAtmosphereV144||!x.eye)return x;
  // Elevation above sea for world terrain. WRC local coordinates retain
  // actual measured terrain elevation where available; virtual observer
  // heights are conservatively clamped to the baked 0.02-2.5 km domain.
  const metres=(Number(x.eye[2])||0)+(world?0:(Number(baseElevation)||0));
  const alt=clamp(Math.round(clamp(metres/1000,.02,2.5)*20)/20,.02,2.5);
  const prior=cache.get(w);if(prior&&prior.alt===alt&&prior.world===world)return {...x,weather:prior.w};
  const daylight=clamp(w.daylight??1),cover=clamp(w.cover??0),precip=(w.rain??0)+(w.snow??0),fog=clamp(w.fog??0);
  const authoredSun=norm(w.sun||w.lightDir||[-.3,.2,.93]);
  let sun=authoredSun;
  // World Sun is already signed. Timed races use an authored positive-axis
  // lamp/shadow source even at night; use actual clock sign for atmospheric
  // twilight, retaining the shared above-horizon source direction.
  if(!world&&Number.isFinite(w.hour)){
   const temporal=Math.cos((w.hour-12)*Math.PI/12);
   if(temporal<.08){
    const z=mix(clamp(temporal,-1,1),sun[2],ss(-.02,.08,temporal));
    const n=Math.max(.00001,Math.hypot(sun[0],sun[1])),v=Math.sqrt(Math.max(0,1-z*z));
    sun=[sun[0]*v/n,sun[1]*v/n,z];
   }
  }
  const elevation=Math.asin(clamp(sun[2],-1,1))*180/Math.PI;
  let lo=0;while(lo<degrees.length-2&&elevation>degrees[lo+1])lo++;
  const blend=clamp((elevation-degrees[lo])/(degrees[lo+1]-degrees[lo])),h=clamp((alt-.02)/2.48);
  const clear=(1-ss(.20,.78,cover))*(1-ss(.025,.42,precip))*(1-ss(.08,.43,fog))*daylight;
  const skyWeight=clamp(daylight*(.25+.56*(1-cover))*(.82+.18*(1-ss(.15,.62,sun[2]))),0,.78);
  const near0=skyTile(lo,blend,h,.0,.16),near1=skyTile(lo,blend,h,1.,.16),middle=skyTile(lo,blend,h,.5,.16);
  const air=(w.air||[.60,.66,.72]).slice(0,3),baseAir=air.map(v=>v*v),Y=Math.max(.001,luma(baseAir));
  const scale=clamp(Y*1.46/Math.max(.001,luma(middle)),2.5,28.);
  const tonal=L=>{
   const a=L.map(v=>v*scale),pY=Math.max(.001,luma(a));
   return m3(baseAir,a.map((v,i)=>clamp(v*Y/pY,baseAir[i]*.10,baseAir[i]*3.)),.64);
  };
  const toward=tonal(near1),away=tonal(near0);
  // Spectral solar transmittance and higher-order sky field calibrate the
  // same actual scene key/ambient RGB. Preserve authored intensity exactly;
  // conservative chromatic balance keeps stage identity, night and snow.
  const trans=tex(0,invMu(sun[2]),hcoord(alt)),zenith=tex(0,1,hcoord(alt));
  const relative=trans.map((v,i)=>v/Math.max(.01,zenith[i]));
  const ms=tex(1,invMu(sun[2]),hcoord(alt),true);
  const key=spectrum((w.key||[.5,.5,.5]).slice(0,3),relative,.20*clear*ss(.025,.12,sun[2])*(1-ss(.45,.85,sun[2])));
  const ambient=spectrum((w.ambient||[.4,.4,.4]).slice(0,3),ms,.10*clear);
  // Far world impostor also receives the broad same physical aerosol tint.
  const airMean=m3(away,toward,.5).map(v=>Math.sqrt(Math.max(0,v)));
  const opticalAir=m3(air,airMean,.08*clear);
  const state={sun:[...sun,skyWeight],lookup:[lo,blend,h,scale],toward:[...toward,.58*clear],away:[...away,daylight],direct:[...authoredSun,0]};
  const optical={...w,key,ambient,air:opticalAir,rwAtmosphereV144:state};
  cache.set(w,{alt,world,w:optical});return {...x,weather:optical};
 }
 function uniforms(g,u,frame,active){
  if(u.rwAtmosphereSunV144==null)return;
  const a=active?frame.weather?.rwAtmosphereV144:null;
  g.uniform4fv(u.rwAtmosphereSunV144,a?.sun||[0,0,1,0]);
  g.uniform4fv(u.rwAtmosphereLookupV144,a?.lookup||[0,0,0,1]);
  if(u.rwAtmosphereTowardV144!=null)g.uniform4fv(u.rwAtmosphereTowardV144,a?.toward||[0,0,0,0]);
  if(u.rwAtmosphereAwayV144!=null)g.uniform4fv(u.rwAtmosphereAwayV144,a?.away||[0,0,0,0]);
  if(u.rwAtmosphereDirectV144!=null)g.uniform4fv(u.rwAtmosphereDirectV144,a?.direct||[0,0,0,0]);
 }
 const GLSL=`
uniform sampler2D rwAtmosphereAtlasV144;
uniform vec4 rwAtmosphereSunV144,rwAtmosphereLookupV144;
uniform vec4 rwAtmosphereTowardV144,rwAtmosphereAwayV144,rwAtmosphereDirectV144;
vec3 rwAtmosphereReadV144(float tile,vec2 uv,bool logarithmic){
 vec2 base=vec2(mod(tile,2.)*66.,floor(tile*.5)*34.);
 vec2 at=(base+vec2(1.5)+clamp(uv,0.,1.)*vec2(63.,31.))/vec2(132.,374.);
 vec3 v=textureLod(rwAtmosphereAtlasV144,at,0.).rgb;
 return logarithmic?(exp2(v*8.)-1.)/64.:v;
}
float rwAtmosphereRelativeV144(vec3 ray){
 vec2 s=rwAtmosphereSunV144.xy;
 return clamp(dot(ray.xy,s)/max(.0001,length(ray.xy)*length(s)),-1.,1.);
}
vec3 rwAtmosphereSkyV144(vec3 photo,vec3 r){
 float amount=rwAtmosphereSunV144.w;
 if(amount<.001||r.z<.002)return photo;
 float az=rwAtmosphereRelativeV144(r),mu=clamp(r.z,0.,1.);
 vec2 uv=vec2(.5+.5*az,sqrt(mu));
 float lo=rwAtmosphereLookupV144.x,f=rwAtmosphereLookupV144.y,h=rwAtmosphereLookupV144.z;
 vec3 a=mix(rwAtmosphereReadV144(2.+lo,uv,true),rwAtmosphereReadV144(3.+lo,uv,true),f);
 if(h>.001){
   vec3 b=mix(rwAtmosphereReadV144(11.+lo,uv,true),rwAtmosphereReadV144(12.+lo,uv,true),f);
   a=mix(a,b,h);
 }
 vec3 L=min(vec3(6.),a*rwAtmosphereLookupV144.w);
 // V143 photo sky already includes one actual analytical disk. No extra disk.
 // Preserve that authored disk even where astronomical LUT elevation differs.
 float disk=smoothstep(.99980,.99998,max(0.,dot(r,rwAtmosphereDirectV144.xyz)));
 vec3 original=pow(max(photo,vec3(0.)),vec3(2.2));
 float peak=max(original.r,max(original.g,original.b)),trough=min(original.r,min(original.g,original.b));
 float lum=dot(original,vec3(.2126,.7152,.0722));
 // Keep genuine photographic cloud albedo and shape. Physics dominates blue
 // clear gaps and the directional chroma within haze, not white cloud tops.
 float cloud=(1.-smoothstep(.08,.32,(peak-trough)/max(.06,peak)))*smoothstep(.28,.85,lum);
 float blend=amount*(1.-.76*cloud)*smoothstep(.005,.12,r.z)*(1.-disk);
 vec3 v=mix(original,L,blend);
 #ifndef RALLY_HDR
 v/=max(1.,max(v.r,max(v.g,v.b))*.85);
 #endif
 return pow(max(v,vec3(0.)),vec3(1./2.2));
}
vec3 rwAtmosphereAerialV144(vec3 colour,vec3 ray,float dist,float oldAmount,vec3 oldAir,bool hdr){
 vec3 original=hdr?sqrt(mix(colour*colour,oldAir*oldAir,oldAmount)):mix(colour,oldAir,oldAmount);
 float strength=rwAtmosphereTowardV144.w*smoothstep(110.,420.,dist);
 // Do not touch close roads, night, heavy rain, snow, actual inversion fog,
 // dense dust or storms. Existing Beer-Lambert volume remains authoritative.
 if(strength<.001)return original;
 vec3 dir=ray/max(.001,dist);
 float mu=clamp(dir.z,-1.,1.);
 vec2 uv=vec2(clamp(log(1.+dist*.001)/log(81.),0.,1.),.5+.5*sign(mu)*sqrt(abs(mu)));
 vec3 trans=rwAtmosphereReadV144(20.,uv,false);
 float h=rwAtmosphereLookupV144.z;
 if(h>.001)trans=mix(trans,rwAtmosphereReadV144(21.,uv,false),h);
 float az=rwAtmosphereRelativeV144(dir);
 vec3 air=mix(rwAtmosphereAwayV144.rgb,rwAtmosphereTowardV144.rgb,smoothstep(-1.,1.,az));
 vec3 spectral=colour*colour*trans+air*(1.-trans);
 return sqrt(max(vec3(0.),mix(original*original,spectral,strength)));
}
`;
 function shade(name,E){
  if(!enabled()||!['Forest floor','Asphalt','Foliage','Forest edge','Clouds'].includes(name))return E;
  const signature='vec3 tourLandscape(vec3 r){',at=E.indexOf(signature);
  if(at<0)return E;
  let a=E.indexOf('{',at),j=a+1,n=1;for(;n&&j<E.length;j++)n+=(E[j]==='{')-(E[j]==='}');
  if(n)throw Error('V144 sky function boundary');
  E=E.slice(0,at)+GLSL+E.slice(at,j).replace(signature,'vec3 rwPhotographicSkyV144(vec3 r){')+
    '\nvec3 tourLandscape(vec3 r){return rwAtmosphereSkyV144(rwPhotographicSkyV144(r),r);}\n'+E.slice(j);
  if(E.includes('vec3 atmosphere(vec3 c,vec3 ray,float dist,int pass){')){
   E=E.replace('c=sqrt(mix(c*c,air*air,calibrated));','c=rwAtmosphereAerialV144(c,ray,dist,calibrated,air,true);')
      .replace('c=mix(c,air,airAmount);','c=rwAtmosphereAerialV144(c,ray,dist,airAmount,air,false);');
  }
  return E;
 }
 return {get enabled(){return enabled()},data,prepare,uniforms,shade,width:W,height:H};
})();
'''.replace('ATLAS_DATA',atlas)
 # Persist the checkbox, default false, no changes to other preferences.
 rep("weatherGrade:true};","weatherGrade:true,atmosphere:false};")
 # Place before existing V143 photo helper; all old symbols still accessible.
 rep('/* RW_PHOTO_V143:',module+'\n/* RW_PHOTO_V143:')
 # Shader constructor hook; logical sampler reuses wiperTex only in scene kn.
 rep('E=RallyPhotoV143.shade(x,E,hdr);if(cascadeWantedV124)',
     'E=RallyPhotoV143.shade(x,E,hdr);E=RallyAtmosphereV144.shade(x,E);if(cascadeWantedV124)')
 rep('name==="procDetail"?"leather":name),','name==="procDetail"?"leather":name==="rwAtmosphereAtlasV144"?"wiperTex":name),')
 rep('if(E.rwCloudQualityV124)t.uniform1f',
     'if(rwAtmosphereTextureV144)RallyAtmosphereV144.uniforms(t,E,x,GraphicsSettings.level()>0);if(E.rwCloudQualityV124)t.uniform1f')
 # Warm startup allocation (one 197KB RGBA8, no mips, no new network request).
 rep('RallyVisualV124.install();\nlet rwPhotoV143',r'''RallyVisualV124.install();
let rwAtmosphereTextureV144=null;
if(RallyAtmosphereV144.enabled&&GraphicsSettings.level()>0){
 try{
  $e('wiperTex');const tx=t.createTexture();if(!tx)throw Error('Atmosphere atlas allocation failed');
  t.bindTexture(U,tx);t.texParameteri(U,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE);t.texParameteri(U,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE);
  t.texParameteri(U,t.TEXTURE_MIN_FILTER,t.LINEAR);t.texParameteri(U,t.TEXTURE_MAG_FILTER,t.LINEAR);
  t.texImage2D(U,0,t.RGBA8,RallyAtmosphereV144.width,RallyAtmosphereV144.height,0,t.RGBA,t.UNSIGNED_BYTE,RallyAtmosphereV144.data());
  if(t.getError()!==0){t.deleteTexture(tx);throw Error('Atmosphere atlas upload failed');}
  rwAtmosphereTextureV144=tx;
 }catch(err){console.warn('V144 optional atmosphere disabled:',err);}
 finally{$e('wiperTex');t.bindTexture(U,Ni.sceneColor);}
}
let rwPhotoV143''')
 # All colour/sky/probe passes enter through kn. Restore wiper before any
 # cockpit/windscreen and before post-bloom borrows same unit in V143.
 rep('function kn(x,L,E){bindMaterials(false);','function kn(x,L,E){const rwAtmosphereBoundV144=!!rwAtmosphereTextureV144&&GraphicsSettings.level()>0;if(rwAtmosphereBoundV144){$e("wiperTex");t.bindTexture(U,rwAtmosphereTextureV144);}try{bindMaterials(false);')
 rep('if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);background(p);\n}\nfunction background(program){',
     'if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);background(p);\n}finally{if(rwAtmosphereBoundV144){$e("wiperTex");t.bindTexture(U,Ni.sceneColor);}}}\nfunction background(program){')
 # Clone only render frame weather. Existing actual simulation object and 
 # route data unchanged. Works before jitter, all probe snapshots and lamps.
 rep('function js(x){if(x.chase&&RallyVisualV124.opts.temporal){',
     'function js(x){if(rwAtmosphereTextureV144&&GraphicsSettings.level()>0)x=RallyAtmosphereV144.prepare(x,worldMode,terrain,e["course.json"]?.baseElevation);if(x.chase&&RallyVisualV124.opts.temporal){')
 return s

def patch_html(s):
 anchor='<label><input type="checkbox" id="visual124-weatherGrade"> Weather colour grade</label>'
 assert s.count(anchor)==1
 return s.replace(anchor,anchor+'<label title="Applies after restarting the game; Medium or higher graphics."><input type="checkbox" id="visual124-atmosphere"> Physical atmosphere (experimental)<small style="display:block;padding-left:1.35em">Restart game · Medium+</small></label>')
 
if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:]);s=src.read_text();out=patch(s);dst.write_text(out)
 print('base',hashlib.sha256(src.read_bytes()).hexdigest(),'candidate',hashlib.sha256(dst.read_bytes()).hexdigest())
