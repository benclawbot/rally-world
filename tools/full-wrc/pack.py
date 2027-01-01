"""Build the public static projection with two compatible runtime generations."""
import json,hashlib,re,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; D=ROOT/'dist'; dest=Path(sys.argv[1]).resolve()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
old=json.load(open(ROOT/'docs/audit-v131/static-manifest.json'))
r={x['path']:x for x in old['entries']}
name=re.findall(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[0]
assert sha(D/name).startswith(name[6:-3]) and sha(D/name)==sha(D/'rally.js')
retired=[k for k in r if re.fullmatch(r'rally-[a-f0-9]{16}\.js',k) and k!=old['entry']]
for k in retired:r.pop(k)
for k,v in r.items():
 if k!='index.html':assert (D/k).is_file() and sha(D/k)==v['sha256'],k
for k in [name,'index.html','full-wrc-stage-worker-v132.js','fullscreen-shell-v132.js','pwa-v132.js','sw-v132.js']+[str(p.relative_to(D)) for p in (D/'assets/full-wrc-v132').iterdir() if p.is_file()]:
 p=D/k;r[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
# Remove only inactive worker generations.
for k in [k for k in r if k.startswith('world-geometry-worker-') and all(k not in (D/j).read_text() for j in r if re.fullmatch(r'rally-[a-f0-9]{16}\.js',j))]:
 r.pop(k);retired.append(k)
dirs={str(Path(k).parent) for k in r};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
estimated=((sum(512+((v['bytes']+511)//512)*512 for v in r.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
assert estimated<256*1024**2,estimated
assert not dest.exists() or not any(dest.iterdir())
for k,v in r.items():
 p=dest/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(D/k,p);assert sha(p)==v['sha256']
m={'entry':name,'entrySHA256':sha(D/name),'files':len(r),'bytes':sum(x['bytes'] for x in r.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[r[k] for k in sorted(r)]}
(ROOT/'docs/audit-v132/static-manifest.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
print({k:v for k,v in m.items() if k!='entries'})
