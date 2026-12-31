"""Build V110 deployment from V109 static manifest + approved assets.
Only three oldest inactive hashed JS releases excluded; every prior asset path
and the two latest prior entry scripts remain. Source repository untouched.
"""
from pathlib import Path
import hashlib,json,shutil,re,sys
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'dist';dest=Path(sys.argv[1]).resolve()
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=ROOT/'docs/audit-v109/static-manifest.json';prior=json.loads(base.read_text());entries={r['path']:r for r in prior['entries']}
assert len(entries)==311 and prior['entry']=='rally-16db418392b169f4.js'
omit=['rally-19538af1b1d5d1c0.js','rally-e8f096ff53d45195.js','rally-183dbc94bdb47efe.js']
for key,r in entries.items():
 p=D/key;assert p.exists(),key
 if key!='index.html':assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],key
for f in omit:entries.pop(f)
name=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',(D/'index.html').read_text())[1]
assert sha(D/name).startswith(name[6:-3]);assert sha(D/name)==sha(D/'rally.js')
credits=json.loads((ROOT/'docs/audit-v110/vegetation-sources.json').read_text());newpaths=['assets/'+x['newPath'] for x in credits['assets']]
newpaths+=['assets/openworld/world-macro-ground-v110.webp']
for key in ['index.html',name]+newpaths:
 p=D/key;entries[key]={'path':key,'bytes':p.stat().st_size,'sha256':sha(p)}
assert all(key in entries for key in ['rally-16db418392b169f4.js','rally-d08dc741a876bd55.js',name,'pwa-v109.js','sw-v109.js'])
assert all(r['path'] in entries for r in prior['entries'] if r['path'].startswith('assets/'))
if dest.exists():assert not any(dest.iterdir()),'fresh output required'
for key,r in entries.items():
 p=dest/key;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(D/key,p);assert sha(p)==r['sha256']
dirs={str(Path(k).parent) for k in entries};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
size=sum(512+((r['bytes']+511)//512)*512 for r in entries.values())+512*(len(dirs)+1)+1024
archive=((size+10239)//10240)*10240;assert archive<256*1024*1024,archive
receipt={'files':len(entries),'bytes':sum(r['bytes'] for r in entries.values()),'estimatedTarBytes':archive,'cap':256*1024*1024,'headroom':256*1024*1024-archive,'entry':name,'entrySHA256':sha(D/name),'omittedOlderInactiveEntries':omit,'entries':[entries[k] for k in sorted(entries)]}
(ROOT/'docs/audit-v110/static-manifest.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='entries'}))
