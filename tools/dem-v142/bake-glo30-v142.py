#!/usr/bin/env python3
"""Copernicus GLO-30 35m visual-only lattice with exact shared-post mosaic.
Supports variable longitude spacing at high latitudes. No synthetic data fill.
A missing/denied tile fails that stage; old 80m visual and physical route remain.
"""
import argparse,base64,gzip,hashlib,json,math,pathlib,time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import numpy as np
from gdal_raster_adapter import rasterio,Window
from bake_glo30_common import R,BASE,CREDIT,SOURCE,tile,decode,old_sample
def download(name,cache,limit):
 f=cache/f'{name}.tif';url=f'{BASE}{name}/{name}.tif'
 if f.exists():return f
 cache.mkdir(parents=True,exist_ok=True)
 for attempt in range(3):
  tmp=f.with_suffix('.part')
  try:
   already=sum(z.stat().st_size for z in cache.glob('*.tif'))
   with urlopen(Request(url,headers={'User-Agent':'RallyWorld/GLO30-mountain'}),timeout=90) as r,tmp.open('wb') as out:
    expected=int(r.headers.get('Content-Length','0'))
    if expected>60_000_000 or already+expected>limit:raise RuntimeError('COG cache size limit')
    size=0
    while chunk:=r.read(1024*1024):
     size+=len(chunk)
     if size>60_000_000 or already+size>limit:raise RuntimeError('COG cache size limit')
     out.write(chunk)
    if expected and size!=expected:raise RuntimeError('incomplete COG')
   tmp.replace(f);print('Fetched',name,f.stat().st_size,flush=True);return f
  except HTTPError as e:
   tmp.unlink(missing_ok=True)
   if e.code in [401,403,404]:raise RuntimeError(f'{name} public tile unavailable: HTTP {e.code}')
   if attempt==2:raise
  except Exception:
   tmp.unlink(missing_ok=True)
   if attempt==2:raise
  time.sleep(attempt+1)
def width_for_lat(tile_lat):
 # Official AWS readme: WGS84 GLO-30 spacing changes with latitude bands.
 a=abs(tile_lat+.5)
 return 3600 if a<50 else 2400 if a<60 else 1800 if a<70 else 1200 if a<80 else 720 if a<85 else 360
class Mosaic:
 def __init__(self,cache,limit):self.cache=cache;self.limit=limit;self.files={};self.used={}
 def path(self,a,b):
  name=tile(a,b)
  if name not in self.files:
   f=download(name,self.cache,self.limit)
   with rasterio.open(f) as s:
    assert s.crs.to_epsg()==4326 and s.count==1 and s.height==3600 and s.width==width_for_lat(a) and s.dtypes==('float32',)
    X,Y=s.xy(0,0);assert abs(X-b)<1e-8 and abs(Y-a-1)<1e-8,(name,X,Y)
    X2,Y2=s.xy(s.height-1,s.width-1);assert abs(X2-(b+1-1/s.width))<1e-8 and abs(Y2-(a+1/3600))<1e-8
    info={'url':f'{BASE}{name}/{name}.tif','bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'nativeWidth':s.width,'nativeHeight':s.height,'nativeSpacingDeg':[1/s.width,1/3600]}
   self.files[name]=(f,info)
  p,info=self.files[name];self.used[name]=info;return p
 def sample_rows(self,latposts,lon):
  # AWS COG excludes southern-most and eastern-most shared posts.
  # Each integer latitude post belongs to the tile immediately SOUTH of
  # an exact degree boundary. Longitude exact degree belongs EAST.
  Y=latposts;latkeys=np.floor_divide(Y-1,3600);z=np.empty((Y.size,lon.size),np.float64)
  for a in np.unique(latkeys):
   iy=np.flatnonzero(latkeys==a);rows=(int(a)+1)*3600-Y[iy];width=width_for_lat(int(a));u=lon*width;L=np.floor(u).astype(np.int64);fraction=u-L
   z0=np.empty((iy.size,lon.size),np.float64);z1=np.empty_like(z0)
   for O,T in [(L,z0),(L+1,z1)]:
    keys=np.floor_divide(O,width)
    for b in np.unique(keys):
     ix=np.flatnonzero(keys==b);cols=O[ix]-int(b)*width
     f=self.path(int(a),int(b))
     with rasterio.open(f) as src:
      m=int(cols.min());n=int(rows.min());window=Window(m,n,int(cols.max()+1-m),int(rows.max()+1-n))
      h=src.read(1,window=window);assert np.isfinite(h).all() and (src.nodata is None or not np.any(h==src.nodata))
      T[:,ix]=h[np.ix_(rows-n,cols-m)]
   z[iy,:]=z0*(1-fraction)[None,:]+z1*fraction[None,:]
  return z
 def sample(self,lat,lon):
  v=lat*3600;L=np.floor(v).astype(np.int64);f=v-L
  lower=self.sample_rows(L,lon);upper=self.sample_rows(L+1,lon)
  return lower*(1-f)[:,None]+upper*f[:,None]
 def independent_point(self,lat,lon):
  v=lat*3600;P=math.floor(v);beta=v-P
  out=[]
  for p in [P,P+1]:
   a=math.floor((p-1)/3600);w=width_for_lat(a);u=lon*w;Q=math.floor(u);alpha=u-Q;row=(a+1)*3600-p
   vals=[]
   for q in [Q,Q+1]:
    b=math.floor(q/w);col=q-b*w;f=self.path(a,b)
    with rasterio.open(f) as s:
     x,y=s.xy(row,col);assert abs(x-q/w)<1e-8 and abs(y-p/3600)<1e-8
     vals.append(float(next(s.sample([(x,y)]))[0]))
   out.append(vals[0]*(1-alpha)+vals[1]*alpha)
  return out[0]*(1-beta)+out[1]*beta
def main():
 args=argparse.ArgumentParser();args.add_argument('--assets',default='../rally-v136-cloud/dist/assets');args.add_argument('--root',default='full-v142');args.add_argument('--cache',default='../wrc-v140-plan/tiles');args.add_argument('--spacing',type=float,default=35);args.add_argument('--cache-limit-mib',type=int,default=360);args.add_argument('--rallies',nargs='*',default=['monte-carlo','corsica']);args.add_argument('--ids',nargs='+',required=True);args.add_argument('--cache-only',action='store_true');args=args.parse_args()
 if args.cache_only:
  global download
  def download(name,cache,limit):
   f=cache/f'{name}.tif'
   if not f.exists():raise RuntimeError('cache only: '+name)
   return f
 assets=pathlib.Path(args.assets);root=pathlib.Path(args.root);dest=root/'sidecars';dest.mkdir(parents=True,exist_ok=True);mosaic=Mosaic(pathlib.Path(args.cache),args.cache_limit_mib*1024*1024)
 selected=args.ids
 routesMap={s['id']:s for s in json.load(open(assets/'full-wrc-v132/manifest.json'))['stages']}
 routes=[routesMap[id] for id in selected];oldm=json.load(open(assets/'full-wrc-v135/manifest.json'))
 manifest={};qa=[];failed=[];dedup={}
 for s in routes:
  id=s['id'];mosaic.used={}
  try:
   raw=(assets/'full-wrc-v132'/f'{id}.json.gz').read_bytes();assert hashlib.sha256(raw).hexdigest()==s['fullSha'];d=json.loads(gzip.decompress(raw));lon0,lat0=d['origin']
   oldraw=(assets/'full-wrc-v135'/f'{id}.json.gz').read_bytes();assert hashlib.sha256(oldraw).hexdigest()==oldm[id]['sha256'];old=json.loads(gzip.decompress(oldraw))
   a,b,c,e=[old[k] for k in ['minX','minZ','maxX','maxZ']];nx=math.ceil((c-a)/args.spacing)+1;ny=math.ceil((e-b)/args.spacing)+1
   if nx*ny>1_200_000:raise RuntimeError('lattice cell cap')
   param=(lon0,lat0,a,b,c,e,nx,ny)
   if param in dedup:
    original=dedup[param];manifest[id]={**manifest[original],'aliasOf':original};qa.append({'id':id,'aliasOf':original});print(id,'reuses',original,flush=True);continue
   x=np.linspace(a,c,nx);y=np.linspace(b,e,ny);lon=lon0+np.degrees(x/R)/math.cos(math.radians(lat0));lat=lat0+np.degrees(y/R)
   h=mosaic.sample(lat,lon)
   rng=np.random.default_rng(139);checks=0
   # Include exact near-grid corners plus independently sampled random pixels.
   points=[(0,0),(0,nx-1),(ny-1,0),(ny-1,nx-1)]+list(zip(rng.integers(0,ny,28),rng.integers(0,nx,28)))
   for j,i in points:
    assert abs(h[j,i]-mosaic.independent_point(float(lat[j]),float(lon[i])))<1e-4;checks+=1
   z=np.rint(h).astype(np.int32);p=z.copy();p[1:,:]-=z[:-1,:];p[:,1:]-=z[:,:-1];p[1:,1:]+=z[:-1,:-1]
   assert p.min()>-32768 and p.max()<32767
   info={'sourceTiles':mosaic.used,'independentPixelChecks':checks}
   obj={'width':nx,'height':ny,'minX':a,'minZ':b,'maxX':c,'maxZ':e,'encoding':'predictive-int16-le-base64','scale':1,'values':base64.b64encode(p.astype('<i2').tobytes()).decode(),'coverage':1,'source':SOURCE,'attribution':CREDIT,'resolutionM':args.spacing,'sourceResolutionM':30,'verticalDatum':'EGM2008','sourceProduct':'COP-DEM_GLO-30-DGED, AWS 2021 release','provenance':info}
   assert np.array_equal(decode(obj),z)
   out=gzip.compress(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode(),mtime=0,compresslevel=9);
   if len(out)+sum(v['bytes'] for v in manifest.values() if 'aliasOf' not in v)>1_500_000:raise RuntimeError('V142 1.5MB published sidecar budget exceeded')
   (dest/f'{id}.json.gz').write_bytes(out)
   prev=old_sample(old,x,y);diff=z-prev;py,px=np.gradient(z,y[1]-y[0],x[1]-x[0]);oy,ox=np.gradient(prev,y[1]-y[0],x[1]-x[0])
   row={'id':id,'width':nx,'height':ny,'cells':nx*ny,'sourceTiles':sorted(mosaic.used),'sourceChecks':checks,'bytes':len(out),'oldBytes':len(oldraw),'quantizationMaxM':float(np.max(np.abs(z-h))),'MAE_m':float(np.mean(abs(diff))),'P95_abs_m':float(np.percentile(abs(diff),95)),'newSlopeP95':float(np.percentile(np.hypot(px,py),95)),'oldSlopeP95':float(np.percentile(np.hypot(ox,oy),95))}
   qa.append(row);dedup[param]=id;manifest[id]={'path':f'assets/full-wrc-v142/{id}.json.gz','sha256':hashlib.sha256(out).hexdigest(),'bytes':len(out),'width':nx,'height':ny,'spacingM':args.spacing,'coverage':1,'source':SOURCE,'attribution':CREDIT}
   print(json.dumps(row),flush=True)
  except Exception as error:failed.append({'id':id,'error':repr(error)});print('FAILED',id,repr(error),flush=True)
  (dest/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
  (root/'data-audit.json').write_text(json.dumps({'stages':qa,'failed':failed,'sourceTiles':dict((k,v[1]) for k,v in mosaic.files.items()),'compressedBytes':sum(v['bytes'] for v in manifest.values() if 'aliasOf' not in v)},indent=2,ensure_ascii=False)+'\n')
 print('COMPLETE',len(manifest),'of',len(routes),'failed',failed,flush=True)
if __name__=='__main__':main()
