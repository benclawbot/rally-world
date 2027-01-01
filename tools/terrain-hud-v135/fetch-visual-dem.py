"""Fetch existing public Mapzen z12 elevation tiles over 4.7km stage aprons.
Preserve original route/elevation payload; encode an independent visual-only 80m grid.
"""
import json,gzip,math,base64,hashlib,urllib.request,concurrent.futures,io,time
from pathlib import Path
import numpy as np
from PIL import Image
D=Path('dist');OUT=D/'assets/full-wrc-v135';OUT.mkdir(exist_ok=True)
cache=Path('/tmp/v135qa/demtiles');cache.mkdir(exist_ok=True)
R=6371008.8;WORLD=256*2**12
stages=json.load(open(D/'assets/full-wrc-v132/manifest.json'))['stages']
def pixels(lon,lat):
 return (lon+180)/360*WORLD,(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*WORLD
def coords(x,y,lon0,lat0):
 return lon0+np.degrees(x/R)/math.cos(math.radians(lat0)),lat0+np.degrees(y/R)
plans=[];keys=set()
for st in stages:
 d=json.load(gzip.open(D/st['fullPack']));p=np.array(d['points']);lo,la=d['origin']
 a,b=p[:,:2].min(axis=0)-4700;c,e=p[:,:2].max(axis=0)+4700
 nx=math.ceil((c-a)/80)+1;ny=math.ceil((e-b)/80)+1
 x,y=np.meshgrid(np.linspace(a,c,nx),np.linspace(b,e,ny))
 px,py=pixels(*coords(x,y,lo,la));tx=(px//256).astype(int);ty=(py//256).astype(int)
 ks=set(zip(tx.flat,ty.flat));keys|=ks
 plans.append((st,nx,ny,a,b,c,e,px,py,tx,ty,ks))
print('tile count',len(keys),'cells',sum(p[1]*p[2] for p in plans),flush=True)
def fetch(k):
 x,y=k;f=cache/f'{x}-{y}.png'
 for i in range(3):
  try:
   if not f.exists():
    u=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png'
    with urllib.request.urlopen(u,timeout=16) as r:raw=r.read()
    if not raw.startswith(b'\x89PNG'):raise ValueError('not png')
    f.write_bytes(raw)
   a=np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)
   return k,a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
  except Exception as ex:
   if i==2:return k,None
   time.sleep(.25*(i+1))
loaded={}
# prioritize user's Amarante tile keys, then others.
priority=next(p[-1] for p in plans if p[0]['id']=='portugal-ss10')
order=sorted(keys,key=lambda k:(k not in priority,k))
with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
 for i,(k,a) in enumerate(ex.map(fetch,order)):
  if a is not None:loaded[k]=a
  if i%40==0:print('downloaded',i+1,len(keys),len(loaded),flush=True)
print('finished tiles',len(loaded),len(keys),flush=True)
result={}
for st,nx,ny,a,b,c,e,px,py,tx,ty,ks in plans:
 if not ks.issubset(loaded):print('skip incomplete',st['id'],flush=True);continue
 grid=np.zeros((ny,nx),dtype=np.float32)
 for k in ks:
  m=(tx==k[0])&(ty==k[1]);tile=loaded[k]
  fx=np.clip(px[m]-k[0]*256-.5,0,254.999);fy=np.clip(py[m]-k[1]*256-.5,0,254.999)
  ix=fx.astype(int);iy=fy.astype(int);dx=fx-ix;dy=fy-iy
  grid[m]=(1-dx)*(1-dy)*tile[iy,ix]+dx*(1-dy)*tile[iy,ix+1]+(1-dx)*dy*tile[iy+1,ix]+dx*dy*tile[iy+1,ix+1]
 # 2m quantization, 2D predictive residual (left + above - above-left).
 q=np.rint(grid/2).astype(np.int32);r=q.copy();r[:,1:]-=q[:,:-1];r[1:,:]-=q[:-1,:];r[1:,1:]+=q[:-1,:-1];assert np.max(abs(r))<32767
 obj=dict(width=nx,height=ny,minX=round(float(a),2),minZ=round(float(b),2),maxX=round(float(c),2),maxZ=round(float(e),2),encoding='predictive-int16-le-base64',scale=2,values=base64.b64encode(r.astype('<i2').tobytes()).decode(),coverage=1,source='Mapzen Terrain Tiles / AWS Open Data z12; visual-only 80m grid, 2m quantization, not LiDAR')
 raw=gzip.compress(json.dumps(obj,separators=(',',':')).encode(),compresslevel=9,mtime=0); name=st['id']+'.json.gz';(OUT/name).write_bytes(raw)
 result[st['id']]={'path':'assets/full-wrc-v135/'+name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'width':nx,'height':ny}
 print(st['id'],len(raw),flush=True)
(OUT/'manifest.json').write_text(json.dumps(result,separators=(',',':')))
print('total sidecar bytes',sum(q['bytes'] for q in result.values()),'stages',len(result),flush=True)
