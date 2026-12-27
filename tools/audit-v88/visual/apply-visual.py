#!/usr/bin/env python3
'''V88 visual correctness: guarded source patch, input and output explicitly provided.
Never writes to the input. All production anchors must occur once, so an unknown
runtime fails safe. This is mergeable with unrelated V87 gameplay additions.
'''
import sys, pathlib, hashlib
if len(sys.argv)!=3: raise SystemExit('usage: apply-visual.py INPUT_RALLY_JS OUTPUT_RALLY_JS')
src,dst=(pathlib.Path(x).resolve() for x in sys.argv[1:]);
if src==dst: raise SystemExit('input and output must differ')
s=src.read_text()
def replace(old,new):
 global s
 n=s.count(old)
 if n!=1: raise RuntimeError(f'expected unique anchor, got {n}: {old[:120]}')
 s=s.replace(old,new,1)
def section(a,b,transform):
 global s
 if s.count(a)!=1 or s.count(b)!=1: raise RuntimeError('section anchor mismatch')
 x=s.index(a);y=s.index(b,x+len(a));before=s[x:y];after=transform(before);s=s[:x]+after+s[y:]
# VIS01. Normal weather uses the same lamp field as the opt-in storms. Keep
# normal rain geometry, flake shape, motion, wind, cap, alpha, blending and
# preview saltation unchanged when not illuminated. Dry early return unchanged.
def standard_air(t):
 def rep(a,b):
  nonlocal t
  if t.count(a)!=1: raise RuntimeError(f'ordinary air anchor mismatch: {a}')
  t=t.replace(a,b,1)
 rep('uniform vec2 ambientWind;\n out vec2 uv;', 'uniform vec2 ambientWind;\n ${rallyWxLampShaderV85}\n out vec2 uv;')
 rep('uv=quad;look=vec4(float(kind),opacity,d,ambient);','float lamp=rwWxLampV85(pos); /* V88_NORMAL_LAMP_SCATTER */\n   uv=quad;look=vec4(float(kind),opacity*(1.+lamp*.82),d,ambient+lamp*.90);')
 rep("'airCounts','viewportTime','ambientWind']", "'airCounts','viewportTime','ambientWind','rwWxLampPos','rwWxLampAim']")
 rep('gl.uniform4f(uniforms.airCounts,nr,ns,nd,light);', '// Reuse the mounted dipped-beam field; bright daylight writes a zero field.\n   rallyWxLampV85(gl,uniforms,frame,stage);\n   gl.uniform4f(uniforms.airCounts,nr,ns,nd,light);')
 return t
section('function rallyAirWeatherV80(gl,stage,small){','/* Bounded backscatter in the actual car',standard_air)
# VIS02. Correct only the near cutoff. World beam's forward distribution and
# colour remain the same for z >= .9m; no changes to authored WRC headlights.
replace('float z=dot(p.xy,f);if(z<0.||z>164.)return vec3(0);float x=dot(p.xy,vec2(f.y,-f.x)),y=p.z-z*stageAim.z/planar;float w=1.9+z*.17;', 'float along=dot(p.xy,f);if(along<=-.42||along>=164.)return vec3(0);float z=max(0.,along);float nearEnvelope=smoothstep(-.42,.90,along);float x=dot(p.xy,vec2(f.y,-f.x)),y=p.z-z*stageAim.z/planar;float w=1.9+z*.17;')
replace('return vec3(2.8,2.57,2.24)*(fan*.65+spot)*worldWeather.w/(1.+z*z*.00072)*(1.-smoothstep(90.,164.,z));','/* V88_WORLD_BEAM_NEAR_ENVELOPE */ return nearEnvelope*vec3(2.8,2.57,2.24)*(fan*.65+spot)*worldWeather.w/(1.+z*z*.00072)*(1.-smoothstep(90.,164.,z));')
# G3. No hard transition either with range or view angle. Only one quad and
# one texture lookup outside angular overlap; far overlap uses narrower arc.
replace('float u=abs(local.x)/max(.001,abs(local.x)+abs(local.y)),w=length(dir)>180.?step(.5,u):smoothstep(.445,.555,u);', '''float u=abs(local.x)/max(.001,abs(local.x)+abs(local.y));
     float band=mix(.055,.014,smoothstep(150.,340.,length(dir)));
     float w=smoothstep(.5-band,.5+band,u); // V88_FAR_ANGULAR_MIX''')
replace('uv=w>.98?u1:u0;procFarUV=u1;procFarMix=w>.98?0.:w;', 'uv=w>=1.?u1:u0;procFarUV=u1;procFarMix=w>=1.?0.:w;')
replace('if(tuft==0&&procFarMix>.001){vec4 n=texture(forestMap,procFarUV,-.43);','if(tuft==0&&procFarMix>0.){vec4 n=texture(forestMap,procFarUV,-.43);')
# G4. Separate the existing lowOptics decision from AA policy. Never turn off
# existing near scans, dry paint, lake reflections or car optics to identify
# 780M. Unknown renderer is conservative; actual common format sample support
# is verified as well, only for the manual Ultra preset.
replace('let requested=\'auto\';let world=false,touch=false,software=false,fixed=false,integrated=false;', "let requested='auto';let world=false,touch=false,software=false,fixed=false,integrated=false,aaConstrained=false,aaCapable=true;")
replace("const configure=(device,soft,isWorld,renderer='')=>{\n  integrated=!fixed&&(soft||/Iris|Intel.*(?:UHD|HD Graphics)|Vega [3-8] Graphics/i.test(renderer));touch=touch||!!device;software=!!soft;world=!!isWorld;};",'''const configure=(device,soft,isWorld,renderer='',canMsaa=true)=>{
  integrated=!fixed&&(soft||/Iris|Intel.*(?:UHD|HD Graphics)|Vega [3-8] Graphics/i.test(renderer));
  // Retain legacy integrated() for the lowOptics shader policy. The newer AA
  // decision is independent of that visual-quality choice and its side effects.
  const knownGpu=/GeForce|Quadro|RTX|GTX|Radeon(?:\\(TM\\))?\\s+RX\\s|Intel.*Arc(?:\\(TM\\))?\\s+[AB]\\d{3}/i.test(renderer);
  const newIGpu=/Radeon(?:\\(TM\\))?\\s+(?:[6789]\\d{2}M|Graphics)|AMD Radeon 6(?:60|80)M/i.test(renderer);
  aaCapable=canMsaa===true;aaConstrained=!fixed&&(integrated||newIGpu||!knownGpu); // V88_MSAA_POLICY
  touch=touch||!!device;software=!!soft;world=!!isWorld;};''')
replace('msaa:!touch&&!software&&!integrated&&q===3,target:','msaa:!touch&&!software&&!aaConstrained&&aaCapable&&q===3,target:')
replace('configure,choose,integrated:()=>integrated,requested:()=>requested,','configure,choose,integrated:()=>integrated,aaConstrained:()=>aaConstrained,aaCapable:()=>aaCapable,requested:()=>requested,')
replace("GraphicsSettings.configure(o,s,worldMode,i?t.getParameter(i.UNMASKED_RENDERER_WEBGL):''),true)","GraphicsSettings.configure(o,s,worldMode,i?t.getParameter(i.UNMASKED_RENDERER_WEBGL):'',GraphicsSettings.level()===3&&rallyMsaaSamples(t,hdr?t.RGBA16F:t.RGBA8,1,1,s,o)>0),true)")
dst.parent.mkdir(parents=True,exist_ok=True); dst.write_text(s)
print(f'V88 visual patch: {src.name} {hashlib.sha256(src.read_bytes()).hexdigest()} -> {dst.name} {hashlib.sha256(dst.read_bytes()).hexdigest()} ({len(s):,} characters)')
