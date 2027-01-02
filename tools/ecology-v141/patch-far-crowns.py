"""Retain real photographic crown coverage under far mipmap minification.
No extra textures, geometry, instances or sampling; avoid touching close mesh
or grass. Distance ramp is smooth and preserves the existing alpha fade.
"""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
old="if(E.includes(anchor))E=E.replace(anchor,'if(m.a<(tuft==1?.162:tuft==2?.245:.32))discard;');"
new="""if(E.includes(anchor))E=E.replace(anchor,'float farCrownCut=tuft==0?mix(.32,.165,smoothstep(100.,330.,d)):.32;if(m.a<(tuft==1?.162:tuft==2?.245:farCrownCut))discard;');"""
assert s.count(old)==1
Path(sys.argv[2]).write_text(s.replace(old,new))
