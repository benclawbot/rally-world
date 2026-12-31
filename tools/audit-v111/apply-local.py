"""Apply local-light agent's deterministic transforms to a combined source.
Do not use a fuzzy patch for the shared late shader hook."""
from pathlib import Path
import sys,os
d=Path('../../local-light-v111').resolve();base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();s=(d/'integrate-local.py').read_text()
s=s.replace("base=Path('scene/dist/base.js');s=base.read_text();orig=s",f"base=Path({str(base)!r});s=base.read_text();orig=s")
s=s.replace("Path('scene/dist/candidate-wrc.js').write_text(s)",f"Path({str(out)!r}).write_text(s)")
s=s.replace("Path('local-light-wrc.patch')",f"Path({str(out)+'.patch'!r})")
s=s.replace("Path('probe-report.json')",f"Path({str(out)+'.probes.json'!r})")
os.chdir(d);exec(compile(s,str(d/'integrate-local.py'),'exec'))
