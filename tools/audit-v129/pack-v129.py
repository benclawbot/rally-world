"""Project V129 plus the two previous immutable runtime generations."""
import json,hashlib,re,sys,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'dist';dest=Path(sys.argv[1]).resolve()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
old=json.load(open(ROOT/'docs/audit-v128/static-manifest.json'))
r={x['path']:x for x in old['entries']}
retired=['rally-a0b9d47695d65657.js']
for k in retired:r.pop(k)
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[1]
assert sha(D/name).startswith(name[6:-3]) and sha(D/name)==sha(D/'rally.js')
worker=re.search(r'world-geometry-worker-[a-f0-9]{16}\.js',(D/name).read_text())[0]
assert sha(D/worker).startswith(worker[22:-3])
for k,v in r.items():
 if k!='index.html':assert (D/k).is_file() and sha(D/k)==v['sha256'],k
for k in [name,'index.html',worker,'fullscreen-shell-v129.js','pwa-v129.js','sw-v129.js','assets/openworld/terrain-variety-v129.webp','assets/openworld/terrain-variety-v129.json']:
 p=D/k;r[k]={'path':k,'sha256':sha(p),'bytes':p.stat().st_size}
assert old['entry'] in r and 'rally-f5bf985429ff64ef.js' in r
dirs={str(Path(k).parent) for k in r};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
def estimate():return ((sum(512+((v['bytes']+511)//512)*512 for v in r.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
if estimate()>=256*1024**2:
 for k in [k for k in r if k.startswith('world-geometry-worker-') and all(k not in (D/j).read_text() for j in r if re.fullmatch(r'rally-[a-f0-9]{16}\.js',j))]:
  assert all(k not in (D/j).read_text() for j in r if re.fullmatch(r'rally-[a-f0-9]{16}\.js',j))
  r.pop(k);retired.append(k)
  if estimate()<256*1024**2:break
estimated=estimate();assert estimated<256*1024**2
assert not dest.exists() or not any(dest.iterdir())
for k,v in r.items():
 p=dest/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(D/k,p);assert sha(p)==v['sha256']
m={'entry':name,'entrySHA256':sha(D/name),'files':len(r),'bytes':sum(x['bytes'] for x in r.values()),'estimatedTarBytes':estimated,'headroom':256*1024**2-estimated,'omittedInactiveEntries':old.get('omittedInactiveEntries',[])+retired,'entries':[r[k] for k in sorted(r)]}
(ROOT/'docs/audit-v129/static-manifest.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
print({k:v for k,v in m.items() if k!='entries'})
