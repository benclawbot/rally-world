"""Freeze selected native source sprig card variants and exact medium LODs."""
from pathlib import Path
import shutil,json,hashlib
D=Path(__file__).parent;out=D/'sprig-volume-final';out.mkdir(exist_ok=True);M=None
for name in ('sprig-volume-spruce-fine','sprig-volume-pine-fine'):
 s=D/('sprig-finished-'+name);m=json.loads((s/'manifest.json').read_text());M=M or {**m,'models':[]};q=m['models'][0];assert q['lods']['near']['triangles']<=2400 and q['lods']['medium']['triangles']<=800 and q['mediumValidation']['allNearBytesUnchanged'];q['sprigBake']['sourcePBR']='Albedo RGB and alpha: projected native individual needle geometry sampling true upstream albedo+vertex colors. Normal: actual interpolated source geometry surface normals projected onto local sprite tangent basis (not sampling fine source normal image). ORM: sampled true source native ORM at corresponding source needle UV. World bark: unchanged actual upstream material. Supersampled cutout, no opaque fill beyond source needle surfaces.';q['sprigBake']['sourceProjectionAnglesDegrees']=[0,60,120];M['models'].append(q)
 for f in s.iterdir():
  if f.name!='manifest.json':shutil.copy2(f,out/f.name)
(out/'manifest.json').write_text(json.dumps(M,indent=2))
