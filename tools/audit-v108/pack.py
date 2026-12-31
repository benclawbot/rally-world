"""Stage the exact reviewed V107 public projection plus V108's new immutable
entry. Keep all previous V100/V101/V104 runtimes for live clients. No new asset
omissions, no source mutations, no network or publication.
"""
from pathlib import Path
import argparse,hashlib,json,re,shutil,tarfile,io
ROOT=Path(__file__).resolve().parents[2]
DIST=ROOT/'dist'
BASE=ROOT/'docs/audit-v107/static-manifest.json'
BASE_SHA='1ecff4675ca7b13abf4376894c3f14dd97c5194dc5244cee442509b44a3640d2'
CAP=256*1024*1024
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('dest',type=Path);ap.add_argument('--verify',action='store_true');ap.add_argument('--receipt',type=Path)
 a=ap.parse_args();dest=a.dest.resolve()
 need(hashlib.sha256(BASE.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==BASE_SHA,'V107 ledger changed')
 base=json.loads(BASE.read_text(encoding='utf8'));entries={r['path']:r for r in base['entries']}
 need(len(entries)==302,'unexpected previous inventory')
 html=(DIST/'index.html').read_text(encoding='utf8');names=re.findall(r'<script src="(rally-[a-f0-9]{16}\.js)">',html)
 need(len(names)==1 and '<title>Rally World V108 ' in html,'V108 shell identity')
 name=names[0];need(name not in entries,'new runtime must be immutable new file')
 digest=sha(DIST/name);need(digest.startswith(name[6:-3]) and sha(DIST/'rally.js')==digest,'runtime digest/alias mismatch')
 # only the shell and current runtime may differ. All old hosted paths remain.
 for key,old in entries.items():
  p=DIST/key;need(p.is_file() and not p.is_symlink(),f'missing original {key}')
  if key!='index.html':need(p.stat().st_size==old['bytes'] and sha(p)==old['sha256'],f'changed original asset {key}')
 entries['index.html']={'path':'index.html','bytes':(DIST/'index.html').stat().st_size,'sha256':sha(DIST/'index.html')}
 entries[name]={'path':name,'bytes':(DIST/name).stat().st_size,'sha256':digest}
 # No terrain worker changes in this release.
 workers=re.findall(r'world-geometry-worker-[a-f0-9]{16}\.js',(DIST/name).read_text(encoding='utf8'))
 need(len(workers)==1,'worker reference mismatch')
 worker=workers[0];need(worker in entries,'unchanged worker must already be hosted')
 wd=sha(DIST/worker);need(wd.startswith(worker[22:-3]),'worker hash mismatch')
 entries[worker]={'path':worker,'bytes':(DIST/worker).stat().st_size,'sha256':wd}

 need(dest!=DIST.resolve(),'must stage outside authoring dist')
 if not a.verify:
  need(not dest.exists() or not any(dest.iterdir()),'use fresh staging output')
  for p in sorted(entries):
   target=dest/p;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(DIST/p,target)
 actual={p.relative_to(dest).as_posix():p for p in dest.rglob('*') if p.is_file()}
 need(set(actual)==set(entries),'staged paths differ')
 for key,p in actual.items():
  need(p.stat().st_size==entries[key]['bytes'] and sha(p)==entries[key]['sha256'],f'staged digest mismatch {key}')
 # Archive size includes GNU tar blocks/directories and final record padding.
 dirs={str(Path(k).parent) for k in actual};dirs|={str(parent) for x in list(dirs) for parent in Path(x).parents};dirs.discard('.')
 size=sum(512+((p.stat().st_size+511)//512)*512 for p in actual.values())+512*(len(dirs)+1)+1024
 archive=((size+10239)//10240)*10240
 need(archive<CAP-12*1024*1024,'insufficient deployment headroom')
 receipt={'files':len(entries),'bytes':sum(r['bytes'] for r in entries.values()),'estimatedTarBytes':archive,'cap':CAP,'headroom':CAP-archive,'entry':name,'entrySHA256':digest,'entries':[entries[k] for k in sorted(entries)]}
 if a.receipt:a.receipt.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:v for k,v in receipt.items() if k!='entries'}))
if __name__=='__main__':main()
