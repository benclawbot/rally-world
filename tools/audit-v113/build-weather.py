from pathlib import Path
import sys,difflib,hashlib
src=Path(sys.argv[1]); out=Path(sys.argv[2]); old=src.read_text();s=old
def rep(a,b):
 global s
 if s.count(a)!=1: raise ValueError(f'anchor {a[:120]} count {s.count(a)}')
 s=s.replace(a,b)
# Existing vec4 unused slots permit temperature without extra texture/uniform.
rep("put('worldSnow',[w.snowCover,w.standingWater||0,0,0]);","put('worldSnow',[w.snowCover,w.standingWater||0,Number.isFinite(w.temperature)?w.temperature:0,0]);")
# Shared stable metre-space snow facies: wheel lanes, refreeze and soft mud debris,
# only along roads with snow cover. Reuse already sampled grain, scan and masks.
winter=r'''
// WINTER_MATERIAL_V113: packed/glazed contact lanes, grey slush, dirty raised edge.
// All grain is sampled by existing road shader; no additional sampler or pass.
vec4 rwWinterRoadV113(vec3 base,float cover,float natural,float wet,float temp,
 vec2 route,float width,float chip,float wear,float pixelWidth,float apron,bool verge){
 float intensity=max(natural,smoothstep(.035,.88,cover));
 if(intensity<.003)return vec4(base,0.);
 float lateral=abs(route.x),side=sign(route.x);
 float drift=.19*sin(route.y*.071+side*1.5+.8*sin(route.y*.023))+.09*sin(route.y*.199+side*.9);
 float bend=.31*sin(route.y*.029+side*1.5)+drift+.27*(wear-.5)+.19*(chip-.5);
 float lane=abs(lateral-width*.51-bend)-(.79+.07*sin(route.y*.172+side));
 // Repeated traffic takes different lines and interrupted stretches of
 // loose snow soften the tracks. The distance-filtered bed breaks into
 // compact patches instead of four uninterrupted painted blue stripes.
 float continuity=.52+.48*smoothstep(.23,.75,.49*wear+.27*chip+.24*sin(route.y*.071+side*1.7));
 float bed=(1.-smoothstep(.13,.49+pixelWidth*.65+.18*wear,abs(lane)))*apron*continuity;
 float shoulder=smoothstep(width*.77,width*1.01,lateral+.19*(wear-.5));
 float powder=smoothstep(.12,.83,.42+.52*wear+.32*(chip-.5)+.32*shoulder-.61*bed);
 float thaw=clamp(.24+.18*temp+.71*wet,0.,1.);
 float freeze=1.-smoothstep(-3.2,1.7,temp);
 float slush=bed*smoothstep(.27,.79,.63*wear+.37*chip+.28*thaw)*(.22+.78*thaw);
 float glaze=bed*freeze*(1.-.74*slush)*smoothstep(.23,.74,.49*wear+.51*chip);
 vec3 fresh=vec3(.86,.91,.95)*(.91+.20*chip+.08*(wear-.5));
 vec3 compressed=mix(vec3(.59,.65,.69),vec3(.79,.83,.86),.20+.73*wear);
 vec3 ice=mix(vec3(.41,.50,.57),vec3(.68,.75,.80),chip);
 vec3 dirty=mix(vec3(.275,.238,.195),vec3(.57,.55,.51),wear)*(.86+.28*chip);
 vec3 snowy=mix(compressed,fresh,powder);
 snowy=mix(snowy,ice,glaze*.75);
 snowy=mix(snowy,dirty,slush*.84);
 // Plough throws contaminated grey/brown clods toward the bank, not an
 // evenly white verge. Coherent broken lobes are strongest near road edge.
 if(verge){float reach=1.-smoothstep(width+.24,width+2.00,lateral);
  float gritBand=reach*smoothstep(.23,.70,.59*wear+.41*chip);
  snowy=mix(fresh,mix(compressed,dirty,.31+.26*thaw),gritBand*.77);
  glaze*=.04;
 }
 float deposited=clamp(intensity*(.66+.34*powder)+natural*.21,0.,1.);
 return vec4(mix(base,snowy,deposited),intensity*glaze);
}
'''
rep('vec3 landDepositedSnow(vec3 base,vec3 normal,vec3 position,float cover,float already){',winter+'\nvec3 landDepositedSnow(vec3 base,vec3 normal,vec3 position,float cover,float already){')
# Full world road, just after existing normalized material and marking blend.
rep('c=mix(c,vec3(.84,.83,.76)*(.85+.23*fine.g),max(lane,side)*wear*(.75+.24*fine.g)*float(!verge));\n }else if(tag==59)', '''c=mix(c,vec3(.84,.83,.76)*(.85+.23*fine.g),max(lane,side)*wear*(.75+.24*fine.g)*float(!verge));
 float winterBase=clamp((worldRoadB.y+worldRoadB.z)/total,0.,1.);
 if(max(winterBase,worldSnow.x)>.003){
  vec4 winter=rwWinterRoadV113(c,worldSnow.x,winterBase,worldSky.y,worldSnow.z,route,halfWidth,fine.g,variation,aa,apron,verge);
  c=winter.rgb;landRoughness=mix(landRoughness,.26,winter.a*.85);landWetness=max(landWetness,winter.a*.53);
  n=normalize(mix(n,normalize(N),winter.a*.48));
 }
 }else if(tag==59)''')
# Remove old uniform RGB blanket after full road helper.
rep('else{c=mix(c,vec3(.75,.80,.86),worldSnow.x*.54);}', 'else{/* winter facies already integrated into road layer */}')
# Lean world: same material across all graphics tiers before existing light.
rep('c=mix(c,vec3(.89,.86,.77)*(.81+.31*aggregate),asphalt*line*clamp(C.b,0.,1.)/(1.+aa*2.));\n }\n}\nif(tag==2', '''c=mix(c,vec3(.89,.86,.77)*(.81+.31*aggregate),asphalt*line*clamp(C.b,0.,1.)/(1.+aa*2.));
 }
 float winterBase=clamp(worldRoadB.y+worldRoadB.z,0.,1.);
 if(max(winterBase,worldSnow.x)>.003){
  vec4 winter=rwWinterRoadV113(c,worldSnow.x,winterBase,worldSky.y,worldSnow.z,vec2(across,uv.y),scale,chip,wearMask,aa,step(0.,C.r),tag>=57);
  c=winter.rgb;n=normalize(mix(n,normalize(N),winter.a*.48));
#ifdef RW_NEAR_SCANS_V85
  rwRoughV85=mix(rwRoughV85,.26,winter.a*.88);
#endif
 }
}
if(tag==2''')
# WRC Sweden/Monte Carlo: layered wet dirty facies using existing scan channels,
# no new texture. Selective polish retains loose snow ridges.
rep('water=.025+.164*groove+.18*C.g;\n  smoothFilm=.43+.35*C.g;', '''float slushV113=groove*smoothstep(.30,.76,.54*large.r+.35*rough.g+.22*fine.g)*(.35+.65*C.g);
  float glazeV113=groove*smoothstep(.36,.77,.62*C.g+.33*rough.b+.18*large.g)*(1.-.70*slushV113);
  float churnV113=smoothstep(.59,.83,.57*large.g+.43*rough.r)*(1.-smoothstep(.23,.58,band))*groove;
  vec3 brownV113=mix(vec3(.36,.31,.26),vec3(.58,.55,.49),rough.g);
  c=mix(c,brownV113*(.89+.19*grain),slushV113*.66+churnV113*.18);
  c=mix(c,vec3(.47,.58,.65)*(.87+.25*rough.g),glazeV113*.31);
  water=.025+.134*groove+.15*C.g+.19*glazeV113+.09*slushV113;
  smoothFilm=.35+.22*C.g+.39*glazeV113+.18*slushV113;''')
rep('water=.045+.192*ice+.122*dirty*layerMask;\n  smoothFilm=.26+.48*ice;', '''float frozenV113=ice*smoothstep(.25,.78,.58*large.g+.42*rough.b)*(.32+.68*groovePlaceholderV113);
  float slushV113=layerMask*dirty*smoothstep(.35,.79,.45*rough.r+.55*large.b);
  c=mix(c,vec3(.39,.355,.31)*(.84+.32*grain),slushV113*.38);
  c=mix(c,vec3(.43,.54,.64)*(.82+.30*grain),frozenV113*.23);
  water=.045+.156*ice+.122*dirty*layerMask+.13*frozenV113+.10*slushV113;
  smoothFilm=.23+.40*ice+.28*frozenV113;'''.replace('groovePlaceholderV113','rut'))
rep('c*=.852+.153*smoothstep(.0,1.23,uv.x)+.074*(gr.r-.5);','''c*=.852+.153*smoothstep(.0,1.23,uv.x)+.074*(gr.r-.5);
   // Ploughed banks have a low dirty face and loose clean cap. Coherent
   // chunks use existing surface scans, not random charcoal speckles.
   float bankFaceV113=(1.-smoothstep(.72,2.80,abs(uv.x)))*
      smoothstep(.25,.76,.47*gr.g+.33*grain.r+.20*detailLum);
   float greyClodV113=smoothstep(.32,.72,.63*detailLum+.37*soilLum);
   vec3 dirtyCryoV113=mix(vec3(.39,.37,.34),vec3(.72,.77,.80),greyClodV113);
   c=mix(c,dirtyCryoV113*(.84+.21*grain.g),bankFaceV113*.51);''')
# Rolling tracks: identify actual surface per frame, stamp packing works without
# new attribute: discrete material held constant per triangle, fade unchanged.
rep('float a=mark.z*mask*clamp(.25+1.47*grain.r,.0,1.15)*tread;\n   pixel=vec4(.086,.067,.052,a);','''float style=floor(mark.z*.5),force=mark.z-style*2.;
   float a=force*mask*clamp(.25+1.47*grain.r,.0,1.15)*tread;
   vec3 pigment=vec3(.086,.067,.052);
   if(style>.5){float core=1.-smoothstep(.56,.85,l);
    float shoulder=smoothstep(.52,.72,l)*(1.-smoothstep(.77,.99,l));
    // Contact pressure compacts snow, leaving displaced pale side ridges.
    // Tight staggered tread blocks are visible only when resolved.
    float treadV113=1.-.30*smoothstep(.29,.77,lug)*(1.-smoothstep(.07,.24,fwidth(mark.y)*53.));
    pigment=style<1.5?mix(vec3(.42,.50,.55),vec3(.82,.89,.92),shoulder):
      style<2.5?mix(vec3(.22,.19,.16),vec3(.60,.63,.63),shoulder):
      style<3.5?vec3(.18,.133,.10):mix(vec3(.26,.37,.45),vec3(.65,.75,.80),shoulder);
    a=force*(core*.73*treadV113+shoulder*.48)*(.57+.63*grain.g);
   }
   pixel=vec4(pigment,a);''')
rep('const gravel=k==="fin"||k==="sar"||(k==="por"&&v.rough>.57);\n  const imprint=gravel?.207:k==="swe"?.26:k==="wal"?.193:k==="alp"?.066:0;', '''const surface=v.worldMaterial?.typ||k,weather=x.weather;
  const muddy=(weather?.wetness||0)>.18 || surface==="wal"||surface==="fir";
  const winter=surface==="swe"||surface==="alp"&&v.grip<.65||(weather?.snowCover||0)>.13;
  const gravel=surface==="fin"||surface==="sar"||(surface==="por"&&v.rough>.57);
  const style=winter?((weather?.temperature??-5)>-.9&&muddy?2:v.grip<.49?4:1):gravel&&muddy||surface==="wal"?3:0;
  const imprint=style===1?.43:style===2?.38:style===4?.30:style===3?.30:gravel?.207:surface==="alp"?.066:0;''')
rep('previous.push({t:x.t,hub:v.pivots,force,travel:(last?.travel||0)+step,touch:v.grounded,','previous.push({t:x.t,hub:v.pivots,force,style,travel:(last?.travel||0)+step,touch:v.grounded,')
rep('vertices[n++]=sample.force*fade;','vertices[n++]=b.style*2+sample.force*fade;')
# Classification respects actual world precipitation/standing water and loose
# ground, not just stage family. Mixed dirty liquid/snow retains material type.
rep('function sprayMaterial(k,v){','function sprayMaterial(k,v,w){')
rep('if(v.ford)return {kind:"water",material:2,rgb:[.69,.73,.70],base:1.52,life:1.12,rise:3.85,growth:.72,alpha:.54,grit:3,depth:v.sprayDepth??.15};','''if(v.ford)return {kind:"water",material:2,rgb:[.69,.73,.70],base:1.52,life:1.12,rise:3.85,growth:.72,alpha:.54,grit:3,depth:v.sprayDepth??.15};
 const wetness=Math.max(w?.wetness||0,v.worldMaterial?.wet||0),cover=Math.max(w?.snowCover||0,v.worldMaterial?.snow||0),rain=w?.rain||0;
 const loose=v.rough>.48||off>.17,thaw=(w?.temperature??-5)>-1.5;
 // Dynamic wet gravel must emit damp mineral droplets, not amber dry dust.
 // Falling snow and accumulation stay separate; thawed deep snow is slush.
 if(w&&cover>.105&&thaw&&wetness>.14)
   return {kind:"slush",material:1,rgb:[.64,.67,.68],base:.78+cover*.46,life:.92,rise:1.65,growth:.69,alpha:.42,grit:2,depth:.024+cover*.054};
 if(w&&cover>.105)
   return {kind:"snow",material:1,rgb:[.87,.92,.97],base:.54+cover*.77,life:1.48,rise:1.84,growth:1.06,alpha:.45,grit:2,depth:.025+cover*.061};
 if(w&&loose&&wetness>.12)
   return {kind:"mud",liquid:true,material:3,rgb:[.49,.41,.31],base:.65+wetness*.79,life:1.16,rise:1.77,growth:.71,alpha:.40,grit:3,depth:.019+wetness*.061};
 if(w&&(wetness>.17||rain>.14)&&!loose)
   return {kind:"water",material:2,rgb:[.70,.77,.80],base:.48+wetness*.76,life:.91,rise:1.48,growth:.74,alpha:.37,grit:3,depth:.009+wetness*.04};''')
# Stage wet gravel still emits liquid plus solid wet aggregate, independent of dynamic World.
rep('if(k==="wal"||k==="fir")return {kind:"mud",material:3,rgb:[.40,.32,.235],base:.88,life:.94,rise:1.32,growth:.49,alpha:.25,grit:1,depth:.04+off*.045};',
'if(k==="wal"||k==="fir")return {kind:"mud",liquid:true,material:3,rgb:[.45,.36,.27],base:.96,life:1.02,rise:1.64,growth:.62,alpha:.36,grit:3,depth:.04+off*.045};')
rep('if(material.kind==="mud")return {rgb:[.49,.415,.31],life:1.04,rise:1.45,growth:.86,alpha:.35};',
'if(material.kind==="mud")return material.liquid?{rgb:[.63,.61,.56],life:1.15,rise:1.79,growth:.91,alpha:.46}:{rgb:[.49,.415,.31],life:1.04,rise:1.45,growth:.86,alpha:.35};')
rep('rgb:(legacy?old.rgb:material.rgb).map(c=>c*shade*grainShade),floor};','rgb:(legacy?old.rgb:cloud&&mud&&wet?[.60,.57,.51]:material.rgb).map(c=>c*shade*grainShade),floor};')
rep('if(material.kind==="snow")return k==="swe"?','if(material.kind==="slush")return {rgb:[.70,.72,.73],life:1.04,rise:1.62,growth:.86,alpha:.40};\n  if(material.kind==="snow")return k==="swe"?')
rep('const v=x.vehicle,material=sprayMaterial(v.worldMaterial?.typ||k,v),wet=material.kind==="water",snow=material.kind==="snow",mud=material.kind==="mud",old=oldVolume(material,v);', '''const v=x.vehicle,material=sprayMaterial(v.worldMaterial?.typ||k,v,x.weather),wet=material.kind==="water"||material.liquid||material.kind==="slush",snow=material.kind==="snow"||material.kind==="slush",mud=material.kind==="mud",old=oldVolume(material,v);
  const wetSnow=wet&&snow;''')
# Backward spray relative to actual travelling tyre. Longitudinal inertia
# retained by fragments; broad plume attaches to old ground contact and trails.
rep('const inherited=legacy?.16:cloud?.25:wet?.43:.40;','const inherited=legacy?.10:cloud?.18:wet?.38:.40;')
rep('const type=legacy?5:cloud?0:wet&&deep>.22&&rand()<.23?4:material.grit;', 'const type=legacy?5:cloud?0:wetSnow&&rand()<.54?2:mud&&wet&&rand()<.32?1:wet&&deep>.14&&rand()<(mud?.32:.26)?4:wetSnow?3:material.grit;')
rep('const period=(v.ford?(small?.068:.051):snow?(small?.065:.047):(small?.051:.039));','const period=(v.ford?(small?.068:.051):snow?(small?.055:.040):wet?(small?.050:.036):(small?.051:.039));')
rep('aspect=.76;drag=wet?1.78:snow?1.12:.83;grav=wet?1.62:snow?.67:.42;','aspect=wet||snow?1.32+.24*speed:.76;drag=wet?1.78:snow?1.12:.83;grav=wet?1.62:snow?.67:.42;')
rep('aspect=.68+.45*r2;drag=wet?3.0:snow?1.48:1.16;','aspect=wet||snow?1.12+.59*r2+.18*speed:.68+.45*r2;drag=wet?3.0:snow?1.48:1.16;')
rep('const angle=Math.atan2(yy,xx)+(!p.cloud&&p.type<3?p.seed*6.283+p.spin*t:p.cloud?p.spin*t*.12:0);','''// The quad long axis is aligned to actual projected velocity. Its
   // camera basis and countersteer direction are unchanged.
   const angle=Math.atan2(yy,xx)+(!p.cloud&&p.type<3?p.seed*6.283+p.spin*t:p.cloud?p.spin*t*.10:0);''')
out.write_text(s); print('source',hashlib.sha256(src.read_bytes()).hexdigest(),'candidate',hashlib.sha256(out.read_bytes()).hexdigest())
patch=out.parent/'weather-surfaces-v113.patch';patch.write_text(''.join(difflib.unified_diff(old.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/dist/rally.js',tofile='b/dist/rally.js')));print(patch,patch.stat().st_size)
