"""Stage exactly the public browser assets, not source/test files. Does not publish."""
from pathlib import Path
import argparse,hashlib,re,shutil
ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);out=ap.parse_args().destination.resolve()
root=Path(__file__).resolve().parents[2];dist=root/'dist'
if out==root or root in out.parents:raise SystemExit('Choose a fresh output directory outside the source checkout')
if out.exists():raise SystemExit('Refusing to overwrite an existing output')
out.mkdir(parents=True)
new=re.findall(r'<script src="(rally-[a-f0-9]{16}\.js)">',(dist/'index.html').read_text());assert len(new)==1
keep={new[0],'rally-cfb335d48d91ed8f.js'}
# V98 and V99 both use the same worker. Keep the preceding distinct worker as well
# so already-open V97 clients can still finish a queued geometry job during upgrades.
workers={'world-geometry-worker-a030aaa26fbb87cd.js'}
for entry in keep:
 assert hashlib.sha256((dist/entry).read_bytes()).hexdigest()[:16]==entry[6:-3],entry
 audio=set(re.findall(r'assets/rally-audio-[a-f0-9]{16}\.js',(dist/entry).read_text()));assert len(audio)==1
 for a in audio:assert hashlib.sha256((dist/a).read_bytes()).hexdigest()[:16]==Path(a).name[12:-3],a
 workers.update(re.findall(r"world-geometry-worker-[a-f0-9]{16}\.js",(dist/entry).read_text()))
for w in workers:
 assert hashlib.sha256((dist/w).read_bytes()).hexdigest()[:16]==w[22:-3],w
assert hashlib.sha256((dist/new[0]).read_bytes()).hexdigest()[:16]==new[0][6:-3]
budget=256*1024*1024;total=count=0
for p in sorted(dist.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(dist)
 if len(rel.parts)==1 and re.fullmatch(r'world-geometry-worker-[a-f0-9]{16}\.js',p.name) and p.name not in workers:continue
 if len(rel.parts)==1 and (p.name=='rally.js' or re.fullmatch(r'rally-[a-f0-9]{16}\.js',p.name) and p.name not in keep):continue
 d=out/rel;d.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,d) # Independent bytes: later source edits cannot mutate a staged release.
 total+=p.stat().st_size;count+=1
assert total<budget,(total,budget);assert all((out/k).exists() for k in keep|workers)
print(f'{count} files; {total:,} bytes ({total/1048576:.2f} MiB); {budget-total:,} bytes headroom; retained V98 and {new[0]}. No publication performed.')
