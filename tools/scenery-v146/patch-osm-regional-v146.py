"""Sequential source-only V146 extension. Preserves exact V145 worker/runtime kit logic, old source data and existing code."""
from pathlib import Path
import sys,re,json,hashlib,shutil
h=Path(__file__).resolve().parent;base=Path(sys.argv[1]);out=Path(sys.argv[2]);d=out/'dist';d.mkdir(parents=True,exist_ok=True)
src=h/'assets/full-wrc-v146-osm';allowed=json.loads((src/'manifest.json').read_text());ids=json.dumps(sorted(allowed),separators=(',',':'))
s=(base/'dist/rally.js').read_text();worker=re.search(r"new URL\('(full-wrc-stage-worker-v[^']+\.js)',location.href\)",s)[1]
a="  const osmRegional=['germany-ss17','monte-carlo-ss10','spain-ss03','wales-ss13'].includes(stage.id)?sidecarV137(stage,'assets/full-wrc-v145-osm/manifest.json','Mapped regional scenery'):null;"
b=a[:-5]+ids+".includes(stage.id)?sidecarV137(stage,'assets/full-wrc-v146-osm/manifest.json','Additional mapped regional scenery'):null;"
assert s.count(a)==1
s=s.replace(a,b);(d/'rally.js').write_text(s)
for f in (base/'dist').iterdir():
 if f.name in ['rally.js','index.html','assets']:continue
 p=d/f.name
 if not p.exists():p.symlink_to(f.resolve(),target_is_directory=f.is_dir())
(d/'assets').mkdir(exist_ok=True)
for f in (base/'dist/assets').iterdir():
 if f.name=='full-wrc-v146-osm':continue
 p=d/'assets'/f.name
 if not p.exists():p.symlink_to(f.resolve(),target_is_directory=f.is_dir())
p=d/'assets/full-wrc-v146-osm';p.mkdir(exist_ok=True)
for id in allowed:shutil.copyfile(src/(id+'.json.gz'),p/(id+'.json.gz'))
for file in ['manifest.json','ATTRIBUTION.txt']:shutil.copyfile(src/file,p/file)
html=(base/'dist/index.html').read_text()
a='Mapped regional scenery: © OpenStreetMap contributors (ODbL)</a></small>'
b='Mapped regional scenery: © OpenStreetMap contributors (ODbL)</a> · <a href="assets/full-wrc-v146-osm/ATTRIBUTION.txt" target="_blank" rel="noopener" style="color:inherit">Additional regions</a></small>'
assert html.count(a)==1
(d/'index.html').write_text(html.replace(a,b))
assert (d/worker).read_bytes()==(base/'dist'/worker).read_bytes()
print('runtime',hashlib.sha256((d/'rally.js').read_bytes()).hexdigest(),'worker unchanged',worker,hashlib.sha256((d/worker).read_bytes()).hexdigest())
