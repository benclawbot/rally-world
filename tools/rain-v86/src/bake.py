"""Rebuild the six compact drainage proxies from original paint/glass triangles, without editing geometry."""
from pathlib import Path
import sys, gzip, subprocess,tempfile,base64,json,struct
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter
here=Path(__file__).resolve().parent; assets=Path(sys.argv[1]);out={}
patterns={'works':'works-wheel-roles-*','a3':'a3-wheel-roles-*','gr':'gr-wheel-roles-*','i20':'i20-wheel-roles-*','bmw':'world-traffic/bmw-author-player-*','ferrari':'world-traffic/ferrari-ao-v66-*'}
with tempfile.TemporaryDirectory() as tmp:
 exe=Path(tmp)/'bake';subprocess.run(['c++','-std=c++17','-O2',str(here/'bake-surface.cpp'),'-o',str(exe)],check=True)
 for key,pat in patterns.items():
  fn=next(assets.glob(pat));blob=subprocess.check_output([str(exe)],input=gzip.decompress(fn.read_bytes()))
  ce=struct.unpack('<6f',blob[:24]);raw=np.frombuffer(blob[24:],np.uint8).reshape(5,23,17); clean=raw.copy()
  for k,v in enumerate(raw):
   dep=v&127;invalid=dep<40;lookup=distance_transform_edt(invalid,return_distances=False,return_indices=True);filled=dep[tuple(lookup)].astype(float)
   # Smooth isolated external trim/manifold fine detail at hydrology-grid scale:
   # runtime still shades the original precise body, not this proxy.
   z=gaussian_filter(median_filter(filled,size=3,mode='nearest'),.50,mode='nearest')
   clean[k]=(v[tuple(lookup)]&128)|z.round().clip(1,127).astype(np.uint8)
  out[key]={'c':[round(x,6)for x in ce[:3]],'e':[round(x,6)for x in ce[3:]],'shell':base64.b64encode(clean.tobytes()).decode()}
with open(here/'profiles.json','w')as f:json.dump(out,f,separators=(',',':'),sort_keys=True)
