"""V109 adds the source-authored DEKZTRAX Supra only to Open World."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).resolve().parents[2]; D=ROOT/'dist';m=json.loads((ROOT/'docs/audit-v109/supra-model.json').read_text());v=m['meta'];p=m['paint'];low=m['low']
base=D/'rally-d08dc741a876bd55.js';s=base.read_text();h=subprocess.check_output(['git','show','HEAD:dist/index.html'],cwd=ROOT,text=True)
def js(a):return json.dumps(a,separators=(',',':'),ensure_ascii=False)
def swap(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:100])
 s=s.replace(a,b,1)
def objadd(prefix,key,value):
 global s
 pos=s.index(prefix)+len(prefix);s=s[:pos]+js(key)+':'+js(value)+','+s[pos:]
# Existing fleet is Open World conditional, so no WRC menu or vehicle choices change.
objadd('const streetFleet={','supra',v)
objadd('const rallyCarPackBytesV96={',v['file'],m['meshBytes'])
swap('ferrari:{ref:350,gears:', "supra:{ref:250,gears:[0,56,88,125,169,215,259],scale:7000/8900,aero:.00055,wheelPower:134,launchAccel:6.2,firstForce:13.2},\n ferrari:{ref:350,gears:")
# Tuned-car exact performance is unknown; explicitly identify baseline road estimate.
bounds=m['bounds'];dims=[v['width']/2,bounds[1][1],-bounds[0][1],v['height']]
swap(" ['ferrari',1500,20,150,1,[1.1895,2.35,2.35,1.229],'restyled LaFerrari concept running estimate']", " ['supra',1550,20,150,1,"+js(dims)+",'A80 tuned widebody gameplay estimate; not measured'],\n ['ferrari',1500,20,150,1,[1.1895,2.35,2.35,1.229],'restyled LaFerrari concept running estimate']")
swap('const worldCarIds=["works","i20","gr","a3","bmw","ferrari"];','const worldCarIds=["works","i20","gr","a3","bmw","ferrari","supra"];')
swap('bmw:[1.10,.97,1.07,1.10],ferrari:[1.26,1.02,1.09,1.02]','bmw:[1.10,.97,1.07,1.10],ferrari:[1.26,1.02,1.09,1.02],supra:[1.06,1.025,1.01,1.03]')
swap('bmw:[.52,.44,.62],ferrari:[.41,.36,.58]','bmw:[.52,.44,.62],ferrari:[.41,.36,.58],supra:[.53,.40,.63]')
swap('const rwd=RallyStage.sedan.id==="bmw"||RallyStage.sedan.id==="ferrari";','const rwd=["bmw","ferrari","supra"].includes(RallyStage.sedan.id);')
swap('const streetCockpit=id=>id==="bmw"||id==="ferrari";','const streetCockpit=id=>id==="bmw"||id==="ferrari"||id==="supra";')
swap('const x=s*(sedan.track??.785),y=row*(sedan.half??1.275),r=sedan.radius??.339;', '''const joint=(row>0?2:0)+(s>0?1:0),center=sedan.wheelCenters?.[joint],wheelR=sedan.wheelRadii?.[joint];
  const x=center?.[0]??s*(sedan.track??.785),y=center?.[1]??row*(sedan.half??1.275),r=center?.[2]??sedan.radius??.339;''')
swap('const dz=car.airborne?-Math.min(.097,.046+air*.21):clamp(ground+r-world.z,-.116,.14);','const dz=car.airborne?-Math.min(.097,.046+air*.21):clamp(ground+(wheelR??r)-world.z,-.116,.14);')
swap('pivots.push([world.x,world.y,world.z+dz-r]);','pivots.push([world.x,world.y,world.z+dz-(wheelR??r)]);')
# Atlas repeat with explicit unwrapped derivatives. New roles 23-28 are only
# assigned to the Supra. Existing material interpretation is untouched.
rects=m['atlasRoles']
def f(x):return f'{x:.10f}'
sampler='vec4 supraTexture(int part,vec2 uv,sampler2D atlas,vec3 base){\n'
for k,r in rects.items():
 sampler+=' if(part=='+k+'){vec2 o=vec2('+','.join(map(f,r[:2]))+'),z=vec2('+','.join(map(f,r[2:]))+');return textureGrad(atlas,o+fract(uv)*z,dFdx(uv)*z,dFdy(uv)*z);}\n'
sampler+=' return vec4(base,1.);\n}'
# vehicleFS template: append helper just before main (targeted fragment by source).
start=s.index('function vehicleFS(');end=s.index('\nconst RallyChassisV90=',start)
part=s[start:end]
a='void main(){\n vec3 V=normalize(eye.xyz-P),n=normalize(N);'
assert part.count(a)==1
part=part.replace(a,'${id==="supra"?`'+sampler+'`:""}\n'+a)
a='vec4 sampledPaint=(part==17'
i=part.index(a); e=part.index(';',i)+1
part=part[:i]+'vec4 sampledPaint=${id==="supra"?"supraTexture(part,paintUV,livery,C)":`'+part[i+len('vec4 sampledPaint='):e-1]+'`};'+part[e:]
# No nested interpolation in template? The original expression contains ${id...}
# and is evaluated in the inner template literal, preserving legacy expansion.
part=part.replace('bool paint=part==17||part==0||part==12||part==13;', 'bool paint=part==17||part==0||part==12||part==13${id==="supra"?"||part==23":""};')
part=part.replace('bool metal=part==3||part==14||wheelAlloy||wheelRotor;', 'bool metal=part==3||part==14||wheelAlloy||wheelRotor${id==="supra"?"||part==24||part==25||part==28":""};')
part=part.replace('float metalness=wheelAlloy?', 'float metalness=wheelAlloy?')
part=part.replace('vec3 dirt=mix(', '${id==="supra"?`if(part==17){rough=mix(.18,.36,mud);metalness=.20;}if(part==23){rough=.18;metalness=0.;}if(part==24||part==25){rough=.34;metalness=.68;}if(part==26){rough=.79;metalness=0.;}if(part==27){rough=.24;metalness=.30;}if(part==28){rough=.40;metalness=.64;}`:""}\n vec3 dirt=mix(')
# Original actual lamp face geometry, not fabricated bulbs.
part=part.replace('if(playerLampPower.x>.001){','${id==="supra"?`if(part==29)col+=vec3(2.15,.006,.34)+stop*vec3(1.4,.01,.12);if(part==30)col+=vec3(.92,.008,.012);if(part==31)col+=vec3(.95,1.25,1.31)*(.48+playerLampPower.x*2.3);if(glass&&rest.y<-1.75)alpha=.35;else if(glass)alpha=.56+.20*pow(1.-nV,3.);`:""}\n if(playerLampPower.x>.001){')
assert 'supraTexture' in part
s=s[:start]+part+s[end:]
# Studio garage shader uses hasPaint=3 for this source atlas only.
start=s.index('const studioFS=') if 'const studioFS=' in s else s.index('const studioFragment=')
end=s.index('const studioDepthVS=',start)
part=s[start:end];assert part.count('void main(){')==1
part=part.replace('void main(){',sampler+'\nvoid main(){')
part=part.replace('vec4 sampledPaint=(part==17','vec4 sampledPaint=hasPaint==3?supraTexture(part,st,paint,C):(part==17')
part=part.replace('bool paintLike=part==0||part==12||part==13||part==17;', 'bool paintLike=part==0||part==12||part==13||part==17||(hasPaint==3&&part==23);')
part=part.replace('bool metal=part==3||part==14||part==5||wheelAlloy||wheelRotor;','bool metal=part==3||part==14||part==5||wheelAlloy||wheelRotor||(hasPaint==3&&(part==24||part==25||part==28));')
part=part.replace('vec3 albedo=linearColour(tint),f0=', 'if(hasPaint==3){if(part==17){rough=.18;metalness=.20;}if(part==23){rough=.18;metalness=0.;}if(part==24||part==25){rough=.34;metalness=.68;}if(part==26){rough=.79;metalness=0.;}if(part==27){rough=.24;metalness=.30;}if(part==28){rough=.40;metalness=.64;}}\n vec3 albedo=linearColour(tint),f0=')
part=part.replace('pixel=vec4(displayColour(col),alpha);return;','if(hasPaint==3)alpha=P.y<-1.75?.35:.56+.20*pow(1.-nV,3.);pixel=vec4(displayColour(col),alpha);return;')
part=part.replace('pixel=vec4(displayColour(col),1.);','if(hasPaint==3){if(part==29)col+=vec3(2.15,.006,.34);if(part==30)col+=vec3(.92,.008,.012);if(part==31)col+=vec3(.60,.82,.91);}\n pixel=vec4(displayColour(col),1.);')
s=s[:start]+part+s[end:]
swap('model===RallyStage.fleet.works?2:model.paint?1:0','model===RallyStage.fleet.works?2:model.id==="supra"?3:model.paint?1:0')
# Correct Low / normal texture verification using actual package SHA/bytes.
objadd('const lowTextureTierV69=Object.freeze({',v['paint'],{'file':low['file'],'size':[low['size'],low['size']]})
objadd('const garageIdentity={','supra',{'mesh':v['sha256'],'paint':p['sha'],'thumb':m['thumb']['file'],'thumbSha':m['thumb']['sha']})
swap('const garagePaintV101=Object.freeze({','const garagePaintV101=Object.freeze({\n supra:'+js({**{k:p[k] for k in ['file','bytes','size']},'mesh':v['sha256'],'paint':p['sha'],'low':low})+',')
# Missing recorded audio is not requested. Native synthesized engine remains.
swap('if(isCar&&name!==this.car)return;','if(isCar&&(name!==this.car||name==="supra"))return;')
swap('["ferrari","LaFerrari concept","Street · Hypercar","High-performance road car with sharp response. Shared rally cockpit."]);','["ferrari","LaFerrari concept","Street · Hypercar","High-performance road car with sharp response. Shared rally cockpit."],["supra","Toyota Supra DEKZTRAX #34","Street · RWD","Original TRINIKZ widebody and livery. Shared rally cockpit."]);')
swap("bmw:'factory limiter',ferrari:'production reference'","bmw:'factory limiter',ferrari:'production reference',supra:'street estimate'")
swap("bmw:'BMW M4 F82',ferrari:'LaFerrari concept'","bmw:'BMW M4 F82',ferrari:'LaFerrari concept',supra:'Toyota Supra DEKZTRAX #34'")
# Fallback collision shape where stage contact logic uses a separate bounds map.
swap('gr:[1.007,2.227,1.956,1.590],a3:[1.001,2.212,2.202,1.465]};','gr:[1.007,2.227,1.956,1.590],a3:[1.001,2.212,2.202,1.465],supra:'+js(dims)+'};')
swap("tile?.mesh===current.sha256?","tile?.thumb&&tile.mesh===current.sha256?")
# Existing offline runtime paths stay unchanged, new registration script accepts
# Supra only in world and keeps same verification rules.
pwa=(D/'pwa.js').read_text().replace("sw.register('sw.js?entry=","sw.register('sw-v109.js?entry=")
sw=(D/'sw.js').read_text().replace("'bmw','ferrari'].includes(d.car)","'bmw','ferrari','supra'].includes(d.car)||d.car==='supra'&&d.mode!=='world'").replace("'manifest.webmanifest','pwa.js'","'manifest.webmanifest','pwa-v109.js'")
(D/'pwa-v109.js').write_text(pwa);(D/'sw-v109.js').write_text(sw)
credits=(D/'assets/car-credits.txt').read_text()+'\nToyota Supra "DEKZTRAX" [34] by TRINIKZ (https://sketchfab.com/trinikz). Original model: https://sketchfab.com/3d-models/toyota-supra-dekztrax-34-d86f2a93aaac4a79ac06c7f790255de6\nLicense: CC BY-NC 4.0 https://creativecommons.org/licenses/by-nc/4.0/ — noncommercial use only, attribution required. Modified: optimized mesh, axis/origin conversion, quantized vertex stream, original texture atlas, dynamic wheel pivots and game shaders. Author geometry/livery retained; no commercial-use rights are claimed.\n'
(D/'assets/car-credits-v109.txt').write_text(credits)
h=h.replace('Rally World V108','Rally World V109').replace('<option value="ferrari">LaFerrari concept</option>','<option value="ferrari">LaFerrari concept</option><option value="supra">Toyota Supra DEKZTRAX #34</option>').replace('src="pwa.js"','src="pwa-v109.js"').replace('assets/car-credits.txt','assets/car-credits-v109.txt')
digest=hashlib.sha256(s.encode()).hexdigest();entry='rally-'+digest[:16]+'.js'
(D/'rally.js').write_text(s);(D/entry).write_text(s);h=h.replace(base.name,entry);(D/'index.html').write_text(h)
print(entry,digest)
