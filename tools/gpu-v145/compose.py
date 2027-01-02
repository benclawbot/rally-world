"""Compose optional GPU experiment over the already-integrated V144/V145 source.
Does not deploy, edit the source checkout, or modify original assets/workers.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,re
p=argparse.ArgumentParser()
p.add_argument('--source-js',required=True,type=Path)
p.add_argument('--source-html',required=True,type=Path)
p.add_argument('--out-dir',required=True,type=Path)
args=p.parse_args();root=Path(__file__).resolve().parent
src=args.source_js.resolve();html=args.source_html.resolve();out=args.out_dir.resolve()
assert out!=src.parent and out!=html.parent,'refuse to edit source checkout'
out.mkdir(parents=True,exist_ok=True)
dst=out/'rally.js'
subprocess.run([sys.executable,str(root/'install.py'),str(src),str(dst)],check=True)
source_sha=hashlib.sha256(src.read_bytes()).hexdigest();sha=hashlib.sha256(dst.read_bytes()).hexdigest()
entry='rally-'+sha[:16]+'.js';(out/entry).write_bytes(dst.read_bytes())
ui=out/'index.html';subprocess.run([sys.executable,str(root/'install-ui.py'),str(html),str(ui)],check=True)
text=ui.read_text();text,n=re.subn(r'(<script src=")rally-[a-f0-9]{16}[.]js"',lambda m:m.group(1)+entry+'"',text);assert n==1
ui.write_text(text)
assert 'id="visual124-atmosphere"' in text, 'existing atmosphere Advanced option missing'
assert all('id="gpu-v143-'+k+'"' in text for k in ['gpuCodec','coverageMips'])
assets=root.parent.parent/'dist'/'assets'/'gpu-v143';target=out/'assets'/'gpu-v143';assert assets.is_dir();target.mkdir(parents=True,exist_ok=True)
rows=[]
for f in sorted(assets.rglob('*')):
 if not f.is_file():continue
 rel=f.relative_to(assets);g=target/rel;g.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,g)
 rows.append({'path':'assets/gpu-v143/'+str(rel),'bytes':g.stat().st_size,'sha256':hashlib.sha256(g.read_bytes()).hexdigest()})
manifest={'sourceSHA':source_sha,'candidateSHA':sha,'entry':entry,'assetCount':len(rows),'assetBytes':sum(x['bytes'] for x in rows),'assets':rows,'default':'both pilots disabled; original V144 upload and download path preserved','note':'Optional assets only; overlay onto isolated staging directory and retain original core/worker/cache setup.'}
(out/'gpu-pilot-composition.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
