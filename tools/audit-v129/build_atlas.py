import concurrent.futures,json,subprocess,hashlib,io,sys
from pathlib import Path
from PIL import Image
import numpy as np
root=Path(__file__).parent
dst=Path(sys.argv[1]) 
base=Image.open(Path(sys.argv[2])).convert("RGB")
old=Path(sys.argv[3])
names=['grass_ground','withered_grass','forest_floor','mossy_rock','dirt_aerial_02','rocky_terrain_03','sandy_gravel','coast_sand_rocks_02','snow_02','snow_01','forrest_sand_01']
assets=json.load(open('/tmp/polytex129.json')) if Path('/tmp/polytex129.json').exists() else json.loads(subprocess.check_output(['curl','-fsSL','https://api.polyhaven.com/assets?t=textures']))
def curl(url):
 return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','70',url])
def load(name):
 j=json.loads(curl('https://api.polyhaven.com/files/'+name))
 spec=(j.get('Diffuse') or j['diff'])['1k']['jpg']
 f=root/'scans'/f'{name}.jpg'
 raw=f.read_bytes() if f.exists() else curl(spec['url'])
 assert hashlib.md5(raw).hexdigest()==spec['md5'] and len(raw)==spec['size'],name
 f.write_bytes(raw)
 arr=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB').resize((496,496),Image.Resampling.LANCZOS))
 return arr, {'asset':name,'source':'https://polyhaven.com/a/'+name,'download':spec['url'],'md5':spec['md5'],'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'sourceResolution':[1024,1024],'realWorldMillimetres':assets[name].get('dimensions'),'license':'CC0 https://polyhaven.com/license'}
atlas=Image.new('RGB',(2048,2048));entries=[]
def put(i,arr,data):
 tile=Image.fromarray(np.pad(arr,((8,8),(8,8),(0,0)),mode='wrap'))
 atlas.paste(tile,((i%4)*512,(i//4)*512))
 data['tile']=i;entries.append(data)
for i,name in enumerate(['rocky_terrain_02','forrest_ground_01','aerial_rocks_04','snow_field_aerial']):
 arr=np.asarray(base.crop(((i%2)*512+8,(i//2)*512+8,(i%2)*512+504,(i//2)*512+504)))
 put(i,arr,{'asset':name,'sourceAtlas':'world-macro-ground-v110.webp','source':'https://polyhaven.com/a/'+name,'license':'CC0 (existing atlas)'})
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
 for i,(arr,data) in enumerate(ex.map(load,names),4):put(i,arr,data);print(data['asset'],flush=True)
arr=np.asarray(Image.open(old).convert('RGB').resize((496,496),Image.Resampling.LANCZOS))
put(15,arr,{'asset':'dry_ground_rocks','sourceAtlas':old.name,'source':'https://polyhaven.com/a/dry_ground_rocks','license':'CC0 (existing scan)'})
atlas.save(dst,'WEBP',quality=88,method=5)
image=Image.open(dst).convert('RGB')
for e in entries:
 i=e['tile'];a=np.asarray(image.crop(((i%4)*512+8,(i//4)*512+8,(i%4)*512+504,(i//4)*512+504)),dtype=np.float32)/255
 e['mean']=np.mean(a,axis=(0,1)).tolist()
manifest={'layout':'4x4; 512px chart, 496px content, 8px periodic gutter','sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'bytes':dst.stat().st_size,'materials':entries}
dst.with_suffix('.json').write_text(json.dumps(manifest,indent=2))
print(manifest['bytes'],manifest['sha256'])
