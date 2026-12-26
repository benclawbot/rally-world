#!/usr/bin/env python3
"""Build a new isolated prototype from exact verified 8fa2 source; no publication."""
import hashlib, sys, subprocess
from pathlib import Path
d=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
assert base!=out
assert hashlib.sha256(base.read_bytes()).hexdigest()=='8fa2bc019e391460934bf2d475f3fc1f80760bbe2b0934b6f24b9a56898c2290'
s=base.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
rep((d.parent/'tornado/vortex.js').read_text(),(d.parent/'tornado-polish/vortex.js').read_text())
rep((d/'extreme-volume-8fa2.js').read_text(),(d/'extreme-volume.js').read_text())
rep('if(!extremeVolume)E=RallyWorldExtreme.shade(x,E,false,l);','if(!extremeVolume)E=RallyWorldExtreme.shade(x,E,false,l);else if(x==="Clouds")E=RallyExtremeSharedV81.probeShade(E);')
tmp=out.with_suffix('.pre-haboob.js');tmp.write_text(s)
try:
 subprocess.run([sys.executable,str(d.parent/'haboob-polish/patch_haboob_polish.py'),str(tmp),str(out)],check=True)
finally:tmp.unlink(missing_ok=True)
print(hashlib.sha256(out.read_bytes()).hexdigest(),out)
