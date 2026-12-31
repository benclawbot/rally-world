"""Rally World V110 -> V111 bounded atmospheric density and trail-lighting improvement.
No asset downloads, new textures, render targets or pass. Run against release dist/rally.js.
"""
from pathlib import Path
import sys, hashlib, difflib
p=Path(sys.argv[1]); out=Path(sys.argv[2]);orig=p.read_text(); s=orig
def rep(a,b):
 global s
 if s.count(a)!=1: raise ValueError(f'Expected one match, got {s.count(a)}: {a[:120]}')
 s=s.replace(a,b)
# Weather-base altitude from existing low resolution regional terrain probe field.
# Lowest sampled terrain within 512m sets an inversion height, bounded above/below road.
rep("  RallyWorldLightingV63.calibrate(w,pos);bounce(w,x,z);return",'''  // AIR_V111: existing 128m terrain-light field stores terrain elevations in alpha.
  // Broad bilinear neighbourhood is stable during streaming; preserve weather timing.
  const groundV111=Number.isFinite(elevation)?elevation:0;
  const lowV111=Math.min(groundV111,field(x+512,z,3)*6-256,field(x-512,z,3)*6-256,
              field(x,z+512,3)*6-256,field(x,z-512,3)*6-256);
  w.airBase=groundV111+Math.max(-110,Math.min(0,(lowV111-groundV111)*.56))+7;
  RallyWorldLightingV63.calibrate(w,pos);bounce(w,x,z);return''')
# smooth moving base height across updateMaterial.
rep('    for(const key of ["ambient","key","air","rad"]){',
    '''    w.airBase=mix(prior.airBase??w.airBase,w.airBase,1-Math.exp(-delta/1.8));
    for(const key of ["ambient","key","air","rad"]){''')
rep("put('worldAir',w.air);","if(u.worldAir!=null)gl.uniform4f(u.worldAir,w.air[0],w.air[1],w.air[2],w.airBase??0);")
# Shared GLSL helper can be inserted into scenic atmospheric and NPC shader separately.
# d is positive metres; factor is analytic mean density of a one-sided exponential layer.
# Numerically stable horizontal branch (difference / H below .002).
helper=r"""/* RW_AIR_V111: analytic Beer-Lambert exponential layer, no raymarch. */
float rwLayerMeanV111(float startHeight,float endHeight,float inverseScale){
 float lo=min(startHeight,endHeight)*inverseScale,hi=max(startHeight,endHeight)*inverseScale;
 if(hi<=0.)return 1.;
 float span=hi-lo;
 if(span<.002)return exp(-max(0.,.5*(lo+hi)));
 return clamp((max(0.,-lo)+exp(-max(0.,lo))-exp(-hi))/span,0.,1.);
}"""
world_tau=r"""
float rwAirTauV111(vec3 ray,float d){
 float eyeH=eye.z-worldAir.w;
 float fogWeight=clamp(worldSky.z,0.,1.);
 // Dense inversion haze hugs lower terrain, while snow/rain also extinguish aloft.
 // A second broad molecular/aerosol component maintains the distant skyline.
 float meanFog=0.;
 if(fogWeight>.002)meanFog=rwLayerMeanV111(eyeH,eyeH+ray.z,1./mix(34.,74.,worldRad.x));
 // Cheap monotone density fit for the weak broad aerosol: no exponentials
 // added in clear weather. Exact integral reserved for active inversion fog.
 float meanAerosol=1./(1.+max(0.,eyeH+ray.z*.5)/210.);
 float clearSigma=mix(.00011,.00025,worldRad.x);
 float rainSnow=.00215*worldWeather.y+.0026*worldWeather.z;
 float aerosol=d*clearSigma*(.58+.42*meanAerosol);
 float lowFog=d*.021*fogWeight*meanFog;
 float precip=d*rainSnow*(.72+.28*meanAerosol);
 float far=max(0.,d-54.);
 return min(18.,aerosol+lowFog+precip+far*min(far,2000.)*.000000041);
}"""
# Hook only product shaders that have implemented scenery atmosphere. This executes
# after all material snippets (including lean World floor) are expanded.
code=r'''
// RW_AIR_BUDGET_V111_BEGIN. Central renderer atmosphere, existing depth and lamps;
// no render target, sampler, fullscreen pass, ray cast or geometry change.
const RallyAirBudgetV111=(()=>{
 const layer=`''' + helper + r'''`;
 const worldTau=`''' + world_tau + r'''`;
 function shade(name,vert,frag,world,k,lean){
  if(!frag.includes('vec3 atmosphere(vec3 c,vec3 ray,float dist,int pass){')){
   if(world&&name==='Tyre trail'&&vert.includes('out vec3 lightField;')){
    // The pre-existing trail baked Finland sunlight/irradiance into shaders
    // even for the dynamic Open World night/storm. Reuse actual world uniforms,
    // existing per-vertex shadow lookup and authored lamp projection.
    const sun=vert.match(/dot\((vec3\([^)]*\)),dx\)/)?.[1];
    if(sun){vert=vert.replaceAll(sun,'worldLight.xyz');
     const beam=rallyWxLampShaderV85.replace('uniform vec4 rwWxLampPos,rwWxLampAim;','')
       .replaceAll('rwWxLampPos.w','worldWeather.w').replaceAll('rwWxLampPos.xyz','beamOrigin.xyz').replaceAll('rwWxLampAim.xyz','stageAim.xyz').replaceAll('rwWxLampAim.y','stageAim.y').replaceAll('rwWxLampAim.x','stageAim.x');
     vert=vert.replace('out vec3 lightField;','uniform vec4 worldLight,worldWeather,stageAim,beamOrigin;\nout vec3 localWorldLampV111;\n'+beam+'\nout vec3 lightField;');
     vert=vert.replace('lightField=vec3(exposure,forward,mu);',`lightField=vec3(exposure,forward,mu);
      // Local light is evaluated at the same world point as the shadow.
      float lamp=rwWxLampV85(sampleP);
      vec3 dp=sampleP-beamOrigin.xyz;
      vec2 aim=normalize(stageAim.xy+vec2(1e-5));
      float ahead=dot(dp.xy,aim),acrossLamp=dot(dp.xy,vec2(aim.y,-aim.x));
      vec3 tailP=vec3(abs(acrossLamp)-.76,ahead+3.45,dp.z+.04);
      float tail=(1.-smoothstep(-.70,.22,ahead+3.27))/(1.+2.3*dot(tailP,tailP));
      localWorldLampV111=vec3(1.65,1.52,1.33)*lamp+vec3(.84,.030,.009)*tail*(.045*worldWeather.w+.55*groundPlane.z);`);
     frag=frag.replace('in vec3 lightField;','uniform vec4 worldAmbient,worldKey;\nin vec3 localWorldLampV111;\nin vec3 lightField;')
       .replace(/vec3 sky=vec3\([^)]*\);/,'vec3 sky=worldAmbient.rgb;')
       .replace(/vec3 key=vec3\([^)]*\);/,'vec3 key=worldKey.rgb;')
       .replace('scattered=pixel.rgb*(indirect+sunlight*direct);','scattered=pixel.rgb*(indirect+sunlight*direct+localWorldLampV111*(.80+.20*lit));');
    }
   }
   return [vert,frag];
  }
  const anchor='vec3 atmosphere(vec3 c,vec3 ray,float dist,int pass){';
  if(world&&frag.includes('worldAir.rgb')&&frag.includes('worldRad')){
   frag=frag.replace(anchor,layer+worldTau+'\n'+anchor);
   frag=frag.replace(/float valley=clamp\([^;]+;\s*float sigma=[^;]+;\s*float f=1\.-exp\([^;]+;/,
      'float f=1.-exp(-rwAirTauV111(ray,dist));');
   if(!frag.includes('float f=1.-exp(-rwAirTauV111(ray,dist));'))throw Error('AIR_V111 world atmosphere anchor changed');
   // One common evaluation for terrain/road/foliage/water. Previously the lean
   // landscape bypassed the shared fog, lamp scattering and sun shafts.
   frag=frag.replace(/float haze=1\.-exp\(-d\*\(\.000095[^;]+;\s*c=sqrt\(mix\(c\*c,air\*air,haze\*\.62\)\);(?:c=rwWxFogV85\(c,ray,d,passKind\);)?\s*(?:if\(rwTornado\.w>\.001\|\|rwHaboob\.w>\.001\)c=extremeAtmosphere\(c,eye\.xyz,normalize\(ray\),d\);)?/,'c=atmosphere(c,ray,d,passKind);');
   // Physically bounded solar forward scatter, existing snapped depth map.
   // Skip overcast/night, off-sun cone, low-altitude sun, and probes/mirrors.
   // Near geometry preserves visibility. Two taps in lean, four in High.
   const start=frag.indexOf(' if(pass==0&&dist>7.){',frag.indexOf(anchor));
   if(start>=0){
    let end=frag.indexOf('\n #else',start);
    if(end<0)throw Error('AIR_V111 sun scatter anchor changed');
    frag=frag.slice(0,start)+` if(pass==0&&dist>10.&&worldSky.x>.10&&worldSun.z>.035&&worldWeather.x<.89){
     vec3 dir=ray/max(.01,dist);
     float mu=max(0.,dot(dir,worldSun.xyz));
     float phase=smoothstep(.40,.75,mu)*mu*mu*mu*mu;
     float lightGate=(1.-smoothstep(.32,.89,worldWeather.x))*smoothstep(.035,.14,worldSun.z);
     float reach=min(dist,64.);
     if(phase*lightGate>.012){
      float vis=0.;
      for(int i=0;i<${lean?2:4};i++){
       float f=(float(i)+.5)/${lean?'2.':'4.'};
       vis+=shaftVisibility(eye.xyz+dir*(1.5+(reach-1.5)*f));
      }
      vis/=${lean?'2.':'4.'};
      float localFog=rwLayerMeanV111(eye.z-worldAir.w,eye.z+dir.z*reach-worldAir.w,1./mix(34.,74.,worldRad.x));
      float density=.0017+.0063*worldSky.z*localFog+.0012*worldWeather.y;
      float scatter=(1.-exp(-density*reach))*phase*vis*lightGate*.29*smoothstep(10.,24.,dist);
      c=sqrt(c*c+keyLight*scatter);
     }
    }`+frag.slice(end);
   }
  }else if(!world){
   // Fixed WRC weather: rain/ground mist layers at the driven terrain height.
   // World-independent local baseline (camera ~2.8m above track), so rising
   // slopes fall out of fog and descending valleys retain haze naturally.
   const fraction=({fir:.64,wal:.62,ger:.37,alp:.58,fin:.22,por:.25,sar:.20,swe:.33})[k]??.42;
   const scale=({fir:29,wal:31,ger:56,alp:35,fin:72,por:83,sar:95,swe:68})[k]??55;
   frag=frag.replace(anchor,layer+'\n'+anchor);
   frag=frag.replace(/float f=1\.-exp\(-([0-9.]+)\*dist-([0-9.]+)\*far\*far\);/,
    (_,ext,curve)=>`float layerV111=rwLayerMeanV111(2.8,2.8+ray.z,1./${scale}.);
     float factorV111=mix(1.,layerV111,${fraction});
     float f=1.-exp(-${ext}*dist*factorV111-${curve}*far*far*mix(.75,1.,layerV111));`);
   // Existing six expensive sun-depth lookups restricted to actual sunward
   // dry stages; improve forward lobe, fewer taps, same bounded ray length.
   frag=frag.replace('for(int i=0;i<6;i++){\n    float at=(float(i)+.5)/6.;',`for(int i=0;i<${lean?2:4};i++){\n    float at=(float(i)+.5)/${lean?'2.':'4.'};`)
     .replace('vis*=1./6.;',lean?'vis*=1./2.;':'vis*=1./4.;')
     .replace('phase*vis*.22*smoothstep(7.,23.,dist)','phase*vis*.30*smoothstep(7.,23.,dist)');
  }
  return [vert,frag];
 }
 return {shade};
})();
// RW_AIR_BUDGET_V111_END
'''
code=code.replace(r'\`','`').replace(r'\${','${') # template-safe python raw literal
# Insert helper before Hs function and call unique hook after other shader extensions.
rep('function Hs(r,e){',code+'\nfunction Hs(r,e){')
rep('[L,E]=rallyCentroid(x,L,E);','[L,E]=RallyAirBudgetV111.shade(x,L,E,worldMode,e["course.json"]?.stage?.typ||"fir",lowOptics||GraphicsSettings.level()<3);[L,E]=rallyCentroid(x,L,E);')
# NPCs share same density and air colour: one uniform vec4, no added sampler.
rep('uniform vec3 eye,sun,ambient,key,air,paintTint;uniform vec4 weather;', 
 'uniform vec3 eye,sun,ambient,key,air,paintTint;uniform vec4 weather,npcAirLayerV111;\n'+helper)
rep('float fog=1.-exp(-(0.0004+.009*weather.y)*length(P+(pose.xyz-eye)));rgb=mix(rgb,pow(air,vec3(2.2)),fog);',
'''vec3 airRayV111=P+(pose.xyz-eye);
 float airDistanceV111=length(airRayV111),heightV111=eye.z-npcAirLayerV111.x;
 float mfV111=0.;if(weather.y>.002)mfV111=rwLayerMeanV111(heightV111,heightV111+airRayV111.z,1./mix(34.,74.,npcAirLayerV111.y));
 float maV111=1./(1.+max(0.,heightV111+airRayV111.z*.5)/210.);
 float farV111=max(0.,airDistanceV111-54.);
 float tauV111=airDistanceV111*(mix(.00011,.00025,npcAirLayerV111.y)*(.58+.42*maV111)+.021*weather.y*mfV111+(.00215*weather.z+.0026*npcAirLayerV111.z)*(.72+.28*maV111))+farV111*min(farV111,2000.)*.000000041;
 float fog=(1.-exp(-min(18.,tauV111)))*.54;
 rgb=mix(rgb,pow(air,vec3(2.2)),fog);''')
rep("'air','paintTint','weather','npcLive'", "'air','paintTint','weather','npcAirLayerV111','npcLive'")
rep('gl.uniform3fv(u.air,w?.air||[.59,.68,.77]);','gl.uniform3fv(u.air,w?.air||[.59,.68,.77]);gl.uniform4f(u.npcAirLayerV111,w?.airBase??eye[2],w?.cover||0,w?.snow||0,0);')
out.write_text(s)
print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest(),'bytes',len(s.encode()))
patch=out.parent/'atmosphere-v111.patch'
patch.write_text(''.join(difflib.unified_diff(orig.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/dist/rally.js',tofile='b/dist/rally.js')))
print('patch',patch,patch.stat().st_size)
