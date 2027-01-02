"""Build V141 with immediate V140 rollback, preserving source assets and verified inactive-only prune."""
from pathlib import Path
import json,hashlib,re,shutil,subprocess
D=Path('dist');B=Path('build-v141');A=Path('docs/audit-v141')
old=json.load(open('docs/audit-v140/static-manifest.json'));m={v['path']:v for v in old['entries']}
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
src=D/'rally.js';digest=sha(src);name='rally-'+digest[:16]+'.js';shutil.copy2(src,D/name)
html=(D/'index.html').read_text();html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html).replace('Rally World V140','Rally World V141').replace('pwa-v140.js','pwa-v141.js')
(D/'index.html').write_text(html)
(D/'pwa-v141.js').write_text((D/'pwa-v140.js').read_text().replace('sw-v140.js','sw-v141.js'))
sw=(D/'sw-v140.js').read_text().replace('pwa-v140.js','pwa-v141.js').replace("p==='full-wrc-stage-worker-v140.js'","p==='full-wrc-stage-worker-v140.js'||p==='full-wrc-stage-worker-v141.js'").replace("p.includes('full-wrc-stage-worker-v140.js')","p.includes('full-wrc-stage-worker-v140.js')||p.includes('full-wrc-stage-worker-v141.js')")
(D/'sw-v141.js').write_text(sw)
active=src.read_text();rollback=(D/old['entry']).read_text()
pattern=r'(?:full-wrc-stage-worker-v\d+|world-geometry-worker-[a-f0-9]{16})\.js'
keepers=set(re.findall(pattern,active+rollback))
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
retired += [k for k in m if re.fullmatch(pattern,k) and k not in keepers]
for k in retired:m.pop(k)
new=['index.html',name,'pwa-v141.js','sw-v141.js']+list(keepers)
white='assets/world/heightfield-white-ridge-v141.bin.gz'
if white.rsplit('/',1)[-1] in active:new.append(white)
for k in new:
 p=D/k;m[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
for k,v in m.items():assert (D/k).is_file() and sha(D/k)==v['sha256'],k
provisional={'entry':name,'entrySHA256':digest,'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
p=A/'static-manifest-unpruned.json';p.write_text(json.dumps(provisional,indent=2)+'\n')
subprocess.run(['python','tools/archive-v141/verify-static-prune.py',str(p),str(D),'tools/archive-v141/omit.json',str(A/'static-manifest.json')],check=True)
manifest=json.loads((A/'static-manifest.json').read_text());assert manifest['estimatedTarBytes']<256*1024**2
m={e['path']:e for e in manifest['entries']}
for k,v in m.items():
 p=D/k;dest=B/k;dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists() or sha(dest)!=v['sha256']:shutil.copy2(p,dest)
for p in B.rglob('*'):
 if p.is_file() and str(p.relative_to(B)) not in m:p.unlink()
assert {str(p.relative_to(B)) for p in B.rglob('*') if p.is_file()}==set(m)
print(name,manifest['headroom'],'bytes remaining',len(m),'files')
