from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,json,subprocess,pathlib
from PIL import Image
root=pathlib.Path(__file__).resolve().parents[2];src=root/'build-texture-sources-v119';src.mkdir(exist_ok=True)
roads=['worn_asphalt','gravel_road','gravelly_sand','rocky_trail_02','snow_04','brown_mud_rocks_01']
grounds=['leaves_forest_ground','dry_ground_rocks','snow_03','mossy_rock','rock_ground_02']
macro=[('rocky_terrain_02','diff'),('forrest_ground_01','diff'),('aerial_rocks_04','diff'),('snow_field_aerial','col')]
tasks=[(a,r,2) for a in roads for r in ['diff','nor_gl','ao']]+[(a,'diff',2) for a in grounds]+[(a,r,2) for a,r in macro]
def download(t):
 a,r,n=t;f=src/f'{a}_{r}_{n}k.jpg';url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{n}k/{a}/{a}_{r}_{n}k.jpg'
 if not f.exists():
  p=subprocess.run(['curl','-fsSL','--retry','1','--connect-timeout','12','--max-time','45','-o',str(f),url],capture_output=True)
  if p.returncode: return {'asset':a,'role':r,'error':p.stderr.decode()[-120:],'url':url}
 with Image.open(f) as im:
  if im.size!=(n*1024,n*1024):raise ValueError((f,im.size))
 return {'asset':a,'role':r,'url':url,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'resolution':[n*1024,n*1024],'license':'CC0 https://polyhaven.com/license','file':f.name}
rows=[]
with ThreadPoolExecutor(max_workers=8) as ex:
 for fut in as_completed([ex.submit(download,t) for t in tasks]):
  row=fut.result();rows.append(row);print(row,flush=True)
(root/'docs/audit-v119/full-source-manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
