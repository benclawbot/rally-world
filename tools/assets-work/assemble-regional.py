"""Assemble isolated optimized regional asset kit; copy exact source near and selected medium.
Never modify the original generated/regional manifests or content."""
from pathlib import Path
import json,shutil,hashlib
D=Path(__file__).parent;src=D/'regional';dest=D/'regional-final';dest.mkdir(exist_ok=True)
M=json.loads((src/'manifest.json').read_text());out=[]
for m in M['models']:
 s=D/('regional-selected-'+m['id']);s=s if (s/'manifest.json').exists() else src
 if s!=src:m=json.loads((s/'manifest.json').read_text())['models'][0]
 for l in m['lods'].values():
  for p in l['parts']:
   assert p['zeroNormals']==0
   for key,skey in [('vertexFile','vertexSHA256'),('indexFile','indexSHA256')]:
    f=p[key];assert hashlib.sha256((s/f).read_bytes()).hexdigest()==p[skey];shutil.copy2(s/f,dest/f)
 for p in m['textures'].values():
  for f in p.values():shutil.copy2(s/f,dest/f)
 if m['kind']=='tree':assert m['lods']['near']['triangles']<=2000 and m['lods']['medium']['triangles']<=650
 else:assert m['lods']['medium']['triangles']<=85
 out.append(m)
for f in ['LICENSE-TreeGen.txt','LICENSE-Three.txt']:shutil.copy2(src/f,dest/f)
M['models']=out;(dest/'manifest.json').write_text(json.dumps(M,indent=2))
print('\n'.join(f"{m['id']} {m['kind']} {m['lods']['near']['triangles']}/{m['lods']['medium']['triangles']}" for m in out))
