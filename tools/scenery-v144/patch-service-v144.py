from pathlib import Path
import sys,re,hashlib
h=Path(__file__).resolve().parent;base=Path(sys.argv[1]);out=Path(sys.argv[2]);wnew=sys.argv[3] if len(sys.argv)>3 else 'full-wrc-stage-worker-v144-service.js'
d=out/'dist';d.mkdir(parents=True,exist_ok=True);s=(base/'dist/rally.js').read_text()
old=re.search(r"new URL\('(full-wrc-stage-worker-v[^']+\.js)',location.href\)",s)[1]
anchor='  stats.eventKitV144=events;'
def patch(s):
 assert s.count(anchor)==1
 kit=(h/'service-kit-v144.js').read_text()
 return s.replace(anchor,anchor+'\n  if(["finland-ss02","portugal-ss02","germany-ss17","monte-carlo-ss04"].includes(stage.id)){\n'+kit+'\n  }')
(d/'rally.js').write_text(patch(s).replace(old,wnew));(d/wnew).write_text(patch((base/'dist'/old).read_text()))
for f in (base/'dist').iterdir():
 if f.name in ['rally.js',wnew,'index.html']:continue
 if not (d/f.name).exists():(d/f.name).symlink_to(f.resolve(),target_is_directory=f.is_dir())
(d/'index.html').write_text((base/'dist/index.html').read_text())
print(hashlib.sha256((d/'rally.js').read_bytes()).hexdigest())
