#!/usr/bin/env python3
"""Bake V139 Copernicus WorldDEM-30 visual-only grids. No change to route heights.
Uses official public AWS GLO30 COG, bounded 25MB per tile. 35m output, EGM2008.
Requires rasterio, numpy. Archive includes exact source URLs/SHA hashes.
"""
import argparse,base64,gzip,hashlib,json,math,pathlib,concurrent.futures as cf
from urllib.request import Request,urlopen
import numpy as np
from gdal_raster_adapter import rasterio,Window
R=6371008.8
SITE='https://fir-pass-rally.benclawbot.chatgpt.site/'
BASE='https://copernicus-dem-30m.s3.amazonaws.com/'
CREDIT='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'
IDS=['monte-carlo-ss14','corsica-ss01']
SOURCE='Copernicus GLO-30 DSM 2021 release / AWS Open Data Cloud Optimized GeoTIFF, 35m visual-only lattice, 1m quantization, not bare-earth LiDAR'
def tile(lat,lon):
 return f'Copernicus_DSM_COG_10_{"N" if lat>=0 else "S"}{abs(lat):02d}_00_{"E" if lon>=0 else "W"}{abs(lon):03d}_00_DEM'
def download(key,root):
 f=root/'tiles'/f'{key}.tif';f.parent.mkdir(parents=True,exist_ok=True)
 url=f'{BASE}{key}/{key}.tif'
 if not f.exists():
  tmp=f.with_suffix('.part');size=0
  with urlopen(Request(url,headers={'User-Agent':'RallyWorld/GLO30-pilot'}),timeout=90) as r,tmp.open('wb') as out:
   expected=int(r.headers.get('Content-Length','0'))
   if expected>25_000_000:raise RuntimeError('COG exceeds pilot cap')
   while chunk:=r.read(1024*1024):
    size+=len(chunk)
    if size>25_000_000:raise RuntimeError('COG exceeds pilot cap')
    out.write(chunk)
   if expected and size!=expected:raise RuntimeError(f'incomplete COG {size}/{expected}')
  tmp.replace(f)
 return f,{'url':url,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def decode(o):
 a=np.frombuffer(base64.b64decode(o['values']),dtype='<i2').reshape(o['height'],o['width']).astype(np.int64)
 if o['encoding']=='predictive-int16-le-base64':a=a.cumsum(0).cumsum(1)
 return a*(o.get('scale',1))
def old_sample(old,x,y):
 u=(x-old['minX'])/(old['maxX']-old['minX'])*(old['width']-1);v=(y-old['minZ'])/(old['maxZ']-old['minZ'])*(old['height']-1)
 X=np.clip(u,0,old['width']-1.000001);Y=np.clip(v,0,old['height']-1.000001);i=np.floor(X).astype(int);j=np.floor(Y).astype(int);a=X-i;b=Y-j
 z=decode(old)
 return (z[np.ix_(j,i)]*(1-a)[None,:]+z[np.ix_(j,i+1)]*a[None,:])*(1-b)[:,None]+(z[np.ix_(j+1,i)]*(1-a)[None,:]+z[np.ix_(j+1,i+1)]*a[None,:])*b[:,None]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--assets',default='../rally-v136-cloud/dist/assets');ap.add_argument('--root',default='.');ap.add_argument('--spacing',type=float,default=35);ap.add_argument('--only',nargs='*',default=IDS);args=ap.parse_args()
 assets=pathlib.Path(args.assets);root=pathlib.Path(args.root);dest=root/'sidecars';dest.mkdir(parents=True,exist_ok=True)
 stages={s['id']:s for s in json.load(open(assets/'full-wrc-v132/manifest.json'))['stages']}
 oldm=json.load(open(assets/'full-wrc-v135/manifest.json'));manifest={};qa=[]
 for id in args.only:
  r=assets/'full-wrc-v132'/f'{id}.json.gz';raw=r.read_bytes();assert hashlib.sha256(raw).hexdigest()==stages[id]['fullSha']
  route=json.loads(gzip.decompress(raw));lon0,lat0=route['origin']
  oldraw=(assets/'full-wrc-v135'/f'{id}.json.gz').read_bytes();assert hashlib.sha256(oldraw).hexdigest()==oldm[id]['sha256'];old=json.loads(gzip.decompress(oldraw))
  a,b,c,e=[old[k] for k in ['minX','minZ','maxX','maxZ']]
  nx=math.ceil((c-a)/args.spacing)+1;ny=math.ceil((e-b)/args.spacing)+1
  x=np.linspace(a,c,nx);y=np.linspace(b,e,ny);lon=lon0+np.degrees(x/R)/math.cos(math.radians(lat0));lat=lat0+np.degrees(y/R)
  keys={tile(math.floor(v),math.floor(u)) for v,u in [(lat.min(),lon.min()),(lat.min(),lon.max()),(lat.max(),lon.min()),(lat.max(),lon.max())]}
  if len(keys)!=1:raise RuntimeError(f'{id} crosses source tile boundaries; bounded two-pilot script refuses multi-tile interpolation')
  name=next(iter(keys));f,provenance=download(name,root)
  with rasterio.open(f) as src:
   assert src.crs.to_epsg()==4326 and src.count==1 and src.dtypes==('float32',) and src.width==src.height==3600
   trans=src.transform;col=(lon-trans.c)/trans.a-.5;row=(lat-trans.f)/trans.e-.5
   i=np.floor(col).astype(int);j=np.floor(row).astype(int);u=col-i;v=row-j
   assert i.min()>=0 and j.min()>=0 and i.max()+1<src.width and j.max()+1<src.height
   C=int(i.min());J=int(j.min());window=Window(C,J,int(i.max()+2-C),int(j.max()+2-J));data=src.read(1,window=window)
   assert np.isfinite(data).all() and (src.nodata is None or not np.any(data==src.nodata))
   i-=C;j-=J
   h=(data[np.ix_(j,i)]*(1-u)[None,:]+data[np.ix_(j,i+1)]*u[None,:])*(1-v)[:,None]+(data[np.ix_(j+1,i)]*(1-u)[None,:]+data[np.ix_(j+1,i+1)]*u[None,:])*v[:,None]
   # Verify source pixel-center interpolation independently using rasterio sample and 32 random exact point neighborhoods.
   rng=np.random.default_rng(139);checks=0
   for iy,ix in zip(rng.integers(0,ny,32),rng.integers(0,nx,32)):
    I=int(i[ix]+C);K=int(j[iy]+J);coords=[src.xy(K,I),src.xy(K,I+1),src.xy(K+1,I),src.xy(K+1,I+1)]
    pixels=[float(z[0]) for z in src.sample(coords)];a1=u[ix];b1=v[iy]
    expected=(pixels[0]*(1-a1)+pixels[1]*a1)*(1-b1)+(pixels[2]*(1-a1)+pixels[3]*a1)*b1
    assert abs(h[iy,ix]-expected)<.0001;checks+=1
   provenance.update({'nativeWidth':src.width,'nativeHeight':src.height,'nativeSpacingDeg':[trans.a,abs(trans.e)],'nativeSpacingM':[abs(trans.a)*math.pi/180*R*math.cos(math.radians(lat0)),abs(trans.e)*math.pi/180*R],'sourceWindow':[C,J,int(window.width),int(window.height)],'sourcePixelChecks':checks})
  height=np.rint(h).astype(np.int32);p=np.zeros((ny,nx),dtype=np.int32);p[:]=height;p[1:,:]-=height[:-1,:];p[:,1:]-=height[:, :-1];p[1:,1:]+=height[:-1,:-1]
  assert p.min()>-32768 and p.max()<32767
  obj={'width':nx,'height':ny,'minX':a,'minZ':b,'maxX':c,'maxZ':e,'encoding':'predictive-int16-le-base64','scale':1,'values':base64.b64encode(p.astype('<i2').tobytes()).decode(),'coverage':1,'source':SOURCE,'attribution':CREDIT,'resolutionM':args.spacing,'sourceResolutionM':30,'verticalDatum':'EGM2008','sourceProduct':'COP-DEM_GLO-30-DGED, AWS 2021 release','provenance':provenance}
  assert np.array_equal(decode(obj),height)
  out=gzip.compress(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode(),mtime=0,compresslevel=9)
  (dest/f'{id}.json.gz').write_bytes(out)
  prev=old_sample(old,x,y);diff=height-prev
  # Terrain gradients, curvature and relief compared with the previous
  # 80m visual sidecar sampled at exactly the same world positions.
  sx=(c-a)/(nx-1);sy=(e-b)/(ny-1)
  def metrics(z):
   gy,gx=np.gradient(z,sy,sx);slope=np.hypot(gx,gy)
   curvature=np.diff(z,2,axis=1)[:,1:-1] if nx>4 else np.diff(z,2,axis=1)
   return {'minM':float(z.min()),'maxM':float(z.max()),'slopeP95':float(np.percentile(slope,95)),'secondDifferenceP95M':float(np.percentile(abs(curvature),95))}
  row={'id':id,'old':{'width':old['width'],'height':old['height'],'bytes':len(oldraw),**metrics(prev)},'new':{'width':nx,'height':ny,'bytes':len(out),**metrics(height)},'delta':{'MAE_m':float(np.mean(abs(diff))),'RMS_m':float(np.sqrt(np.mean(diff**2))),'median_m':float(np.median(diff)),'P95_abs_m':float(np.percentile(abs(diff),95)),'maxAbs_m':float(max(abs(diff.min()),abs(diff.max())))},'source':provenance,'quantizationMaxM':float(abs(height-h).max())}
  qa.append(row);manifest[id]={'path':f'assets/full-wrc-v139/{id}.json.gz','sha256':hashlib.sha256(out).hexdigest(),'bytes':len(out),'width':nx,'height':ny,'spacingM':args.spacing,'coverage':1,'source':SOURCE,'attribution':CREDIT}
  print(json.dumps(row,indent=2),flush=True)
  np.savez_compressed(root/f'{id}-comparison.npz',new=height,old=prev,x=x,y=y)
 (dest/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n');(root/'data-audit.json').write_text(json.dumps(qa,indent=2)+'\n')
if __name__=='__main__':main()
