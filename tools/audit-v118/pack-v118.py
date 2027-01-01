"""Publish content-addressed V118 from V117 manifest.
Keep all prior game assets and current/recent app entries.
Only omit oldest inactive JS from deployment as needed; Git retains history.
"""
from pathlib import Path
import hashlib,json,shutil,re,sys
ROOT=Path.cwd();D=ROOT/'dist';dest=Path(sys.argv[1]).resolve()
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=json.loads((ROOT/'docs/audit-v117/static-manifest.json').read_text())
assert len(prior['entries'])==320 and prior['entry']=='rally-5df07c16e8b69a63.js'
entries={r['path']:r for r in prior['entries']}
changed={'index.html','manifest.webmanifest'}
for key,r in entries.items():
 p=D/key;assert p.exists(),key
 if key not in changed:assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],key
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[1]
assert sha(D/name).startswith(name[6:-3]);assert sha(D/name)==sha(D/'rally.js')
new={name,'fullscreen-shell-v117.js','pwa-v117.js','sw-v117.js'}
# Static fullscreen shell dependencies referenced by the entry page.
new|={p for p in re.findall(r'<script[^>]+src="([^"]+)"', (D/'index.html').read_text()) if p.endswith('.js') and not p.startswith(('http:', 'https:')) and (D/p).is_file()}
worker=re.search(r'world-geometry-worker-[a-f0-9]{16}\.js',(D/'rally.js').read_text())[0]
assert sha(D/worker).startswith(worker.removeprefix('world-geometry-worker-').removesuffix('.js'));new.add(worker)
# Optional small erosion data assets if the bake chooses external files.
new|={p.relative_to(D).as_posix() for p in (D/'assets').glob('erosion-v114*') if p.is_file()}
for key in changed|new:
 p=D/key;entries[key]={'path':key,'bytes':p.stat().st_size,'sha256':sha(p)}
def archive_size(entries):
 dirs={str(Path(k).parent) for k in entries};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
 size=sum(512+((r['bytes']+511)//512)*512 for r in entries.values())+512*(len(dirs)+1)+1024
 return ((size+10239)//10240)*10240
old=['rally-8be07272451bed04.js','rally-1f3230700dbbe31d.js','rally-ece48caef9100ad8.js']
omit=[]
while archive_size(entries)>256*1024*1024-1024*1024 and old:
 key=old.pop(0)
 if key in entries:entries.pop(key);omit.append(key)
archive=archive_size(entries);assert archive<256*1024*1024,archive
assert all(key in entries for key in ['rally-75fb512b7fefd377.js','rally-5df07c16e8b69a63.js',name,worker,'pwa-v109.js','sw-v109.js'])
assert all(r['path'] in entries for r in prior['entries'] if r['path'].startswith('assets/'))
if dest.exists():assert not any(dest.iterdir()),'fresh output required'
for key,r in entries.items():
 p=dest/key;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(D/key,p);assert sha(p)==r['sha256']
receipt={'files':len(entries),'bytes':sum(r['bytes'] for r in entries.values()),'estimatedTarBytes':archive,'cap':256*1024*1024,'headroom':256*1024*1024-archive,'entry':name,'entrySHA256':sha(D/name),'omittedOlderInactiveEntries':omit,'entries':[entries[k] for k in sorted(entries)]}
(ROOT/'docs/audit-v118/static-manifest.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='entries'}))
