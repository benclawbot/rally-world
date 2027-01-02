"""Combine V142 terrain, cold materials, two visible folded shoulders and selected fine geographic grids."""
from pathlib import Path
import subprocess,sys,shutil,hashlib,json,re
r=Path.cwd();d=r/'dist';t=r/'tools'
base=d/'rally-92b7896b01110bd6.js'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='92b7896b01110bd615a432d2fb670359b4b5d09d7adf4989c8feac7fe0171c09'
tmp=r.parent/'v142-compose-work';tmp.mkdir(exist_ok=True)
def go(*args):subprocess.run(['python',*map(str,args)],check=True)
# Exact V141 source required for Redstone/White Ridge authenticated pack & matching worker.
red=tmp/'redstone';go(t/'terrain-v142/patch-redstone.py',base,red)
src=red/'dist/rally.js'
a=src.parent/'compose-v142-snow.js';b=src.parent/'compose-v142-cold.js';c=src.parent/'compose-v142-fold.js';e=src.parent/'compose-v142-dem.js'
for p in (a,b,c,e):
 if p.is_symlink():p.unlink()
go(t/'snow-v142/patch-snow-surface.py',src,a)
go(t/'cold-foliage-v142/patch.py',a,b)
go(t/'shoulder-v142/patch-scope.py',b,c,'portugal-ss02','germany-ss02')
go(t/'shoulder-v142/patch-scope.py',d/'full-wrc-stage-worker-v141.js',d/'full-wrc-stage-worker-v142.js','portugal-ss02','germany-ss02')
if '--core-only' in sys.argv:
 s=c.read_text()
else:
 ids=json.loads((t/'dem-v142/selected-stages.json').read_text())
 assert isinstance(ids,list) and ids
 go(t/'dem-v142/patch-glo30-v142.py',c,e,*ids)
 s=e.read_text()
s=s.replace('full-wrc-stage-worker-v141.js','full-wrc-stage-worker-v142.js')
name=next(iter(set(re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',s))))
shutil.copy2(red/'dist'/name,d/name)
m=json.loads((t/'terrain-v142/manifest.json').read_text());shutil.copy2(red/'dist'/m['path'],d/m['path'])
out=d/('rally-v142-core.js' if '--core-only' in sys.argv else 'rally.js');out.write_text(s)
print('entry',hashlib.sha256(s.encode()).hexdigest(),'world worker',name,'WRC worker',hashlib.sha256((d/'full-wrc-stage-worker-v142.js').read_bytes()).hexdigest())
for p in [out,d/name,d/'full-wrc-stage-worker-v142.js']:subprocess.run(['node','--check',str(p)],check=True)
