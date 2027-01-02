"""Versioned static build: keep immediate rollback, omit unreferenced older worker releases only."""
from pathlib import Path
import json,hashlib,re,shutil
D=Path('dist');B=Path('build-v140')
old=json.load(open('docs/audit-v139/static-manifest.json'))
m={v['path']:v for v in old['entries']}
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
src=D/'rally.js'; digest=sha(src); name='rally-'+digest[:16]+'.js'
shutil.copy2(src,D/name)
html=(D/'index.html').read_text()
html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html).replace('Rally World V139','Rally World V140').replace('pwa-v139.js','pwa-v140.js')
(D/'index.html').write_text(html)
(D/'pwa-v140.js').write_text((D/'pwa-v139.js').read_text().replace('sw-v139.js','sw-v140.js'))
sw=(D/'sw-v139.js').read_text().replace('pwa-v139.js','pwa-v140.js').replace("p==='full-wrc-stage-worker-v139.js'","p==='full-wrc-stage-worker-v139.js'||p==='full-wrc-stage-worker-v140.js'").replace("p.includes('full-wrc-stage-worker-v139.js')","p.includes('full-wrc-stage-worker-v139.js')||p.includes('full-wrc-stage-worker-v140.js')")
(D/'sw-v140.js').write_text(sw)
active=src.read_text();rollback=(D/old['entry']).read_text()
keepers=set(re.findall(r'(?:full-wrc-stage-worker-v\d+|world-geometry-worker-[a-f0-9]{16})\.js',active+rollback))
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
retired += [k for k in m if re.fullmatch(r'full-wrc-stage-worker-v\d+\.js',k) and k not in keepers]
for k in retired:m.pop(k)
new=['index.html',name,'pwa-v140.js','sw-v140.js']+list(keepers)
if (D/'assets/full-wrc-v140').is_dir():new += [str(p.relative_to(D)) for p in sorted((D/'assets/full-wrc-v140').iterdir()) if p.is_file()]
for k in new:
 p=D/k;m[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
for k,v in m.items():
 p=D/k;assert p.is_file() and sha(p)==v['sha256'],k
 dest=B/k;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists() or sha(dest)!=v['sha256']:shutil.copy2(p,dest)
for p in B.rglob('*'):
 if p.is_file() and str(p.relative_to(B)) not in m:p.unlink()
assert {str(p.relative_to(B)) for p in B.rglob('*') if p.is_file()}==set(m)
dirs={str(Path(k).parent) for k in m};dirs|={str(p) for x in list(dirs) for p in Path(x).parents};dirs.discard('.')
estimated=((sum(512+((v['bytes']+511)//512)*512 for v in m.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
print('Estimated static tar bytes',estimated, 'headroom',256*1024**2-estimated)
assert estimated<256*1024**2
data={'entry':name,'entrySHA256':digest,'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
Path('docs/audit-v140/static-manifest.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
