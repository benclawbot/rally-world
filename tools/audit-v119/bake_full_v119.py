"""Build full-resolution source-derived road data and original RGB maps; compact
near-road banks preserve legacy PBR tiles byte-exact without new GPU slots.
Run fetch_full_v119.py first. No fake enlargement."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,hashlib,shutil,io
root=Path(__file__).resolve().parents[2];src=root/'build-texture-sources-v119';out=root/'dist/assets/full-v119';repo=root
out.mkdir(parents=True,exist_ok=True)
roads=['worn_asphalt','gravel_road','gravelly_sand','rocky_trail_02','snow_04','brown_mud_rocks_01']
grounds=['leaves_forest_ground','dry_ground_rocks','snow_03','mossy_rock','rock_ground_02']
macro=[('rocky_terrain_02','diff'),('forrest_ground_01','diff'),('aerial_rocks_04','diff'),('snow_field_aerial','col')]
path=lambda a,r:src/f'{a}_{r}_2k.jpg'
manifest=[]
def record(p,w,h,source,encoding,**extra):
 row={'file':'full-v119/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'size':[w,h],'source':source,'license':'CC0 https://polyhaven.com/license','encoding':encoding,**extra};manifest.append(row);print(row['file'],row['size'],round(row['bytes']/1048576,2),flush=True)
def pack(a,size=None):
 p=[path(a,r) for r in ['nor_gl','ao','diff']]
 if not all(x.exists() for x in p):return None
 with Image.open(p[0]) as i:
  n=i.convert('RGB');n=n.resize((size,size),Image.Resampling.LANCZOS) if size else n;n=np.asarray(n).copy()
 with Image.open(p[1]) as i:
  ao=i.convert('L');ao=ao.resize((size,size),Image.Resampling.LANCZOS) if size else ao;ao=np.asarray(ao,dtype=np.float32)
 with Image.open(p[2]) as i:
  grey=i.convert('L');grey=grey.resize((size,size),Image.Resampling.LANCZOS) if size else grey;grey=np.asarray(grey,dtype=np.float32)
 v=grey*(.55+.45*ao/255);avg=v.mean();scale=31/max(7,v.std())
 n[:,:,2]=n[:,:,1];n[:,:,1]=np.clip(np.round(128+(v-avg)*scale),0,255).astype(np.uint8)
 return n
def save_lossless(a,p):
 
 if not p.exists() or p.name.startswith('world-near'):Image.fromarray(a).save(p,'WEBP',lossless=True,method=3,exact=True)
 assert np.array_equal(np.asarray(Image.open(p)),a),p
for a in roads:
 n=pack(a)
 if n is None:continue
 p=out/f'{a}-road-2k.webp';save_lossless(n,p)
 record(p,2048,2048,a,'Lossless packed G actual diffuse/AO, R/B source normal XY; exact native 2048px source maps',sourceResolution=[2048,2048])
for a in grounds:
 f=path(a,'diff')
 if not f.exists():continue
 p=out/f'{a}-ground-2k.jpg';shutil.copyfile(f,p)
 record(p,2048,2048,a,'Publisher JPEG copied byte-exact; no resize/recompression',sourceResolution=[2048,2048])
# Four macro materials repeated at exact world scale as before. Restore at least
# 1024 native scan pixels to each cell, including periodic safety gutter.
if all(path(a,r).exists() for a,r in macro):
 m=np.empty((2080,2080,3),np.uint8)
 for i,(a,r) in enumerate(macro):
  c=np.asarray(Image.open(path(a,r)).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS))
  y,x=(i//2)*1040,(i%2)*1040;m[y:y+1040,x:x+1040]=np.pad(c,((8,8),(8,8),(0,0)),mode='wrap')
 p=out/'macro-ground-1k.webp';save_lossless(m,p);record(p,2080,2080,[a for a,r in macro],'Lossless 2×2 atlas; 1040px cells, 1024 source-detail content + 8px wrapped gutters',sourceResolution=[2048,2048],tileResolution=[1024,1024])
# Full-detail near road charts, retained original PBR atlas for everything else.
# Five 1024px scan tiles only; 25 x 512 legacy charts remain exact. One texture.
owroads={0:'worn_asphalt',1:'gravel_road',2:'gravelly_sand',4:'snow_04',10:'brown_mud_rocks_01'}
parts=repo/'tools/world/v66/materials/asset-parts'
if all(pack(a,1024) is not None for a in owroads.values()):
 source=Image.open(repo/'dist/assets/openworld/world-surfaces-cc0-v66.webp').convert('RGBA')
 assert source.size==(3072,2560)
 legacy=np.asarray(source);atlas=np.zeros((3120,4160,4),np.uint8);atlas[:,:,3]=255;place={}
 for j,(tile,a) in enumerate(owroads.items()):
  x=(j%4)*1040;y=(j//4)*1040;n=pack(a,1024);padded=np.pad(np.dstack([n,np.full((1024,1024),255,np.uint8)]),((8,8),(8,8),(0,0)),mode='wrap');atlas[y:y+1040,x:x+1040]=padded;place[tile]=[x+8,y+8,1024]
 vacant=[]
 for c in range(5,12):
  for dy in [0,512]:
   for dx in [0,512]:vacant.append(((c%4)*1040+dx,(c//4)*1040+dy))
 for tile in range(30):
  if tile in place:continue
  x,y=vacant.pop(0);sx,sy=(tile%6)*512,(tile//6)*512;atlas[y:y+512,x:x+512]=legacy[sy:sy+512,sx:sx+512];place[tile]=[x+8,y+8,496]
 p=out/'world-near-road-1k.webp';save_lossless(atlas,p);record(p,4160,3120,list(owroads.values()),'Five native-detail 1024px near road charts from 2K scans; other 25 original PBR charts retained pixel-exact; periodic gutters.',tiles=[place[i] for i in range(30)])
(root/'docs/audit-v119/full-delivery-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
