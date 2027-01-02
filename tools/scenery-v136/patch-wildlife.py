#!/usr/bin/env python3
"""Fix Rally World V135 wildlife, preserving authored assets/placement and far LOD."""
from pathlib import Path
import argparse

def replace_one(s, a, b):
    if s.count(a)!=1:
        raise ValueError(f"expected exactly one occurrence: {a!r}, found {s.count(a)}")
    return s.replace(a,b,1)

def patch(s):
    # Scope all changes to the wildlife block, apart from its HDR layer registration.
    a=s.index("const RallyWildlifeV124=(()=>{")
    b=s.index("const ambientAnimalsV124=",a)
    w=s[a:b]
    w=replace_one(w,"if(d<24||d>88)continue;","if(d>88)continue;")
    w=replace_one(w,"const fade=smooth(24,31,d)*(1-smooth(70,88,d))*smooth(.26,.43,daylight);","const fade=1-smooth(70,88,d);")
    w=replace_one(w,"const view=Math.atan2(dy,dx),k=","const view=d>1e-5?Math.atan2(dy,dx):a.heading,k=")
    w=replace_one(w,"rx=-dy/d*h*.5,ry=dx/d*h*.5","rx=-Math.sin(view)*h*.5,ry=Math.cos(view)*h*.5")
    # Keep the authored alpha cutout unchanged: near pixels remain entirely opaque.
    # HDR wrapper will restore linear light for animals. Flags remain pixel-identical.
    w=replace_one(w,"pixel=vec4(a.rgb*colour.rgb,1.);",
        "vec3 rgb=a.rgb*colour.rgb;\n"
        " #ifdef RALLY_HDR\n"
        " // Keep the pre-existing cloth-flag colours unchanged in this animal-only patch.\n"
        " if(kind>=1.5)rgb=pow(max(rgb,vec3(0.)),vec3(1./2.2));\n"
        " #endif\n"
        " pixel=vec4(rgb,1.);")
    s=s[:a]+w+s[b:]
    # Existing V43 generic HDR wrapper converts display-coded output into the linear
    # scene buffer before tone mapping. Wildlife had been missing from this set.
    start=s.index("const rallyHdrLayers=new Set([")
    end=s.index("]);",start)
    layers=s[start:end]
    if "Ambient wildlife V124" in layers:
        raise ValueError("wildlife HDR correction already registered")
    return s[:end]+',"Ambient wildlife V124"'+s[end:]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    source=args.input.read_text(encoding="utf-8")
    result=patch(source)
    args.output.write_text(result,encoding="utf-8")
    print(f"Wildlife patched: {len(source)} -> {len(result)} characters")

if __name__=="__main__":
    main()
