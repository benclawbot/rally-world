"""Accepted narrow V143 filtering patch: no extra texture assets or changes."""
from pathlib import Path
import sys
src,out=map(Path,sys.argv[1:3]);s=src.read_text()
old='Math.min(x==="livery"?8:4,t.getParameter(n.MAX_TEXTURE_MAX_ANISOTROPY_EXT))'
new='Math.min(x==="livery"||(!o&&["asphalt","roadScan","groundMap","soil","rockMap","shingleMap"].includes(x))?8:4,t.getParameter(n.MAX_TEXTURE_MAX_ANISOTROPY_EXT))'
assert s.count(old)==1,'texture upload anchor changed'
out.write_text(s.replace(old,new))
