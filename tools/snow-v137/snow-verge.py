#!/usr/bin/env python3
"""Soften the visibly painted snow-road/verge boundary using a shared world-space snow tone.
No physics, lane geometry, wheel track movement, or snow/weather changes."""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3]);s=a.read_text()
def r(x,y):
 global s
 assert s.count(x)==1,(x,s.count(x))
 s=s.replace(x,y)
r('c=mix(c,crust,smoothstep(.72,1.,edge+.068*(grain-.5)));','''// RW_SNOW_SEAM_V137: road and bank share world-space snow grains.
  // Break the painted straight lip with slow irregular deposits; retain
  // the original twin compacted racing lines and their traction semantics.
  vec3 edgeSnow=texture(grit,P.xy*.046).rgb;
  float driftNoise=.66*edgeSnow.g+.34*edgeSnow.r;
  float feather=smoothstep(.69,.985,edge+.16*(driftNoise-.5)+.045*(grain-.5));
  vec3 commonSnow=vec3(.846,.897,.949)*(.91+.15*edgeSnow.r+.10*edgeSnow.g);
  c=mix(c,mix(crust,commonSnow,.79),feather);''')
r('smoothFilm=.35+.22*C.g+.39*glazeV113+.18*slushV113;','''smoothFilm=.35+.22*C.g+.39*glazeV113+.18*slushV113;
  // The loose ploughed lip is powder, not uniformly polished ice.
  water=mix(water,.012,feather*.94);
  smoothFilm=mix(smoothFilm,.075,feather*.88);''')
anchor='c*=.91+.15*smoothstep(.14,.84,broad);'
r(anchor,anchor+'''
   // Same persistent snow at the road edge as the road material, with a
   // wider irregular bank feather instead of a rectangular bright strip.
   ${fullWrc?`
   float driftNoise=.66*gr.g+.34*gr.r;
   float verge=1.-smoothstep(.28,5.80,abs(uv.x)+.92*(driftNoise-.5));
   vec3 commonSnow=vec3(.846,.897,.949)*(.91+.15*gr.r+.10*gr.g);
   c=mix(c,commonSnow,verge*.84);
   n=normalize(mix(n,vec3(0.,0.,1.),verge*.58));
   `:""}
''')
b.write_text(s)
