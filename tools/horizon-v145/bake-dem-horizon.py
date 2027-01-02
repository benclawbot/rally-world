"""Measured WRC horizon feasibility; no runtime or map geography invention.
Uses existing Mapzen AWS Terrarium source, official attribution. Fail closed
any missing tile or pixel. Sample 60 km beyond entire supplied route bounds
with explicit local geographic coordinates matching existing route builder.
"""
import numpy as np,math,gzip,json,io,hashlib,sys,urllib.request,concurrent.futures
from pathlib import Path
from PIL import Image
d=json.load(gzip.open(sys.argv[1]));out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
R=6371008.8;z=9;world=256*2**z;origin=d['origin'];pts=np.asarray(d['points'],dtype=float)
# ≤30,000 triangles full rectangular grid, actual ring fewer triangles
# after stitch cutout. Extent covers 60km from every route location.
mi=pts[:,:2].min(0)-60000;ma=pts[:,:2].max(0)+60000
step=math.ceil(max(ma-mi)/120/100)*100
nxy=[math.ceil((ma[i]-mi[i])/step)+1 for i in range(2)]
X,Y=np.meshgrid(np.linspace(mi[0],ma[0],nxy[0]),np.linspace(mi[1],ma[1],nxy[1]))
lon=origin[0]+np.degrees(X/R)/math.cos(math.radians(origin[1]));lat=origin[1]+np.degrees(Y/R)
px=(lon+180)/360*world-.5;py=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*world-.5
ix=np.floor(px).astype(int);iy=np.floor(py).astype(int)
keys=sorted(set(zip((ix.flatten()//256),(iy.flatten()//256)))|set(zip(((ix+1).flatten()//256),(iy.flatten()//256)))|set(zip((ix.flatten()//256),((iy+1).flatten()//256)))|set(zip(((ix+1).flatten()//256),((iy+1).flatten()//256))))
def fetch(key):
 tx,ty=key;name=f'{z}-{tx}-{ty}.png';p=out/name;url=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png'
 if p.exists():raw=p.read_bytes();headers={}
 else:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Rally World measured distant landscape research'}),timeout=35) as r:raw=r.read();headers=dict(r.headers);p.write_bytes(raw)
 a=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'),dtype=np.float64);assert a.shape==(256,256,3)
 h=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
 return key,h,{'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'sourceHeader':headers.get('X-Imagery-Sources')}
maps={};sources=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 for key,h,m in ex.map(fetch,keys):maps[key]=h;sources.append(m)
def value(x,y):
 target=np.full(x.shape,np.nan);tx=x//256;ty=y//256
 for a,b in keys:
  mask=(tx==a)&(ty==b)
  target[mask]=maps[(a,b)][y[mask]%256,x[mask]%256]
 assert np.isfinite(target).all();return target
u,v=px-ix,py-iy
h=(1-u)*(1-v)*value(ix,iy)+u*(1-v)*value(ix+1,iy)+(1-u)*v*value(ix,iy+1)+u*v*value(ix+1,iy+1)
assert np.isfinite(h).all() and np.min(h)>-1000 and np.max(h)<5000
q=np.rint(h).astype('<i2');payload=q.tobytes();gz=gzip.compress(payload,compresslevel=9,mtime=0)
name='horizon-'+d['id']+'.bin.gz';(out/name).write_bytes(gz)
M={'id':d['id'],'source':'Mapzen Terrain Tiles / AWS Open Data Terrarium z9; measured regional DEM, not survey-grade LiDAR','registry':'https://registry.opendata.aws/terrain-tiles/','attribution':'https://github.com/tilezen/joerd/blob/master/docs/attribution.md','credit':'Terrain data from Mapzen Terrain Tiles and source contributors. Produced using Copernicus data and information funded by the European Union – EU-DEM layers; global terrain courtesy of USGS and NOAA as applicable. See source-specific licence details.','origin':origin,'routeKm':d['lengthKm'],'extentLocal':[mi.tolist(),ma.tolist()],'paddingM':60000,'nx':nxy[0],'ny':nxy[1],'nominalStepM':step,'trianglesFullGrid':int(2*(nxy[0]-1)*(nxy[1]-1)),'nodes':q.size,'heightRangeMetres':[float(h.min()),float(h.max())],'coverage':1,'heightDatum':'absolute elevation, subtract existing course.baseElevation for rendering','encoding':'int16 LE metres gzip','rawBytes':len(payload),'gzipBytes':len(gz),'sha256':hashlib.sha256(gz).hexdigest(),'sourceTiles':sources}
(out/'manifest.json').write_text(json.dumps(M,indent=2));print(json.dumps(M,indent=2))
