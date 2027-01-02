#!/usr/bin/env python3
"""Correct photo foliage's prelighting, without geometry, texture or draw changes."""
from pathlib import Path
import argparse

OLD="float bounce=.647+.429*max(0.,n.z)+.125*n.x;"
NEW="""float bounce=procLeaf(tag)?(.88+.12*max(0.,n.z))*(1.+.16*(1.-smoothstep(.12,.42,dot(a.rgb,vec3(.26,.60,.14))))):(.647+.429*max(0.,n.z)+.125*n.x);"""

def patch(s):
    # Insert only inside the actual ProcTree Foliage shader assembler, keeping
    # shared base shader and fallback/legacy foliage materials untouched.
    anchor="E=E.replace(leaf,'vec4 a=procLeaf(tag)?procSample(uv,tag):texture(trees,uv,-.10);');"
    if s.count(anchor)!=1 or s.count(OLD)!=1:
        raise ValueError("V136 foliage shader anchors changed")
    return s.replace(anchor,anchor+"\n // V137: sun-independent photographic albedo, no inherited painterly X-axis shading.\n E=E.replace("+repr(OLD)+","+repr(NEW)+");",1)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();a.output.write_text(patch(a.input.read_text()),encoding="utf-8")
