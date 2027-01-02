"""Copy final V142 source and exact checked static package to existing Site checkout."""
import sys,json,hashlib,shutil,re
from pathlib import Path
r=Path('.');s=Path(sys.argv[1])
m=json.loads((r/'docs/audit-v142/static-manifest.json').read_text());expected={e['path']:e for e in m['entries']}
active=(r/'dist/rally.js').read_text();workers=set(re.findall(r'(?:full-wrc-stage-worker-v\d+|world-geometry-worker-[a-f0-9]{16})\.js',active))
files=['README.md','dist/rally.js','dist/'+m['entry'],'dist/index.html','dist/pwa-v142.js','dist/sw-v142.js','dist/assets/world/heightfield-white-ridge-redstone-v142.bin.gz','tools/scenery-v136/trace-stage.cjs','skills/world-generation/SKILL.md','skills/lighting-rendering/SKILL.md']+['dist/'+x for x in workers]
for folder in ['dist/assets/full-wrc-v142','docs/audit-v142','tools/visual-v142','tools/snow-v142','tools/cold-foliage-v142','tools/shoulder-v142','tools/terrain-v142','tools/dem-v142']:
 for p in (r/folder).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:files.append(str(p))
for n in files:
 p=s/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,p)
b=s/'build'
for p in b.rglob('*'):
 if p.is_file() and str(p.relative_to(b)) not in expected:p.unlink()
for n,e in expected.items():
 p=b/n;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=e['sha256']:shutil.copy2(r/'build-v142'/n,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'],n
assert {str(p.relative_to(b)) for p in b.rglob('*') if p.is_file()}==set(expected)
print('verified',len(expected),'static files',len(files),'source files')
