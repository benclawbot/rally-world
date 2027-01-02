from pathlib import Path
import json,hashlib,re,shutil
D=Path('dist');B=Path('build-v136');old=json.load(open('docs/audit-v135/static-manifest.json'));m={v['path']:v for v in old['entries']}
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
src=D/'rally-v136-final.js';digest=sha(src);name='rally-'+digest[:16]+'.js';shutil.copy2(src,D/name)
# Preserve the previous stage-progress HUD element names; only versioned entrypoint/cache changes.
html=(D/'index.html').read_text();html=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{name}">',html);html=html.replace('Rally World V135','Rally World V136').replace('pwa-v135.js','pwa-v136.js')
(D/'index.html').write_text(html)
(D/'pwa-v136.js').write_text((D/'pwa-v135.js').read_text().replace('sw-v135.js','sw-v136.js'))
sw=(D/'sw-v135.js').read_text().replace('pwa-v135.js','pwa-v136.js').replace("p==='full-wrc-stage-worker-v135.js'","p==='full-wrc-stage-worker-v135.js'||p==='full-wrc-stage-worker-v136.js'").replace("p.includes('full-wrc-stage-worker-v132.js')","(p.includes('full-wrc-stage-worker-v132.js')||p.includes('full-wrc-stage-worker-v135.js')||p.includes('full-wrc-stage-worker-v136.js'))")
(D/'sw-v136.js').write_text(sw)
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
for k in retired:m.pop(k)
new=['index.html',name,'full-wrc-stage-worker-v136.js','pwa-v136.js','sw-v136.js']+[str(p.relative_to(D)) for p in sorted((D/'assets/full-wrc-v136').iterdir())]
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
Path('docs/audit-v136/static-manifest.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
print(name,estimated,data['headroom'])
