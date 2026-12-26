#!/usr/bin/env python3
"""Install V81 density-current field and enhance the existing air pool.
No canonical changes unless explicitly passed by integrator; fail-closed anchors.
"""
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text();d=Path(__file__).parent
assert 'RALLY_EXTREME_HABOOB_V81' not in s
def once(a,b):
 global s
 n=s.count(a)
 assert n==1,(a[:120],n)
 s=s.replace(a,b)
once('const RallyWorldExtreme=(()=>{',(d/'haboob-field.js').read_text()+'\nconst RallyWorldExtreme=(()=>{')
# Preserve the original scheduled front, weather, grip and wind force envelope.
# Additional soil data is sampled only in the active local sandstorm.
once('w.extreme=e;if(t+d<=.001)return w;',"""w.extreme=e;if(t+d<=.001)return w;
  if(d>.001)e.sandstorm.soil=globalThis.RallyExtremeHaboobV81.soil(pos.world,pos.x||0,pos.z||0,w.wetness,e.sandstorm.wind);""")
# Reuse the one existing instanced, depth-tested atmospheric particle draw.
a=s.index('function rallyAirWeather(gl,stage,small){');b=s.index('\nfunction Hs(r,e){',a)
prefix=s[:a];suffix=s[b:];s=s[a:b]
once('uploadedBytes:0};','uploadedBytes:0,saltation:0,suspended:0};')
once('uniform vec2 ambientWind;',"""uniform vec2 ambientWind,saltOffset,soilSlope;
 uniform vec4 habSoil; // x,y actual sampled ground anchor; z elevation; w saltation instance count""")
once('float span=a<.47?19.:49.;\n  float high=a<.47?7.5:17.;','''bool salt=kind==2&&float(gl_InstanceID)-airCounts.x-airCounts.y<habSoil.w;
  float span=a<.47?19.:49.;
  float high=a<.47?7.5:17.;
  if(kind==2){span=salt?19.:49.;high=salt?.42:6.8;}''')
once('float terminal=kind==0?mix(7.3,9.2,d):kind==1?mix(.48,1.3,d):mix(.08,.34,d);','float terminal=kind==0?mix(7.3,9.2,d):kind==1?mix(.48,1.3,d):0.;')
once('vec3 drift=vec3(windOffset.xy,-terminal*t);','vec3 drift=vec3(salt?saltOffset:windOffset.xy,-terminal*t);')
once('vec3 relative=pos-eyeTime.xyz;', '''// Coarser grains bounce in short ballistic near-ground hops, while
  // suspended visible dust has smooth turbulent vertical motion. Fine
  // aerosols are represented by the shared density current, not these grains.
  float hopT=mix(.18,.56,d),hopPhase=fract(t/hopT+b*6.1+c*2.7);
  float ground=habSoil.z+dot(soilSlope,pos.xy-habSoil.xy);
  if(kind==2){
   if(salt)pos.z=ground+.035+4.905*hopT*hopT*hopPhase*(1.-hopPhase);
   else pos.z=ground+.19+d*high+.15*sin(t*.80+a*31.+d*17.);
  }
  vec3 relative=pos-eyeTime.xyz;''')
once('if(kind>0)v.xy+=vec2(.19*cos(t*.80+a*29.),-.17*sin(t*.67+d*25.));','''if(kind>0)v.xy+=vec2(.19*cos(t*.80+a*29.),-.17*sin(t*.67+d*25.));
  if(kind==2){
   v.xy=(salt?ambientWind*.74:ambientWind)+vec2(.128*cos(t*.80+a*31.+d*17.),-.107*sin(t*.67+d*25.));
   v.z=(salt?4.905*hopT*(1.-2.*hopPhase):.12*cos(t*.80+a*31.+d*17.))+dot(soilSlope,v.xy);
  }''')
once('}else{\n   // Snow and airborne dust are gently drifting volumes, never long rain\n   // needles. A flake gets modest depth-scaled diameter and soft irregular rim.\n   float size=kind==1?clamp(viewportTime.y*(.024+.028*d)/max(1.7,here.w),.85,4.8):clamp(viewportTime.y*.037/max(2.5,here.w),.85,2.7);\n   delta=quad*size;\n   opacity=volumeFade*(kind==1?mix(.42,.81,c):mix(.12,.26,c))*mix(.48,1.,ambient);\n  }','''}else if(kind==1){
   // Ordinary rain/snow path is unchanged.
   float size=clamp(viewportTime.y*(.024+.028*d)/max(1.7,here.w),.85,4.8);
   delta=quad*size;
   opacity=volumeFade*mix(.42,.81,c)*mix(.48,1.,ambient);
  }else{
   // Grit streaks follow the projected particle/car relative velocity, not
   // rain's downward gravity terminal speed or a fixed screen orientation.
   float unit=clamp(viewportTime.y/720.,.65,1.6);
   float len=clamp(.45*travel,salt?2.35*unit:1.45*unit,salt?16.*unit:9.*unit);
   float wid=unit*(salt?mix(.36,.86,c):mix(.43,.73,c));
   delta=vec2(axis.y,-axis.x)*quad.x*wid+axis*(quad.y+.38)*len*.5;
   opacity=volumeFade*(salt?mix(.16,.32,c):mix(.085,.18,c))*mix(.44,1.,ambient);
  }''')
once('uv=quad;look=vec4(float(kind),opacity,d,ambient);','uv=quad;look=vec4(salt?3.:float(kind),opacity,d,ambient);')
once('a=look.y*(1.-smoothstep(.05,1.,length(uv)));\n   c=vec3(.69,.52,.34)*(.48+.52*look.w);','''float body=(1.-smoothstep(.06,1.,abs(uv.x)))*
      smoothstep(-1.,-.52,uv.y)*(1.-smoothstep(.48,1.,uv.y));
   a=look.y*body;
   c=mix(vec3(.47,.32,.17),vec3(.57,.40,.24),step(2.5,k))*(.43+.57*look.w);''')
once('windX=0,windY=0;','windX=0,windY=0,saltX=0,saltY=0;')
once("'viewportTime','ambientWind'","'viewportTime','ambientWind','saltOffset','soilSlope','habSoil'")
once('stats.rain=rain;stats.snow=snow;stats.dust=dust;', '''stats.rain=rain;stats.snow=snow;stats.dust=dust;
  const soil=w?.extreme?.sandstorm?.soil;
  const salt=clamp(soil?.salt||0),saltFraction=.68*salt;
  stats.saltation=0;stats.suspended=0;''')
once('windX=t*wind[0];windY=t*wind[1];','windX=t*wind[0];windY=t*wind[1];saltX=windX*.74;saltY=windY*.74;')
once('else {windX+=dt*wind[0];windY+=dt*wind[1];}','else {windX+=dt*wind[0];windY+=dt*wind[1];saltX+=dt*wind[0]*.74;saltY+=dt*wind[1]*.74;}')
# 19 and 35m share a 665m repeat. Suspended dust uses 35m rather than
# rain/snow's 49m far periodic box. The common 19*49*5=4655m repeat also
# divides 35m and maintains continuity for both, with plenty of float precision.
# Keep original rain/snow offset exact (931) via dedicated dust offset.
once('windX%=931;windY%=931;','windX%=931;windY%=931;saltX%=19;saltY%=19;')
once('nd=Math.round((small?130:270)*dust);','nd=Math.round((small?105:216)*dust);')
once('stats.instances=total;stats.peak=', 'stats.saltation=Math.round(nd*saltFraction);stats.suspended=nd-stats.saltation;\n  stats.instances=total;stats.peak=')
once('gl.uniform2f(uniforms.ambientWind,wind[0],wind[1]);','''gl.uniform2f(uniforms.ambientWind,wind[0],wind[1]);
  // Upload only where dust actually exists; normal air output remains exact.
  if(nd){gl.uniform2f(uniforms.saltOffset,saltX,saltY);
   gl.uniform2f(uniforms.soilSlope,soil?.sx||0,soil?.sy||0);
   gl.uniform4f(uniforms.habSoil,soil?.x??frame.eye[0],soil?.y??frame.eye[1],soil?.h??frame.eye[2]-1.3,stats.saltation);}
  else gl.uniform4f(uniforms.habSoil,0,0,0,0);''')
s=prefix+s+suffix
p.write_text(s)
print('Installed V81 haboob analytic density field and bounded physical airborne grit; shared volume supplies optical compositing')
