"""Publish content-addressed V113 from V112 manifest.
Keep all prior game assets and current/recent app entries.
Only omit oldest inactive JS from deployment as needed; Git retains history.
"""
from pathlib import Path
import hashlib,json,shutil,re,sys
ROOT=Path.cwd();D=ROOT/'dist';dest=Path(sys.argv[1]).resolve()
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=json.loads((ROOT/'docs/audit-v112/static-manifest.json').read_text())
assert len(prior['entries'])==316 and prior['entry']=='rally-d11d2b171178bbf5.js'
entries={r['path']:r for r in prior['entries']}
changed={'index.html','assets/stage-tour/manifest.json'}
for key,r in entries.items():
 p=D/key;assert p.exists(),key
 if key not in changed:assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],key
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[1]
assert sha(D/name).startswith(name[6:-3]);assert sha(D/name)==sha(D/'rally.js')
receipt=json.loads((ROOT/'docs/audit-v113/lidar-receipt.json').read_text())
new={'assets/stage-tour/'+receipt['pack'],'assets/stage-tour/LIDAR-SOURCES.txt',name}
for key in changed|new:
 p=D/key;entries[key]={'path':key,'bytes':p.stat().st_size,'sha256':sha(p)}
assert entries['assets/stage-tour/'+receipt['pack']]['sha256']==receipt['sha']
def archive_size(entries):
 dirs={str(Path(k).parent) for k in entries};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
 size=sum(512+((r['bytes']+511)//512)*512 for r in entries.values())+512*(len(dirs)+1)+1024
 return ((size+10239)//10240)*10240
old=['rally-b49caa2c487f222e.js','rally-9244ac61e9379782.js','rally-d08dc741a876bd55.js','rally-1ae08473b0658d58.js','rally-16db418392b169f4.js']
omit=[]
while archive_size(entries)>256*1024*1024-1024*1024 and old:
 key=old.pop(0)
 if key in entries:entries.pop(key);omit.append(key)
archive=archive_size(entries);assert archive<256*1024*1024,archive
assert all(key in entries for key in ['rally-d11d2b171178bbf5.js','rally-9d52aaadbf569206.js',name,'pwa-v109.js','sw-v109.js'])
assert all(r['path'] in entries for r in prior['entries'] if r['path'].startswith('assets/'))
if dest.exists():assert not any(dest.iterdir()),'fresh output required'
for key,r in entries.items():
 p=dest/key;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(D/key,p);assert sha(p)==r['sha256']
receipt={'files':len(entries),'bytes':sum(r['bytes'] for r in entries.values()),'estimatedTarBytes':archive,'cap':256*1024*1024,'headroom':256*1024*1024-archive,'entry':name,'entrySHA256':sha(D/name),'omittedOlderInactiveEntries':omit,'entries':[entries[k] for k in sorted(entries)]}
(ROOT/'docs/audit-v113/static-manifest.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='entries'}))
