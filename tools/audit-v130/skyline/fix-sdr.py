"""Preserve calibrated HDR exact output and encode only SDR far scene RGB."""
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text()
a=s.index('const RallyFarTerrainV130=(()=>{')
b=s.index('function Hs(r,e){',a)
r=s[a:b]
old='function make(gl,compile,getData,small){';assert r.count(old)==1;r=r.replace(old,'function make(gl,compile,getData,small,hdr){')
old='pixel=vec4(col,1.);';assert r.count(old)==1
r=r.replace(old,"pixel=vec4(${hdr?'col':'pow(max(col,vec3(0.)),vec3(1./2.2))'},1.);")
s=s[:a]+r+s[b:]
old='RallyFarTerrainV130.make(t,h,RallyWorldWeather.farDataV130,l)';assert s.count(old)==1
s=s.replace(old,old[:-1]+',hdr)')
out=Path(sys.argv[2]);out.write_text(s)
