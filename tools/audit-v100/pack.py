"""REL02: deterministic, pinned, fail-closed hosted asset projection. No publication.

dist/ is the complete source/authoring tree. build/ is a generated public projection.
A deliberate --draft operation prepares a candidate ledger for human/code review;
ordinary staging does NOT discover and silently prune anything.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,re,shutil,subprocess,tarfile
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[2]
DIST=ROOT/'dist'
DOC=ROOT/'docs/audit-v100'
BASE=ROOT/'docs/audit-v99/static-manifest.json'
BASE_SHA='63fc3a885512603f890d28e08a5fd32de9fc8de40dfb431709dafcfc02e32861'
ACTIVE='rally-19538af1b1d5d1c0.js'
PREVIOUS='rally-cfb335d48d91ed8f.js'
CAP=256*1024*1024
ALIASES={'assets/forest.webp','assets/boughs.webp','assets/bark.jpg'}
FINGERPRINT=re.compile(r'-([0-9a-f]{10,64})\.(?:bin\.gz|raw\.gz|webp|png|jpg|jpeg)$')
SHA=lambda b:hashlib.sha256(b).hexdigest()
def demand(condition,reason):
 if not condition:raise ValueError(reason)
def file_sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def json_bytes(obj):return (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
def inventory(folder):
 paths=list(folder.rglob('*'))
 demand(not any(p.is_symlink() for p in paths),'symlink in source/staging tree')
 return {p.relative_to(folder).as_posix():{'bytes':p.stat().st_size,'sha256':file_sha(p)} for p in sorted(paths) if p.is_file()}
def previous():
 demand(file_sha(BASE)==BASE_SHA,'V99 publication manifest changed')
 m=json.loads(BASE.read_text())
 demand(m['files']==426 and m['gnuTarWithDirectories']==267827200,'V99 receipt changed')
 return {r['path']:{'bytes':r['bytes'],'sha256':r['sha256']} for r in m['entries']}
def roots(base):
 return sorted(p for p in base if p in (ACTIVE,PREVIOUS) or p.endswith(('.json','.webmanifest','.html','.css')) or p.endswith('.js') and not re.fullmatch(r'rally(?:-[a-f0-9]{16})?\.js',p))
def source_check():
 old=previous();src=inventory(DIST)
 for p,row in old.items():
  demand(p in src,'missing previous public source asset: '+p)
  if p=='index.html':
   raw=(DIST/p).read_bytes();demand(raw.count(b'<title>Rally World V100 ')==1,'missing unique V100 shell title')
   before=raw.replace(b'<title>Rally World V100 ',b'<title>Rally World V99 ',1)
   demand(SHA(before)==row['sha256'],'unexpected shell edits')
  else:demand(src[p]==row,'unexpected V99 asset mutation: '+p)
 # The prior V99 projection excluded other historical entry scripts; preserve
 # them and the canonical editable runtime in the source tree, never stage them.
 extra=set(src)-set(old)
 demand(all(re.fullmatch(r'rally(?:-[a-f0-9]{16})?\.js',p) for p in extra),'new source assets require a new explicit deployment audit: '+str(sorted(extra)))
 demand(src['rally.js']['sha256']==old[ACTIVE]['sha256'],'canonical runtime differs from immutable entry')
 for p in extra:
  if p!='rally.js':demand(src[p]['sha256'].startswith(p[6:-3]),'historical JS digest mismatch: '+p)
 return old,src
def runtime_proof(folder):
 return json.loads(subprocess.check_output(['node',str(ROOT/'tools/audit-v100/runtime-dependencies.cjs'),str(folder)]))
def candidates(base,texts):
 joined=b'\n'.join(texts.values())
 found=[]
 for p,row in base.items():
  match=FINGERPRINT.search(p)
  if p.startswith('assets/') and match and match[1].encode() not in joined:
   found.append({'path':p,**row,'reason':'unreferenced-fingerprint','token':match[1]})
 # This is a separate explicit exception, not an "unreferenced" claim. Actual
 # ks() resolves these logical names to hashed originals before network fallback,
 # including empty BUNDLE; legacy inline payloads are still consumed as supplied.
 for p in sorted(ALIASES):
  demand(all(p.split('/')[-1].encode() not in text for k,text in texts.items() if k not in (ACTIVE,PREVIOUS)), 'new non-loader reference to logical alias: '+p)
  for k in (ACTIVE,PREVIOUS):demand(texts[k].count(p.split('/')[-1].encode())==3,'logical alias use changed: '+p)
  found.append({'path':p,**base[p],'reason':'logical-texture-always-remapped'})
 return sorted(found,key=lambda r:r['path'])
def compressed_references(base,omissions):
 # Binary geometry payloads may contain embedded JSON/metadata. Scan their
 # decompressed bytes conservatively too; overlaps preserve split tokens.
 # Only eligible pruning tokens are searched, so incidental matches keep files.
 tokens=[r['token'].encode() for r in omissions if 'token' in r]
 pattern=re.compile(b'|'.join(map(re.escape,tokens))) if tokens else None
 omitted={r['path'] for r in omissions};hits={}
 if pattern:
  for p in sorted(base):
   if not p.endswith('.gz') or p in omitted:continue
   with gzip.open(DIST/p,'rb') as f:
    tail=b''
    while (chunk:=f.read(2*1024*1024)):
     block=tail+chunk
     for m in pattern.finditer(block):hits.setdefault(m[0].decode(),set()).add(p)
     tail=block[-128:]
 return {k:sorted(v) for k,v in sorted(hits.items())}
class Shell(HTMLParser):
 def __init__(self):super().__init__();self.urls=[]
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if v and (k=='src' or k=='href' and tag=='link' or k=='poster'):
    self.urls.append(v)
def manifest_references(base,texts):
 # Include all public JSON, not only the current manifest. Resolve exact string
 # values against the repo's path namespaces; fingerprint scan is in addition
 # to this, because some paths are synthesized from hashes, not literal strings.
 refs=set()
 def strings(v):
  if isinstance(v,str):yield v
  elif isinstance(v,dict):
   for key,val in v.items():yield key;yield from strings(val)
  elif isinstance(v,list):
   for val in v:yield from strings(val)
 for p,b in texts.items():
  if p.endswith(('.json','.webmanifest')):
   for v in strings(json.loads(b)):
    for q in (v,'assets/'+v,Path(p).parent.as_posix()+'/'+v):
     if q in base:refs.add(q)
  elif p.endswith('.html'):
   h=Shell();h.feed(b.decode())
   for v in h.urls+re.findall(r'url\(["\']?([^"\')]+)',b.decode()):
    u=urlsplit(v)
    if u.scheme or u.netloc or not u.path:continue
    q=u.path.removeprefix('./').removeprefix('/')
    demand(q in base,'shell references missing local path: '+q);refs.add(q)
 return sorted(refs)
def audit():
 base,src=source_check();scan=roots(base);texts={p:(DIST/p).read_bytes() for p in scan}
 manifest=manifest_references(base,texts);runtime=runtime_proof(DIST);real={r['file'] for r in runtime['files']}
 proposed=candidates(base,texts)
 # A coincidental embedded reference is a retain decision, never grounds to
 # prune. Explicit metadata or executed path intersection is similarly retained.
 compressed=compressed_references(base,proposed)
 safe=[r for r in proposed if r['path'] not in real and r['path'] not in manifest and r.get('token') not in compressed]
 demand(ALIASES.issubset({r['path'] for r in safe}),'could not prove every alias exception')
 return {'format':'rally-world-public-omission-ledger-v1','baseManifestSHA256':BASE_SHA,'currentEntry':ACTIVE,'previousEntry':PREVIOUS,
  'scanRoots':{p:src[p]['sha256'] for p in scan},'directManifestPaths':manifest,
  'runtimeProofSHA256':SHA(json_bytes(runtime)),'compressedMetadataTokenReferences':compressed,
  'omissions':safe},runtime,base,src
def stage_manifest(folder):
 files=inventory(folder)
 class Counter:
  n=0
  def write(self,b):self.n+=len(b);return len(b)
 counter=Counter()
 with tarfile.open(fileobj=counter,mode='w|',format=tarfile.GNU_FORMAT) as t:
  for p in sorted(folder.rglob('*')):
   info=t.gettarinfo(str(p),arcname=p.relative_to(folder).as_posix())
   info.uid=info.gid=info.mtime=0;info.uname=info.gname='';info.mode=0o755 if info.isdir() else 0o644
   if info.isfile():
    with p.open('rb') as f:t.addfile(info,f)
   else:t.addfile(info)
 headroom=CAP-counter.n
 demand(headroom>=0.15*CAP,'REL02 archive headroom below 15%: '+str(headroom))
 raw=sum(r['bytes'] for r in files.values())
 return {'format':'rally-world-static-files-v1','game':'Rally World V100','files':len(files),'bytes':raw,'cap':CAP,
  'headroomBytes':CAP-raw,'gnuTarWithDirectories':counter.n,'tarHeadroomBytes':headroom,
  'tarHeadroomPercent':round(100*headroom/CAP,5),'ordering':'relative path, lexicographic on path components',
  'entries':[{'path':p,**r} for p,r in files.items()]}
def main():
 p=argparse.ArgumentParser();p.add_argument('destination',type=Path,nargs='?');p.add_argument('--draft',type=Path);p.add_argument('--verify',action='store_true');p.add_argument('--receipt',type=Path)
 args=p.parse_args();audited,runtime,base,src=audit()
 if args.draft:
  # Only produce a proposed ledger; a reviewer must explicitly accept it.
  demand(not args.destination and not args.verify and not args.receipt,'draft mode is audit only')
  demand(not args.draft.exists(),'draft already exists')
  args.draft.write_bytes(json_bytes(audited))
  print('Draft only:',len(audited['omissions']),sum(r['bytes'] for r in audited['omissions']),'bytes; review before adopting.');return
 pinned=json.loads((DOC/'omission-ledger.json').read_text())
 demand(audited==pinned,'audited dependency graph/omission identity changed; review a new ledger, do not prune automatically')
 demand(json_bytes(runtime)==(DOC/'runtime-paths.json').read_bytes(),'runtime dependency proof changed')
 demand(args.destination is not None,'staging destination required')
 out=args.destination.resolve();demand(out!=DIST and DIST not in out.parents and out!=ROOT,'refusing to write source')
 wanted=set(base)-{r['path'] for r in pinned['omissions']}
 if not args.verify:
  demand(not out.exists(),'staging directory must be fresh')
  for rel in sorted(wanted):
   dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(DIST/rel,dst)
 actual=inventory(out)
 demand(actual=={p:src[p] for p in wanted},'staging path or byte parity failed')
 # Execute the path resolver against the exact pruned deployment as well.
 demand(runtime_proof(out)==runtime,'staged runtime paths differ')
 receipt=stage_manifest(out)
 if args.receipt:args.receipt.write_bytes(json_bytes(receipt))
 else:demand(json_bytes(receipt)==(DOC/'static-manifest.json').read_bytes(),'static receipt changed')
 print(f"PASS {receipt['files']} files; {receipt['bytes']:,} raw; {receipt['gnuTarWithDirectories']:,} tar; {receipt['tarHeadroomBytes']:,} bytes free ({receipt['tarHeadroomPercent']}%); no source pruning.")
if __name__=='__main__':main()
