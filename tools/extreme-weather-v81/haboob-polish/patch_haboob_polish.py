#!/usr/bin/env python3
"""Polish V81 opt-in haboob only. Exact-anchor, isolated output.
Keep V80 fallback, original field API, schedule, wind, car paint and budgets.
"""
import sys
from pathlib import Path
p,out=map(Path,sys.argv[1:])
assert p.resolve()!=out.resolve()
s=p.read_text()
assert 'RALLY_EXTREME_HABOOB_V81' in s and 'RALLY_EXTREME_SHARED_VOLUME_V81' in s
assert 'RW_HABOOB_POLISH' not in s
a=s.index('/* RALLY_EXTREME_HABOOB_V81')
b=s.index('const RallyWorldExtreme=(()=>{',a)
old=s[a:b];field=old
def sub(old,new):
 global field
 assert field.count(old)==1,old[:150]
 field=field.replace(old,new)
sub(' vec2 rwV81HaboobField(vec3 p){',''' // RW_HABOOB_POLISH: smooth spatial value noise with no texture reads.
 // Low-frequency irregular lobes; smaller turbulent structures move along
 // the wake's relative flow and rotate through the density-current head.
 float rwHabHash2(vec2 p){
   vec3 v=fract(vec3(p.x,p.y,p.x)*vec3(.1031,.11369,.13787));
   v+=dot(v,v.yzx+19.19);
   return fract((v.x+v.y)*v.z);
 }
 float rwHabNoise2(vec2 p){
   vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(rwHabHash2(i),rwHabHash2(i+vec2(1.,0.)),f.x),
              mix(rwHabHash2(i+vec2(0.,1.)),rwHabHash2(i+vec2(1.,1.)),f.x),f.y);
 }
 vec2 rwV81HaboobField(vec3 p){''')
sub('float lobe=sin(lateral*.0057+t*.038),rag=sin(lateral*.0133-t*.072+lobe*.83);','''float macro=rwHabNoise2(vec2(lateral*.0051+t*.016,7.31+t*.023));
  float lobe=.48*sin(lateral*.0057+t*.038)+1.02*(macro-.5);
  float rag=sin(lateral*.0133-t*.072+lobe*.83);''')
sub('float H=rwHab1.w*(.96+.19*lobe+.08*rag);','float H=rwHab1.w*(1.01+.24*lobe+.07*rag);')
sub('float frontWarp=164.*lobe+66.*rag+34.*sin(lateral*.026+t*.22+hn*3.);','''float frontWarp=224.*lobe+62.*rag+22.*sin(lateral*.026+t*.16+hn*3.);
  // The leading foot and rolling top are not the same shape.
  frontWarp+=74.*(macro-.5)*smoothstep(.12,.8,hn);''')
sub('float along=smoothstep(-4350.,-2550.,q)*(1.-smoothstep(420.,870.,q));','''float along=smoothstep(-4350.,-2550.,q)*(1.-smoothstep(420.,870.,q));
  // Close analytic support smoothly even when the warped q crosses a bound.
  along*=smoothstep(-4350.,-4060.,q0)*(1.-smoothstep(835.,1100.,q0));
  // Outflow behind an advancing head moves at ~29 vs 34m/s. Relative
  // negative-q advection keeps streaked turbulent mass tied to that flow.
  float wakeNoise=rwHabNoise2(vec2((q+5.*t)*.0038+hn*1.4,lateral*.0081-hn*2.1+t*.009));''')
sub('''vec2 R=vec2((q+225.+140.*hn*hn)/575.,(hn-.49)/.82);
  float angle=atan(R.y,R.x),phase=angle*3.-.57*t+lateral*.009;
  float radial=length(R),angularMix=smoothstep(.06,.34,radial);
  float radius=radial+angularMix*(.08*sin(phase)+.065*sin(angle*5.+.38*t+lateral*.021));
  float head=(1.-smoothstep(.66,1.12,radius))*smoothstep(-1010.,-540.,q)*(1.-smoothstep(.97,1.59,hn));
  float folds=.65+.19*angularMix*sin(phase+3.*radius)+.11*sin(lateral*.017+q*.011-hn*4.2-.23*t);
  float wakeHeight=.28+.14*exp(-abs(q+1050.)/1550.);''','''float head=0.,folds=0.;
  if(q>-1280.&&q<920.&&hn<1.8&&hn>-.42){
   vec2 R=vec2((q+225.+140.*hn*hn)/575.,(hn-.49)/.82);
   float radial=length(R),angle=radial>1.e-4?atan(R.y,R.x):0.;
   float angularMix=smoothstep(.06,.34,radial);
   float phase=angle*3.-.46*t+lateral*.009;
   // Rotate a coherent noise domain counterclockwise through the head.
   // Different billow sizes, no star at the center or repeated sine ribbons.
   float roll=.20*t,co=cos(roll),si=sin(roll);
   vec2 spin=mat2(co,-si,si,co)*R;
   vec2 adv=spin*vec2(4.6,3.9)+vec2(lateral*.0093,lateral*.0021);
   float billow=rwHabNoise2(adv),fine=rwHabNoise2(adv*2.37+vec2(9.2,-3.1));
   float radius=radial+angularMix*(.055*sin(phase))+.24*(billow-.5)+.10*(fine-.5);
   head=(1.-smoothstep(.61,1.12,radius))*smoothstep(-1140.,-575.,q)*(1.-smoothstep(1.,1.60,hn));
   folds=.69+.08*angularMix*sin(phase+2.*radius)+.38*(billow-.5)+.18*(fine-.5);
  }
  float wakeHeight=.28+.14*exp(-abs(q+1050.)/1550.)+.08*(wakeNoise-.5);''')
sub('loft*=.60+.18*sin(q*.007+lateral*.005+hn*5.6+.11*t);','loft*=.59+.31*(wakeNoise-.5)+.06*sin(q*.007+lateral*.005+hn*5.6+.11*t);')
sub('float density=body*(.0148*head*folds+.0074*wake*(.83+.16*lobe)+.0029*loft);','''// Fine wind-driven suspension in the shallow layer. A slight ground
  // veil adds density variations without bright screen-space confetti.
  float sheet=exp(-max(0.,h)/33.)*smoothstep(-3500.,-2050.,q)*(1.-smoothstep(40.,530.,q));
  float density=body*(.0148*head*folds+.0074*wake*(.91+.27*(wakeNoise-.5))+.0029*loft+.0013*sheet*(.52+wakeNoise));''')
s=s[:a]+field+s[b:]
# Modify only enhanced instanced particles, never the exact V80 branch.
a=s.index('function rallyAirWeather(gl,stage,small){')
b=s.index('const RallyExtremeSharedV81=',a)
air=s[a:b];field=air
sub('high=salt?.42:6.8;','high=salt?.42:5.4;')
sub('else pos.z=ground+.19+d*high+.15*sin(t*.80+a*31.+d*17.);','else pos.z=ground+.24+pow(d,1.55)*high+.15*sin(t*.80+a*31.+d*17.);')
sub('float len=clamp(.45*travel,salt?2.35*unit:1.45*unit,salt?16.*unit:9.*unit);','''float len=clamp((salt?.64:.49)*travel,salt?2.35*unit:1.35*unit,salt?18.*unit:9.*unit);''')
sub('float wid=unit*(salt?mix(.36,.86,c):mix(.43,.73,c));','float wid=unit*(salt?mix(.40,.90,c):mix(.39,.68,c));')
sub('opacity=volumeFade*(salt?mix(.16,.32,c):mix(.085,.18,c))*mix(.44,1.,ambient);','''// Suspended particles must not become a sky of white specks; add
   // a touch of grounded, directional grit instead.
   opacity=volumeFade*(salt?mix(.20,.37,c):mix(.072,.16,c))*mix(.44,1.,ambient);''')
s=s[:a]+field+s[b:]
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
print('Polished opt-in haboob field and existing grit only:',out)
