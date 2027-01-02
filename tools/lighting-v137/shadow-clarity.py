#!/usr/bin/env python3
"""WRC daylight shadow clarity, no new samplers, passes or taps.
Keep night and snow lighting, contact/cockpit behavior, and the Open World
specialized lighting path. Preserve unshadowed pixels exactly.
"""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3])
s=a.read_text()
def rep(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError(f'Expected one anchor: {old!r}, got {s.count(old)}')
 s=s.replace(old,new)
rep('float width=${k==="swe"?"1.60":k==="fir"||k==="wal"?"3.35":k==="ger"?"2.55":".78"};',
'''float width=${k==="swe"?"1.60":k==="fir"||k==="wal"?"3.35":k==="ger"?"2.55":".78"};
 // RW_SHADOW_CLARITY_V137: a stable comparison-kernel footprint follows
 // projected texel width. It is neither a temporal jitter nor added taps.
 ${fullWrc&&!night&&(k==="fin"||k==="por"||k==="sar")?`
  float screenFootprint=max(length(dFdx(q.xy)),length(dFdy(q.xy)))*float(textureSize(sunDepth,0).x);
  width=clamp(1.48+.28*screenFootprint,1.48,2.25);
 `:""}''')
rep('fill*=${k==="fin"||k==="por"||k==="sar"?".69+.31*sun":k==="swe"?".87+.13*sun":".85+.15*sun"};',
'''fill*=${k==="fin"||k==="por"||k==="sar"?(fullWrc&&!night?".89+.11*sun":".69+.31*sun"):k==="swe"?".87+.13*sun":".85+.15*sun"};''')
b.write_text(s)
print('V137 WRC shadow clarity patched',len(s))
