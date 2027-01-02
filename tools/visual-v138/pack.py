from pathlib import Path
import json,hashlib,re,shutil
D=Path('dist');B=Path('build-v138');old=json.load(open('docs/audit-v137/static-manifest.json'));m={v['path']:v for v in old['entries']}
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
src=D/'rally-v138-final.js';digest=sha(src);name='rally-'+digest[:16]+'.js';shutil.copy2(src,D/name)
html=(D/'index.html').read_text();html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html);html=html.replace('Rally World V137','Rally World V138').replace('pwa-v137.js','pwa-v138.js')
(D/'index.html').write_text(html)
(D/'pwa-v138.js').write_text((D/'pwa-v137.js').read_text().replace('sw-v137.js','sw-v138.js'))
sw=(D/'sw-v137.js').read_text().replace('pwa-v137.js','pwa-v138.js').replace("p==='full-wrc-stage-worker-v137.js'","p==='full-wrc-stage-worker-v137.js'||p==='full-wrc-stage-worker-v138.js'").replace("p.includes('full-wrc-stage-worker-v137.js')","p.includes('full-wrc-stage-worker-v137.js')||p.includes('full-wrc-stage-worker-v138.js')")
(D/'sw-v138.js').write_text(sw)
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
for k in retired:m.pop(k)
new=['index.html',name,'full-wrc-stage-worker-v138.js','pwa-v138.js','sw-v138.js']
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
assert estimated<256*1024**2
data={'entry':name,'entrySHA256':digest,'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
Path('docs/audit-v138/static-manifest.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
print(name,estimated,data['headroom'])
