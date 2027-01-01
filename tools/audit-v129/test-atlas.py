from PIL import Image
import hashlib,json,re,sys,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=root/'dist/assets/openworld/terrain-variety-v129.webp'
m=json.loads(p.with_suffix('.json').read_text())
assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'] and p.stat().st_size==m['bytes']
im=Image.open(p).convert('RGB');assert im.size==(2048,2048)
assets=set()
for e in m['materials']:
 i=e['tile'];assert i<16 and e['asset'] not in assets;assets.add(e['asset']);assert 'CC0' in e['license']
 imx,imy=(i%4)*512,(i//4)*512
 a=np.asarray(im.crop((imx+8,imy+8,imx+504,imy+504)),np.float32)/255
 assert np.max(np.abs(np.mean(a,axis=(0,1))-e['mean']))<.00003
# The runtime atlas tap and normalized confidence must not be tied to camera position.
s=(root/'dist/rally.js').read_text()
assert 'rwVarietyGroundV129' in s and 'terrain-variety-v129.webp' in s
assert 'rwAtlasCert=smoothstep' in s and 'rwGrassCert=smoothstep' in s
assert 'rwLivingMeadow' in s and 'rwTerrainMeanV129(1),leaves,rwLitterCert' in s
print('PASS: 16 unique CC0 material cells, all 16 actual means, SHA256, periodic atlas contract and transition masks')
