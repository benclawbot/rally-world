#!/usr/bin/env python3
'''V93 cinematic tornado weather: guarded edits to existing bounded storm fields.
The physical vortex track, pressure/wind, rain, sandstorm, car and terrain assets are not replaced.'''
from pathlib import Path
import sys,hashlib,re
if len(sys.argv)!=3:raise SystemExit('usage: apply-storm.py INPUT_JS OUTPUT_JS')
src,dst=(Path(x).resolve() for x in sys.argv[1:]);assert src!=dst
s=src.read_text()
def rep(a,b):
 global s
 n=s.count(a)
 if n==1:s=s.replace(a,b,1);return
 if n==0 and '\n' in a:
  pattern=r'\n[ \t]*'.join(re.escape(line.lstrip()) for line in a.split('\n'));matches=list(re.finditer(pattern,s))
  if len(matches)==1:
   m=matches[0];s=s[:m.start()]+b+s[m.end():];return
 raise RuntimeError('anchor count '+str(n)+': '+a[:120])
# Preserve weather event phase, but explicit preview has an actual sunset
# lighting clock (17:27 at event 750 s). Standard world and sandstorm unchanged.
rep("globalThis.RallyExtremeV81Requested=typeof location!=='undefined'&&new URLSearchParams(location.search).get('extremeV81')==='1';", "globalThis.RallyExtremeV81Requested=typeof location!=='undefined'&&new URLSearchParams(location.search).get('extremeV81')==='1';\nconst RallyTornadoDuskPreviewV93=globalThis.RallyExtremeV81Requested&&new URLSearchParams(location.search).get('storm')==='tornado';")
rep('const day=((elapsed/3600)%1+1)%1,hour=(8+24*day)%24,a=(hour-12)*Math.PI/12,','const day=((elapsed/3600)%1+1)%1,hour=(8+24*day+(RallyTornadoDuskPreviewV93?4.45:0))%24,a=(hour-12)*Math.PI/12,')
# Temperature uses original meteorological clock. Preview changes optical
# time only, not the rain/snow/surface state or the vortex physical phase.
rep('-.0057*Math.max(0,elevation)+4*Math.cos(a),snowFraction=', '-.0057*Math.max(0,elevation)+4*Math.cos(((8+24*day)%24-12)*Math.PI/12),snowFraction=')
# Explicit old preview moved off the meadow onto a real tangent-aligned road.
rep("case 'tornado':return Object.freeze({name:'Tornado',x:565.8342917539507,z:1995.6616496323347,heading:2.8797932658,elapsed:750});", "case 'tornado':return Object.freeze({name:'Tornado',x:2466.2527246648415,z:-906.2411488240994,heading:-1.1427429910061864,elapsed:750});")
# Local sky illumination darkens smoothly under the storm's footprint, even
# when the distant storm is ahead beyond the force/rain influence radius.
# Only the explicit opt-in storm can use it; no changes to grip or wind.
rep('let e=sample(w.elapsed,pos),t=e.tornado.local,d=e.sandstorm.local;w.extreme=e;if(t+d<=.001)return w;', '''let e=sample(w.elapsed,pos),t=e.tornado.local,d=e.sandstorm.local;w.extreme=e;
  if(globalThis.RallyExtremeV81Requested&&e.tornado.strength>.001&&e.sandstorm.strength<=.001){
   const distance=Math.hypot((pos.x||0)-e.tornado.x,(pos.z||0)-e.tornado.z),shade=e.tornado.strength*(1-smooth(3400,6300,distance));
   if(shade>.001){
    const twilight=(1-smooth(.16,.42,w.sun[2]))*smooth(-.14,.055,w.sun[2]);
    const amber=shade*twilight;w.stormVeil=shade;
    // Under-cloud sky fill and warm distant air follow the actual dusk
    // illuminant, not a painted global tint or a headlamp setting.
    w.ambient=w.ambient.map((v,i)=>v*(1-.18*shade)*mix(1,[1.05,.89,.76][i],amber));
    w.key=w.key.map((v,i)=>v*(1-.17*shade)*mix(1,[1.13,.91,.72][i],amber));
    w.air=w.air.map((v,i)=>mix(v,[.79,.52,.34][i]*Math.max(.24,w.daylight),amber*.66));
   }
  }
  if(t+d<=.001)return w;''')
# Dark broad storm atmosphere: the existing physically located HDRI sky
# radiance supports an additional opt-in overcast page blend. This reaches
# around the finite core without sampling another volume or repainting the
# sky in screen space; the warm sun-facing horizon remains open.
rep('(w.elapsed/3600)%1,0);}', '(w.elapsed/3600)%1,w.stormVeil||0);}')
rep('dayL+=worldKey.rgb*solar;\n     L=mix(night,dayL,d);', '''dayL+=worldKey.rgb*solar;
     if(worldSkyDrift.w>.001){
       float veil=worldSkyDrift.w;
       vec3 stormPlate=textureLod(skyMap,vec2(az+.32+drift.y,(v+2.)/5.),0.).rgb;
       vec3 blueGrey=vec3(.39,.39,.45),amberGrey=vec3(.71,.42,.29);
       float rim=airPath*pow(mu,3.8);
       vec3 stormRadiance=max(vec3(.016),stormPlate*stormPlate*mix(blueGrey,amberGrey,rim)*3.65);
       float veilAmount=veil*mix(.55,.93,smoothstep(.018,.28,h))*(1.-.78*rim);
       dayL=mix(dayL,stormRadiance,veilAmount);
     }
     L=mix(night,dayL,d);''')
# Render only: visible condensation may be wider than physical near-ground
# circulation. A flared upper body and dark connected lower condensation.
rep('vec2 rwV81TornadoField(vec3 p){','vec3 rwV81TornadoField(vec3 p){ // V93 coherent condensation and separate dust chroma')
rep('float radius=R*(.43+.83*lo+1.40*hi),rn=r/radius;','float radius=R*(1.15+2.10*lo+3.45*hi),rn=r/radius;')
rep('if(h0>H+680.||groundH< -3.)return vec2(0.,1.);','if(h0>H+680.||groundH< -3.)return vec3(0.,1.,0.);')
rep('if(rn<1.45){','if(rn<1.36){')
rep('float shear=rwTorNoise(vec3(rwTorRotate(local,-rwTor4.z)*6.1,h0/R*2.1-ph*1.55));\n    float contour=rn/(.73+.47*broad+.17*shear),shell=1.-smoothstep(.50,1.17,contour);\n    float throat=smoothstep(-.012,.046,u)*(1.-smoothstep(.93,1.075,h0/H));\n    cloud=shell*throat*(.32+.68*broad)*(.63+.45*shear)*rwTor4.x;', '''// Vertically stretched advected filaments plus a loosely wound
    // helical sheath. Keep a coherent dark optical core; filament noise
    // modulates its surface instead of dissolving the entire silhouette.
    vec2 wind=rwTorRotate(local,-rwTor4.z-u*2.05);
    float vein=rwTorNoise(vec3(wind*7.2,(h0/R)*.19+wind.x*.72-wind.y*.38-ph*1.41));
    float spiral=.5+.5*sin(atan(wind.y,wind.x+.00001)*3.+u*10.+rwTor4.z*2.+broad*2.1);
    float shear=mix(vein,spiral,.028);
    float contour=rn/(.83+.24*broad+.23*shear);
    float body=1.-smoothstep(.40,.98,contour),sheath=1.-smoothstep(.68,1.24,contour);
    float throat=smoothstep(-.016,.031,u)*(1.-smoothstep(1.015,1.105,h0/H));
    cloud=(.91*body+.45*sheath)*throat*(.83+.25*broad)*(.88+.21*shear)*rwTor4.x;''')
rep('if(groundH<R*1.88&&length(xy)<R*3.20){\n    vec2 g=rwTorRotate(xy/(R*1.3),-rwTor4.w);\n    float groundNoise=rwTorNoise(vec3(g*2.4,groundH/R*.89-ph*.51+11.)),baseHeight=R*(.49+.92*groundNoise);\n    float skirt=(1.-smoothstep(.91,3.03,length(xy)/R+.36*(groundNoise-.5)))*(1.-smoothstep(.12*R,baseHeight+R*.15,groundH))*smoothstep(-2.,4.,groundH);\n    dust=rwTor4.y*skirt*(.38+.62*groundNoise);', '''if(groundH<R*2.75&&length(xy)<R*6.45){
    vec2 g=rwTorRotate(xy/(R*2.1),-rwTor4.w);
    float groundNoise=rwTorNoise(vec3(g*2.7,groundH/R*.96-ph*.51+11.)),baseHeight=R*(.68+1.32*groundNoise);
    float skirt=(1.-smoothstep(1.60,6.12,length(xy)/R+.66*(groundNoise-.5)))*(1.-smoothstep(.13*R,baseHeight+R*.26,groundH))*smoothstep(-2.,4.,groundH);
    float lift=.72+.28*sin(atan(g.y,g.x+.00001)*3.-groundH/R*2.6+groundNoise*4.);
    dust=rwTor4.y*skirt*(.66+.86*groundNoise)*lift;''')
# Thick flared rotating wall cloud merges into a layered parent canopy.
rep('if(h0>H*.80){\n    vec2 head=xy-rwTor1.zw;\n    vec2 w=rwTorRotate(head,-rwTor3.z*.35)/vec2(R*4.85,R*3.90);','if(h0>H*.56){\n    vec2 head=xy-rwTor1.zw;\n    vec2 w=rwTorRotate(head,-rwTor3.z*.35)/vec2(R*9.30,R*6.90);')
rep('float rim=1.-smoothstep(.54,1.16,lobed);','float rim=1.-smoothstep(.58,1.20,lobed);')
rep('float lower=-H*.145+H*.115*wr+(n-.5)*R*.56;\n     float upper=clamp(R*1.85+(fold-.4)*R*.65,82.,178.);\n     float cap=smoothstep(lower-18.,lower+36.,v)*(1.-smoothstep(upper*.62,upper,v));\n     wall=rim*cap*(.48+.52*n)*(.79+.22*fold)*rwTor4.x;', '''float lower=-H*.354+H*.207*wr+(n-.5)*R*.81;
     float upper=clamp(R*2.4+(fold-.4)*R*.94,100.,238.);
     float cap=smoothstep(lower-18.,lower+42.,v)*(1.-smoothstep(upper*.65,upper,v));
     float roll=.93+.07*sin(atan(w.y,w.x+.00001)*3.+wr*8.+v/R*1.7+fold*2.-ph*.28);
     wall=rim*cap*(.68+.46*n)*(.74+.34*fold)*roll*rwTor4.x;''')
rep('if(h0>H*.88){','if(h0>H*.58){')
rep('float lower=-R*.53+R*.22*(n-.5)-R*.38*nearCore;', 'float lower=-H*.340+R*.67*(n-.5)-R*.71*nearCore;')
rep('float lobes=(.31+.69*n)*(.65+.42*fold);\n      deck=rim*vertical*lobes*rwTor4.x;', '''// Streaks roll laterally through the broad parent cloud, retaining
      // broken dark bands interleaved with more transmissive ridges.
      float roll=.93+.07*sin(g.x*.93+g.y*.58+v/R*.80+fold*3.-ph*.19);
      float lobes=(.50+.67*n)*(.62+.52*fold)*roll;
      deck=rim*vertical*lobes*rwTor4.x;''')
rep('float extinction=strength*(.038*cloudMatter+.020*dust);\n   float shade=clamp(1.-strength*(.43*cloudMatter+.37*dust+.18*wall+.37*deck),.21,1.);\n   return vec2(max(0.,extinction),shade);', '''float extinction=strength*(.024*cloudMatter+.028*dust);
   float coreShadow=1.-smoothstep(.42,1.05,rn);float shade=clamp(1.-strength*(.29*cloudMatter+.58*cloud*coreShadow+.40*dust+.22*wall+.25*deck),.10,1.);
   return vec3(max(0.,extinction),shade,clamp(dust/(cloudMatter+dust+.001),0.,1.));''')
# The baked phase curve is bounded in event time (<=236 rad). Keep its
# continuous angle for fractional-speed upper-cloud rolls; wrapping before
# a .35 or .11 rotation factor caused discontinuous wall/deck movement.
rep('for(let k=0;k<3;k++)s.phase[k]=period(mix(aq[i+k],aq[j+k],f));','for(let k=0;k<3;k++)s.phase[k]=mix(aq[i+k],aq[j+k],f);')
# Eliminate conspicuous horizontal banding: move the noise through an oblique 3D basis and retain a vertically coherent core.
rep('float n0=rwTorNoise(vec3(f0*2.3,h0/R*.51-ph)),n1=rwTorNoise(vec3(f1*3.1,h0/R*.63-ph*.85+8.));broad=mix(n0,n1,lo);','float z=h0/R*.24;float n0=rwTorNoise(vec3(f0*2.3,z+f0.x*.7-f0.y*.5-ph)),n1=rwTorNoise(vec3(f1*3.1,z-f1.x*.6+f1.y*.85-ph*.85+8.));broad=mix(n0,n1,lo);')
rep('float n1=rwTorNoise(vec3(f1*3.1,h0/R*.63-ph*.85+8.)),n2=rwTorNoise(vec3(f2*2.2,h0/R*.57-ph*.72+21.));broad=mix(n1,n2,hi);','float z=h0/R*.24;float n1=rwTorNoise(vec3(f1*3.1,z-f1.x*.6+f1.y*.85-ph*.85+8.)),n2=rwTorNoise(vec3(f2*2.2,z+f2.x*.5+f2.y*.6-ph*.72+21.));broad=mix(n1,n2,hi);')
# Concentrate quadrature in the centre of the optical interval, where visible condensation lies.
# Identical sample count and unchanged haboob march. Weight actual cell widths, so extinction stays conserved.
rep('vec3 p=stormEye.xyz+rd*(r.x+(float(i)+.5)*st);','''float w=st,dist=r.x+(float(i)+.5)*st;
   if(which==1){
    float a=2.*float(i)/float(steps)-1.,b=2.*float(i+1)/float(steps)-1.;
    a=.5+.5*a*(.55+.45*abs(a));b=.5+.5*b*(.55+.45*abs(b));
    w=(b-a)*(r.y-r.x);dist=r.x+(a+b)*.5*(r.y-r.x);
   }
   vec3 p=stormEye.xyz+rd*dist;''')
rep('float a=1.-exp(-sigma*st);','float a=1.-exp(-sigma*w);')
# Existing bounded compositor: same 24/20 hard cap and 2 passes. Tight lower
# interval broadened to include new dust envelope, cloud split moved lower.
rep('vec2 field=which==1?rwV81TornadoField(p):rwV81HaboobField(p);','vec3 torField=which==1?rwV81TornadoField(p):vec3(0.);\n    vec2 field=which==1?torField.xy:rwV81HaboobField(p);')
rep('float diffuse=(.095+.32*keyT*keyT)*clamp(energy/.82,.025,1.);\n     diffuse*=mix(.90,1.10,clamp(phase/3.4,0.,1.));\n     lit=scatter.rgb*diffuse*mix(vec3(1.),hue,.43);', '''float diffuse=(.018+.25*keyT*keyT)*clamp(energy/.72,.045,1.);
     float back=clamp(phase/3.4,0.,1.);
     diffuse*=mix(.91,1.10,back);
     vec3 condensation=scatter.rgb*mix(vec3(1.),hue,.31);
     vec3 litter=vec3(.61,.39,.22)*mix(vec3(1.),hue,.48);
     lit=mix(condensation,litter,torField.z)*diffuse;
     // Bounded single-scatter sheen along the translucent backlit edge.
     // The optically thick center remains graphite rather than black smoke.
     lit+=stormKey.rgb*pow(keyT,4.)*(.105*back)*mix(1.,.58,torField.z);''')
rep('float span=rwTor1.x*3.25+length(rwTor1.zw)+length(rwTor2.xy)+16.;\n   float splitZ=rwTor0.z+.80*rwTor0.w;', 'float span=rwTor1.x*7.20+length(rwTor1.zw)+length(rwTor2.xy)+16.;\n   float splitZ=rwTor0.z+.66*rwTor0.w;')
# Smoothly share the fixed ray budget by the actual clipped interval lengths.
# A vanishing upper interval must not abruptly take 36% of the lower samples.
rep('if(lower&&upper){int n=max(1,int(float(steps)*.64));if(a.x<=b.x)', 'if(lower&&upper){float below=max(.001,a.y-a.x),above=max(.001,b.y-b.x);int n=clamp(int(floor(float(steps)*(2.7*below)/(2.7*below+above)+.5)),1,steps-1);if(a.x<=b.x)')
# A framing preset only in the explicitly selected tornado preview. It uses
# existing camera controls and does not change/save a normal-drive setting.
rep('for(const view of Object.keys(cameraTunings)){try{cameraTunings[view]=cameraNormalize(view,JSON.parse(localStorage.getItem(cameraStorage[view])||"{}"))}catch{}}', 'for(const view of Object.keys(cameraTunings)){try{cameraTunings[view]=cameraNormalize(view,JSON.parse(localStorage.getItem(cameraStorage[view])||"{}"))}catch{}}\nif(RallyStormPreviewV81?.name==="Tornado")cameraTunings.chase=RallyStage.normalizeChase({pitch:-.10,distance:1.25}); // V93 preview framing')
dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(s);print(hashlib.sha256(src.read_bytes()).hexdigest(),'->',hashlib.sha256(dst.read_bytes()).hexdigest())
