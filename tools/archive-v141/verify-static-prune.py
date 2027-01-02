"""Audit 13 proven retired Rally World assets; never delete any source files.
Usage: python verify-static-prune.py CANDIDATE_MANIFEST CANDIDATE_DIST omit.json OUTPUT_MANIFEST
Run on final V141 candidate including its immediate rollback. Throws on any
new references or asset byte changes; does not stage/copy/remove files.
"""
import json,sys,hashlib,re,gzip
from pathlib import Path
manifest,dist,omit,out=map(Path,sys.argv[1:])
d=json.loads(manifest.read_text()); o=json.loads(omit.read_text())
assert len(o)==13 and sum(e['bytes'] for e in o)==10036705
m={e['path']:e for e in d['entries']}
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
for e in o:
 p=e['path']; assert m.get(p)==e,('missing/changed omission candidate',p)
 assert (dist/p).stat().st_size==e['bytes'] and sha(dist/p)==e['sha256'],p
retired={e['path'] for e in o}; kept={k:v for k,v in m.items() if k not in retired}
types={'.json','.js','.html','.css','.webmanifest','.txt','.md','.xml','.svg'}
checks=0
for p,e in kept.items():
 f=dist/p;assert f.stat().st_size==e['bytes'] and sha(f)==e['sha256'],('retained byte mismatch',p)
 if f.suffix not in types and not p.endswith(".json.gz"):continue
 checks+=1; s=gzip.open(f,"rt",encoding="utf8").read() if p.endswith(".json.gz") else f.read_text(errors='replace')
 for x in o:
  n=Path(x['path']).name; h=re.search(r'(?<=-)[a-f0-9]{12,}(?=\.)',n)
  assert n not in s and n.removesuffix('.gz') not in s and (not h or h[0] not in s),('dependency reference',p,n)
def tar_bytes(items):
 dirs={str(Path(k).parent) for k in items};dirs|={str(p) for x in list(dirs) for p in Path(x).parents};dirs.discard('.')
 return ((sum(512+((v['bytes']+511)//512)*512 for v in items.values())+512*(len(dirs)+1)+1024+10239)//10240)*10240
new_est=tar_bytes(kept);old_est=tar_bytes(m)
assert d['entry'] in kept and len([p for p in kept if re.fullmatch(r'rally-[a-f0-9]{16}\.js',p)])==2
d.update(files=len(kept),bytes=sum(v['bytes'] for v in kept.values()),estimatedTarBytes=new_est,headroom=256*1024**2-new_est,entries=[kept[k] for k in sorted(kept)],omittedInactiveEntries=d.get('omittedInactiveEntries',[])+sorted(retired))
out.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
print(json.dumps({'retainedExact':len(kept),'retainedTextFilesScanned':checks,'omissions':len(retired),'omittedExactBytes':sum(v['bytes'] for v in o),'priorTarBytes':old_est,'newTarBytes':new_est,'headroom':d['headroom']},indent=2))
