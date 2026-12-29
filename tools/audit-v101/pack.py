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
DOC=ROOT/'docs/audit-v101'
BASE=ROOT/'docs/audit-v100/static-manifest.json'
BASE_SHA='c3a7df9dd96e4e3b1e5abe3d9bdc597026062ba0fbd1141e3ee2b704aa823c65'
PRIOR_LEDGER=ROOT/'docs/audit-v100/omission-ledger.json'
PRIOR_LEDGER_SHA='2668958edc17492cd28315e2871a30c54b6ba26884a8cae26566bc126be5e94a'
ACTIVE_SHA='e8f096ff53d451954535d3d9537e0cabc61b635b0040e5dac6485baced33d7ec'
ACTIVE='rally-'+ACTIVE_SHA[:16]+'.js'
PREVIOUS='rally-19538af1b1d5d1c0.js'
RETIRED='rally-cfb335d48d91ed8f.js'
SOURCE_HISTORY=(
 '579509b4ba501fdbff1dfb90d42ca8ddbb348fe95a09b442cfe638c2901886d8',
 '89b1c972ecf95f0dd402ea077e3201b74f4d6db5837a3f20caad545633426df9',
 'a685ceba9f3bcc3459ca6a0844256f41912269c9737bf1e8120cd4ccf68fe809',
 'cd70af236c393b43c889055439fb2c917b0cd6f9dca26f65966d2345598bffa6',
 'cec9a8873de3149b5502e4c345fbeab2650849dbaa9f21d36a8266597f7ba5ce')
GH_LAYOUT=ROOT/'docs/audit-v100/github-source-layout.json'
GH_LAYOUT_SHA='067837e06a7c72016a7db043f1a57a4ea2a501c6cdb438085cfadfb82d6bc3d9'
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
 demand(file_sha(BASE)==BASE_SHA and file_sha(PRIOR_LEDGER)==PRIOR_LEDGER_SHA,'V100 source/public identities changed')
 m=json.loads(BASE.read_text());l=json.loads(PRIOR_LEDGER.read_text())
 demand(m['files']==295 and m['gnuTarWithDirectories']==226385920 and len(l['omissions'])==131,'V100 receipt changed')
 rows=m['entries']+l['omissions']
 demand(len({r['path'] for r in rows})==426,'V100 archive/omission sets overlap')
 return {r['path']:{'bytes':r['bytes'],'sha256':r['sha256']} for r in rows}
def roots(base):
 return sorted(p for p in base if p in (ACTIVE,PREVIOUS) or p.endswith(('.json','.webmanifest','.html','.css')) or p.endswith('.js') and not re.fullmatch(r'rally(?:-[a-f0-9]{16})?\.js',p))
def source_check():
 old=previous();src=inventory(DIST)
 for p,row in old.items():
  demand(p in src,'missing previous source asset: '+p)
  if p=='index.html':
   raw=(DIST/p).read_bytes();demand(raw.count(b'<title>Rally World V101 ')==1 and raw.count(ACTIVE.encode())==1,'invalid V101 entry shell')
   before=raw.replace(b'<title>Rally World V101 ',b'<title>Rally World V100 ',1).replace(ACTIVE.encode(),PREVIOUS.encode(),1)
   demand(SHA(before)==row['sha256'] and src[p]['sha256']==SHA(raw),'unexpected shell edits')
  else:demand(src[p]==row,'unexpected V100 asset mutation: '+p)
 source_only={'rally-'+h[:16]+'.js':h for h in SOURCE_HISTORY}
 portable={}
 if GH_LAYOUT.exists() or (ROOT/'tools/audit-v100/github-build.py').exists() or (ROOT/'tools/release-v85/assemble-assets.cjs').exists():
  demand(GH_LAYOUT.is_file() and not GH_LAYOUT.is_symlink() and file_sha(GH_LAYOUT)==GH_LAYOUT_SHA,'unexpected portable history manifest')
  rows=json.loads(GH_LAYOUT.read_text())['historicalGitHubOnly'];demand(len(rows)==112,'portable history count')
  portable={r['path']:{'bytes':r['bytes'],'sha256':r['sha256']} for r in rows}
  demand(len(portable)==112 and not set(portable).intersection(set(old)|set(source_only)|{'rally.js',ACTIVE}),'overlapping history')
 for p,h in source_only.items():demand(p in src and src[p]['sha256']==h,'changed historical entry: '+p)
 for p,row in portable.items():demand(src.get(p)==row,'changed historical portable source: '+p)
 demand(set(src)==set(old)|set(source_only)|set(portable)|{ACTIVE,'rally.js'},'new/absent source assets require explicit review')
 demand(src[ACTIVE]['sha256']==ACTIVE_SHA and src['rally.js']==src[ACTIVE],'incorrect immutable/canonical runtime')
 # Only the entry from two prior distinct runtime generations rotates out. V100
 # and its complete inputs stay available to an existing tab or offline shell.
 base=dict(old);base.pop(RETIRED);base[ACTIVE]=src[ACTIVE];base['index.html']=src['index.html']
 return base,src
def runtime_proof(folder):
 return json.loads(subprocess.check_output(['node',str(ROOT/'tools/audit-v101/runtime-dependencies.cjs'),str(folder)]))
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
 return {'format':'rally-world-static-files-v1','game':'Rally World V101','files':len(files),'bytes':raw,'cap':CAP,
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
