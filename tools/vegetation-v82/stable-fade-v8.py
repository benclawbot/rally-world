#!/usr/bin/env python3
"""Replace visible ordered checkerboard fade with stable world-space coverage.
Tree trunk surfaces stay solid until late in their matched card fade."""
from pathlib import Path
import sys,hashlib
s=Path(sys.argv[1]).read_text()
def rw(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:160])
 s=s.replace(a,b,1)
# The actual source foliage coverage path previously only fixed ground; use
# a shared complementary stochastic range for every authentic plant.
rw("if(procGround(tag)){if(procStable(P)>ecoCoverage)discard;}else{","if(procWood(tag)&&!procGround(tag)){if(ecoCoverage<.24)discard;}else if(procLeaf(tag)||procGround(tag)){if(procStable(P)<1.-ecoCoverage)discard;}else{")
rw("if(k>max(.02,procCoverage))discard;","if(k<1.-max(.02,procCoverage))discard;") if "if(k>max(.02,procCoverage))discard;" in s else None
rw("if(procStable(P)>max(.02,procCoverage))discard;","if(procStable(P)<1.-max(.02,procCoverage))discard;")
# The one-card canopy and small plant cards use the same world anchored hash,
# opposite inequality; avoid Bayer screen tiles visible in driving.
anchor="const anchor='if(m.a<(tuft==1?.217:tuft==2?.245:.32))discard;';"
assert s.count(anchor)==1
ins="""const procFadeFn='float procCardStable(vec3 p){highp uvec3 u=uvec3(ivec3(floor(p*93.)));highp uint v=u.x*747796405u^u.y*1597334677u^u.z*2891336453u;v=(v^(v>>16u))*2246822519u;v^=v>>13u;return float(v&65535u)/65535.;}';
 E=E.replace('precision highp float;','precision highp float; '+procFadeFn+' ').replace('if((float(4*a+b)+.5)/16.>=coverAlpha)discard;','if(procCardStable(P)>=coverAlpha)discard;');
 """
rw(anchor,ins+anchor)
Path(sys.argv[2]).write_text(s);print(hashlib.sha256(s.encode()).hexdigest())
