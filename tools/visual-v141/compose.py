"""Compose approved V141 patches on immutable V140 JS and preserve all source assets."""
from pathlib import Path
import subprocess,sys,shutil,hashlib,json,re
r=Path.cwd();d=r/'dist';t=r/'tools'
base=d/'rally-284b9ea5126774f8.js'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='284b9ea5126774f8a3211af36cb79e12d612e9b8c70a0a39f662058331827915'
tmp=r.parent/'v141-compose-work';tmp.mkdir(exist_ok=True)
def go(*args):subprocess.run(['python',*map(str,args)],check=True)
# White Ridge first on exact immutable V140, then independent visual-only patches.
# Stage builder shoulder repair is independent of Open World modules.
white=tmp/'white';eco=tmp/'ecology';src=base
if '--without-white-ridge' not in sys.argv:
 go(t/'terrain-v141/patch-white-ridge.py',src,white)
 src=white/'dist/rally.js'
a=src.parent/'compose-v141-material.js';b=src.parent/'compose-v141-visual.js'
for p in (a,b):
 if p.is_symlink():p.unlink()
go(t/'material-v141/patch-regional-material.py',src,a)
go(t/'ecology-v141/patch-far-crowns.py',a,b)
src=b
go(t/'ecology-v141/patch.py',src,eco)
runtime=eco/'dist/rally.js'
name=next(iter(set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',runtime.read_text()))))
shutil.copy2(eco/'dist'/name,d/name)
if '--without-white-ridge' not in sys.argv:
 m=json.loads((t/'terrain-v141/manifest.json').read_text());shutil.copy2(white/'dist'/m['path'],d/m['path'])
go(t/'seam-v141/patch-fold.py',runtime,d/'rally-v141-fold.js')
go(t/'seam-v141/patch-fold.py',d/'full-wrc-stage-worker-v140.js',d/'full-wrc-stage-worker-v141.js')
s=(d/'rally-v141-fold.js').read_text().replace('full-wrc-stage-worker-v140.js','full-wrc-stage-worker-v141.js')
(d/'rally.js').write_text(s)
print('entry',hashlib.sha256(s.encode()).hexdigest(),'world worker',name)
for p in [d/'rally.js',d/name,d/'full-wrc-stage-worker-v141.js']:subprocess.run(['node','--check',str(p)],check=True)
