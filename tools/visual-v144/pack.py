"""V144 safe static manifest successor. Run from isolated combined candidate root
after native checks. Explicit extra list is required for each new runtime asset."""
from pathlib import Path
import json,hashlib,re,shutil,sys
D=Path('dist');B=Path('build-v144');A=Path('docs/audit-v144');A.mkdir(parents=True,exist_ok=True)
old=json.load(open('docs/audit-v143/static-manifest.json'));m={v['path']:v for v in old['entries']}
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
src=D/'rally.js';digest=sha(src);name='rally-'+digest[:16]+'.js';shutil.copy2(src,D/name)
html=(D/'index.html').read_text();html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html).replace('Rally World V143','Rally World V144').replace('pwa-v143.js','pwa-v144.js')
(D/'index.html').write_text(html)
(D/'pwa-v144.js').write_text((D/'pwa-v143.js').read_text().replace('sw-v143.js','sw-v144.js'))
sw=(D/'sw-v143.js').read_text().replace('pwa-v143.js','pwa-v144.js')
active=src.read_text();rollback=(D/old['entry']).read_text()
pattern=r'(?:full-wrc-stage-worker-v\d+|world-geometry-worker-[a-f0-9]{16})\.js'
keepers=set(re.findall(pattern,active+rollback))
if 'full-wrc-stage-worker-v144.js' in keepers:
 sw=sw.replace("p==='full-wrc-stage-worker-v143.js'","p==='full-wrc-stage-worker-v143.js'||p==='full-wrc-stage-worker-v144.js'").replace("p.includes('full-wrc-stage-worker-v143.js')","p.includes('full-wrc-stage-worker-v143.js')||p.includes('full-wrc-stage-worker-v144.js')")
(D/'sw-v144.js').write_text(sw)
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
retired += [k for k in m if re.fullmatch(pattern,k) and k not in keepers]
for k in retired:m.pop(k)
new=['index.html',name,'pwa-v144.js','sw-v144.js']+list(keepers)+sys.argv[1:]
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
assert estimated<256*1024**2,(estimated,256*1024**2)
out={'entry':name,'entrySHA256':digest,'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
(A/'static-manifest.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(name,out['headroom'],'bytes headroom',len(m),'files')
