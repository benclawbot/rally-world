from pathlib import Path
import json,hashlib,re,shutil
D=Path('dist');B=Path('build');old=json.load(open('docs/audit-v134/static-manifest.json'));m={v['path']:v for v in old['entries']}
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[1]
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(D/name)==sha(D/'rally.js') and sha(D/name).startswith(name[6:-3])
retired=[k for k in m if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
for k in retired:
 m.pop(k);p=B/k;assert p.parent.resolve()==B.resolve();p.unlink()
new=['index.html',name,'full-wrc-stage-worker-v135.js','pwa-v135.js','sw-v135.js']+[str(p.relative_to(D)) for p in sorted((D/'assets/full-wrc-v135').iterdir())]
for k in new:
 p=D/k;dest=B/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);m[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
for k,v in m.items():assert (B/k).is_file() and sha(B/k)==v['sha256'],k
files={str(p.relative_to(B)) for p in B.rglob('*') if p.is_file()};assert files==set(m),(files-set(m),set(m)-files)
dirs={str(Path(k).parent) for k in m};dirs|={str(p) for x in list(dirs) for p in Path(x).parents};dirs.discard('.')
estimated=((sum(512+((v['bytes']+511)//512)*512 for v in m.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
assert estimated<256*1024**2
data={'entry':name,'entrySHA256':sha(D/name),'files':len(m),'bytes':sum(v['bytes'] for v in m.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[m[k] for k in sorted(m)]}
Path('docs/audit-v135/static-manifest.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
print(name,estimated,data['headroom'])
