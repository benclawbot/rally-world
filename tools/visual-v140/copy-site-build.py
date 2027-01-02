"""Copy exact release files to owned Site checkout; no source push/publish."""
import sys,json,hashlib,shutil
from pathlib import Path
r=Path('.');s=Path(sys.argv[1])
m=json.loads((r/'docs/audit-v140/static-manifest.json').read_text());expected={e['path']:e for e in m['entries']}
files=['README.md','dist/rally.js','dist/'+m['entry'],'dist/index.html','dist/pwa-v140.js','dist/sw-v140.js','dist/full-wrc-stage-worker-v140.js','dist/world-geometry-worker-d61e4179bc68adf2.js','tools/scenery-v136/trace-stage.cjs','tools/audit-v124/test-allocation.cjs','tools/audit-v124/test-career.cjs','tools/test_stage_entry.cjs','tools/fullscreen-v117/offline.cjs','skills/world-generation/SKILL.md','skills/lighting-rendering/SKILL.md','skills/game-performance/SKILL.md']
for d in ['dist/assets/full-wrc-v140','docs/audit-v140','tools/visual-v140','tools/dem-v140','tools/erosion-v140','tools/material-v140','tools/light-v140','tools/weather-v140']:
 for p in (r/d).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:files.append(str(p))
for n in files:
 p=s/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/n,p)
b=s/'build'
for p in b.rglob('*'):
 if p.is_file() and str(p.relative_to(b)) not in expected:p.unlink()
for n,e in expected.items():
 p=b/n;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=e['sha256']:shutil.copy2(r/'build-v140'/n,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'],n
assert {str(p.relative_to(b)) for p in b.rglob('*') if p.is_file()}==set(expected)
print('verified',len(expected),'static files',len(files),'source files')
