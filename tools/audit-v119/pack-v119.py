"""Rally World V119 public projection. Stages and geography remain exact.
Retain all active V118 dependencies and recent hashed runtimes; omit only
historical authoring atlases/dormant runtimes identified by source audit.
HQ assets not in the Site package use verified first-party GitHub chunks.
"""
import hashlib,json,shutil,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2];d=root/'dist';out=Path(sys.argv[1]).resolve()
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def row(p):
 f=d/p;return {'path':p,'bytes':f.stat().st_size,'sha256':sha(f)}
old=json.loads((root/'docs/audit-v118/static-manifest.json').read_text());assert old['entry']=='rally-350f3b2c726ae205.js'
entries={r['path']:r for r in old['entries']}
html=(d/'index.html').read_text();entry=re.search(r'<script src="(rally-[a-f0-9]{16}\.js)">',html)[1];assert sha(d/entry).startswith(entry[6:-3]); assert sha(d/'rally.js')==sha(d/entry)
new={entry};worker=re.search(r'world-geometry-worker-[a-f0-9]{16}\.js',(d/'rally.js').read_text())[0];new.add(worker)
assert sha(d/worker).startswith(worker.split('-')[-1][:-3])
for r in entries.values():
 p=r['path']
 if p in ('index.html','manifest.webmanifest'):continue
 assert (d/p).is_file() and sha(d/p)==r['sha256'],p
# Prefer V117 + V118 and V116 if space. Retain all their live assets.
inactive=['rally-1f3230700dbbe31d.js','rally-ece48caef9100ad8.js']
# These are archived authoring inputs named as sourceAtlas/baseAtlas in
# provenance-only manifests; no retained runtime, service worker, worker or
# shell references them or their provenance manifests. Original repo retains.
provenance={'assets/openworld/world-surfaces-cc0-v63.webp':'world-surfaces-cc0-v66.json',
'assets/openworld/world-surfaces-v62.webp':'world-surfaces-cc0-v63.json',
'assets/scenery/architecture-detail-401ef568b4f063.webp':'architecture-detail-cc0-v63.json'}
kept_scripts=[p for p in entries if p.endswith('.js') and p not in inactive]+[entry,worker,'index.html','manifest.webmanifest']
script='\n'.join((d/p).read_text() for p in set(kept_scripts))
for p in provenance:
 assert Path(p).name not in script,p
 for x in json.loads((root/'docs/audit-v118/static-manifest.json').read_text())['entries']:
  rel=x['path']
  if not rel.endswith('.json') or not (d/rel).is_file():continue
  body=(d/rel).read_text()
  if Path(p).name in body:
   assert Path(rel).name==provenance[p],(p,rel)
omit=[]
for p in inactive+list(provenance):
 if p in entries:entries.pop(p);omit.append(p)
# Same-site common first stage texture and a smaller local environment asset.
# Other high-res maps are individually SHA verified from user-owned repository.
# Select explicit full-resolution files chosen by the caller, not all 102 MiB.
bundled=sys.argv[2:]
for p in bundled:
 q='assets/full-v119/'+p; assert (d/q).is_file(),q;new.add(q)
for p in new|{'index.html','manifest.webmanifest'}:entries[p]=row(p)
# All hashes for current and prior entries preserved.
for p in [entry,old['entry'],'rally-5df07c16e8b69a63.js','rally-75fb512b7fefd377.js',worker,'assets/openworld/world-surfaces-cc0-v66.webp']:
 assert p in entries,p
def size(entries):
 dirs={str(Path(k).parent) for k in entries};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
 n=sum(512+((r['bytes']+511)//512)*512 for r in entries.values())+512*(len(dirs)+1)+1024
 return ((n+10239)//10240)*10240
cap=256*1024**2;total=size(entries);assert total<cap,(total, cap)
assert out!=d and (not out.exists() or not any(out.iterdir()))
for p,r in entries.items():
 q=out/p;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(d/p,q);assert sha(q)==r['sha256']
receipt={'files':len(entries),'bytes':sum(r['bytes'] for r in entries.values()),'estimatedTarBytes':total,'cap':cap,'headroom':cap-total,'entry':entry,'entrySHA256':sha(d/entry),'omittedInactiveArchivePaths':omit,'bundledFullResolution':bundled,'entries':[entries[k] for k in sorted(entries)]}
(root/'docs/audit-v119/static-manifest.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='entries'}))
