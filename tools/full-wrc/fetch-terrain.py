import xml.etree.ElementTree as ET, pathlib, json, math, re, urllib.request, io, concurrent.futures, time, base64
from collections import defaultdict
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
R=6371008.8
ROOT=pathlib.Path(__file__).parent
OUT=ROOT/'dist'; OUT.mkdir(exist_ok=True)
ROUTES=OUT/'routes'; ROUTES.mkdir(exist_ok=True)
TILES=ROOT/'tiles'; TILES.mkdir(exist_ok=True)
SLUGS='montecarlo_2019 finland_2019 sweden_2019 portugal_2019 spain_2019 france_2019 germany_2019 wales_2019 estonia_2020'.split()
META=[('monte-carlo','Monte Carlo','France / Monaco','asphalt','alpine'),('finland','Rally Finland','Finland','gravel','forest'),('sweden','Rally Sweden','Sweden / Norway','snow','snow'),('portugal','Rally Portugal','Portugal','gravel','mediterranean'),('spain','Rally Catalunya','Spain','mixed','mediterranean'),('corsica','Tour de Corse','France — Corsica','asphalt','mediterranean'),('germany','Rallye Deutschland','Germany','asphalt','rural'),('wales','Wales Rally GB','United Kingdom — Wales','gravel','forest'),('estonia','Rally Estonia','Estonia','gravel','forest')]
STAGE_NAMES={'monte-carlo':{1:'La Bréole – Selonnet',2:'Avançon – Notre-Dame-du-Laus',3:'Valdrôme – Sigottier',4:'Roussieux – Laborel',5:'Curbans – Piégut',9:'Agnières-en-Dévoluy – Corps',10:'St-Léger-les-Mélèzes – La Bâtie-Neuve',13:'La Bollène-Vésubie – Peïra-Cava',14:'La Cabanette – Col de Braus'},'corsica':{1:'Bavella',2:'Valinco',3:'Alta-Rocca',7:'Cap Corse',8:'Désert des Agriates',9:'Castagniccia',13:'Eaux de Zilia (Balagne)',14:'Calvi'}}
OFFICIAL={'monte-carlo':{1:20.76,2:20.59,3:20.04,4:24.05,5:18.47,9:29.82,10:16.87,13:18.41,14:13.58},'corsica':{1:17.60,2:25.94,3:17.37,7:25.62,8:14.45,9:47.18,13:31.85,14:19.34}}
NS={'k':'http://www.opengis.net/kml/2.2'}
SOURCE='Mapzen Terrain Tiles / AWS Open Data (regional DEM mosaic, not LiDAR verified)'
DEM_CREDITS='Terrain data from Mapzen Terrain Tiles and source contributors; Produced using Copernicus data and information funded by the European Union – EU-DEM layers; NASA SRTM / USGS; Norwegian and UK open data where applicable. See attribution documentation for all source licences.'
Z=12; WORLD=256*2**Z
# Bilinear sampling in Web Mercator pixel coordinates.
def pixels(lon,lat):
 return (lon+180)/360*WORLD, (1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*WORLD
def local(lon,lat,lon0,lat0):
 return np.radians(lon-lon0)*R*math.cos(math.radians(lat0)),np.radians(lat-lat0)*R
def lonlat(x,z,lon0,lat0):
 return lon0+np.degrees(x/R)/math.cos(math.radians(lat0)),lat0+np.degrees(z/R)
def xy_lengths(v): return np.linalg.norm(np.diff(v[:,:2],axis=0),axis=1)
def distances(v): return np.r_[0,np.cumsum(xy_lengths(v))]
def title(s):
 if s.isupper(): return s.title()
 return s
rallies=[]; stages=[]; tilekeys=set()
for slug,meta in zip(SLUGS,META):
 rid,name,country,surface,biome=meta; rally=dict(id=rid,name=name,country=country,year=int(slug[-4:]),surface=surface,biome=biome,stages=[],routeSource=f'https://webappsdata.wrc.com/web/obc/kml/{slug}.xml')
 rallies.append(rally)
 for p in ET.parse(ROOT/(slug+'.xml')).findall('.//k:Placemark',NS):
  coord=p.find('.//k:LineString/k:coordinates',NS); label=p.findtext('k:name',None,NS)
  if coord is None or not label or not re.match(r'(?i)^ss\s*\d',label):continue
  raw=np.array([list(map(float,c.split(',')))[:3] for c in coord.text.split()],dtype=float)
  lon0,lat0=raw[0,:2]
  x,z=local(raw[:,0],raw[:,1],lon0,lat0)
  v=np.column_stack((x,z,raw[:,2])); v=v[np.r_[True,xy_lengths(v)>0.08]]
  d=distances(v); length=d[-1]
  if length<5000:continue
  match=re.match(r'(?i)SS\s*(\d+)(?:[/\-](\d+))?\s*[- ]*\s*(.*)',label)
  n=int(match[1]); n2=int(match[2]) if match[2] else None
  sname=STAGE_NAMES.get(rid,{}).get(n,title(match[3].strip()))
  if not sname:sname=f'Special Stage {n:02}'
  stage_id=f'{rid}-ss{n:02}'
  # Keep every source bend while interpolating all gaps to <=20 m.
  dense_d=np.unique(np.r_[d,np.arange(0,length,20.),length])
  dense=np.column_stack([np.interp(dense_d,d,v[:,k]) for k in range(3)])
  # avoid tiny steps from combining two grids; source points are retained as
  # much as possible but sub-metre spacings are reduced for collision stability
  dense=dense[np.r_[True,np.diff(dense_d)>0.75]]
  if np.linalg.norm(dense[-1,:2]-v[-1,:2])>0.01: dense=np.vstack((dense,v[-1]))
  # Stage map and profile for UI: preserve 121 samples independent from physics.
  ui_d=np.linspace(0,length,121)
  ui=np.column_stack([np.interp(ui_d,d,v[:,k]) for k in range(2)])
  pad=1500
  minx,minz=dense[:,:2].min(axis=0)-pad; maxx,maxz=dense[:,:2].max(axis=0)+pad
  lo0,la0=lonlat(minx,minz,lon0,lat0);lo1,la1=lonlat(maxx,maxz,lon0,lat0)
  px0,py0=pixels(lo0,la0);px1,py1=pixels(lo1,la1)
  for tx in range(math.floor(min(px0,px1)/256),math.floor(max(px0,px1)/256)+1):
   for ty in range(math.floor(min(py0,py1)/256),math.floor(max(py0,py1)/256)+1):tilekeys.add((tx,ty))
  smeta=dict(id=stage_id,name=sname,ss=n,repeatSs=n2,surface=('gravel' if rid=='spain' and n<=3 else 'asphalt' if rid=='spain' else surface),biome=biome,lengthKm=round(length/1000,3),officialLengthKm=OFFICIAL.get(rid,{}).get(n),origin=[round(lon0,7),round(lat0,7)],sourceLabel=label,maxGapM=round(float(xy_lengths(v).max()),1),sourceVertices=len(v),reconstruction='archived route trace; sparse stretches linearly reconstructed, timed endpoints not independently surveyed',elevationSource=SOURCE,routeSource=rally['routeSource'],routeFile=f'routes/{stage_id}.json')
  stages.append((rally,smeta,dense,ui,(minx,minz,maxx,maxz),v))
print('Parsed',len(stages),'stages,',len(tilekeys),'terrain tiles',flush=True)
if len(stages)!=80:
 print('counts',[(x[0],sum(1 for y in stages if y[0]['id']==x[0])) for x in META],flush=True)
# Separate manifest interim version without elevation so UI integration can start.
for rally,smeta,dense,ui,bounds,v in stages:
 mn=ui.min(axis=0);mx=ui.max(axis=0);scale=max(mx-mn) or 1
 smeta['map']=[[round((p[0]-mn[0])/scale,4),round((p[1]-mn[1])/scale,4)] for p in ui]
 rally['stages'].append(smeta)
manifest={'version':1,'sources':{'routes':'Official archived WRC route traces, factual local metre reconstruction; exact timed endpoints not independently verified. Do not republish original KML files. Route-data rights should be verified before public redistribution.','terrain':DEM_CREDITS,'terrainRegistry':'https://registry.opendata.aws/terrain-tiles/','terrainAttribution':'https://github.com/tilezen/joerd/blob/master/docs/attribution.md'},'rallies':rallies}
def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
dump(OUT/'full-wrc-rallies.json',manifest)
def fetch(tile):
 tx,ty=tile;path=TILES/f'{Z}-{tx}-{ty}.png'
 if path.exists():return tile,path.read_bytes()
 u=f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png'
 for attempt in range(3):
  try:
   req=urllib.request.Request(u,headers={'User-Agent':'Rally World public elevation data research'})
   with urllib.request.urlopen(req,timeout=22) as r:b=r.read()
   if b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Not PNG')
   path.write_bytes(b);return tile,b
  except Exception as e:err=e;time.sleep(attempt+1)
 print('DEM fetch failed',tile,err,flush=True);return tile,None
loaded={}
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
 for i,(tile,b) in enumerate(ex.map(fetch,sorted(tilekeys))):
  if b:
   a=np.array(Image.open(io.BytesIO(b)).convert('RGB'),dtype=np.float32)
   loaded[tile]=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256.-32768
  if i%10==0:print('tiles',i+1,'/',len(tilekeys),'loaded',len(loaded),flush=True)
print('DEM loaded',len(loaded),'/',len(tilekeys),flush=True)
def sample(lon,lat):
 px,py=pixels(np.asarray(lon),np.asarray(lat));px=np.asarray(px).reshape(-1);py=np.asarray(py).reshape(-1)
 # center aligned samples; clamp on tile border for stable edge.
 ix=(px//256).astype(int);iy=(py//256).astype(int)
 fx=np.clip(px-ix*256-.5,0,254.999);fy=np.clip(py-iy*256-.5,0,254.999)
 gx=fx.astype(int); gy=fy.astype(int); dx=fx-gx;dy=fy-gy
 out=np.full(len(px),np.nan,dtype=float)
 for tx,ty in set(zip(ix,iy)):
  mask=(ix==tx)&(iy==ty);a=loaded.get((tx,ty))
  if a is None:continue
  X=gx[mask];Y=gy[mask];Xf=dx[mask];Yf=dy[mask]
  out[mask]=(1-Xf)*(1-Yf)*a[Y,X]+Xf*(1-Yf)*a[Y,X+1]+(1-Xf)*Yf*a[Y+1,X]+Xf*Yf*a[Y+1,X+1]
 return out
def fill_nan(y):
 mask=np.isfinite(y)
 if mask.all():return y
 if not mask.any():return None
 return np.interp(np.arange(len(y)),np.flatnonzero(mask),y[mask])
all_routes=[]
for rally,smeta,dense,ui,bounds,v in stages:
 lon0,lat0=smeta['origin'];lon,lat=lonlat(dense[:,0],dense[:,1],lon0,lat0)
 h=sample(lon,lat); dem_coverage=float(np.isfinite(h).mean()); mh=fill_nan(h)
 if mh is None:
  if np.ptp(v[:,2])>3:mh=dense[:,2];elev_source='Archived route elevations, method unknown'
  else: mh=np.zeros(len(dense));elev_source='No DEM coverage; flat estimated profile'
 else:elev_source=SOURCE if dem_coverage==1 else SOURCE+' with missing intervals interpolated'
 # stabilize sampling at irregular intervals on the 20m-scale, not a fabricated terrain.
 s=distances(dense); regular=np.linspace(0,s[-1],max(2,math.ceil(s[-1]/10)+1)); rh=np.interp(regular,s,mh)
 smooth=gaussian_filter1d(rh,2.0,mode='nearest'); hm=np.interp(s,regular,smooth)
 # Some archives have actual elevation; compare with DEM and retain only metadata for provenance.
 smeta['demCoverage']=round(dem_coverage,4);smeta['elevationSource']=elev_source
 smeta['elevationMinM']=round(float(hm.min()),1);smeta['elevationMaxM']=round(float(hm.max()),1)
 smeta['climbM']=round(float(np.maximum(0,np.diff(hm)).sum()))
 smeta['profile']=[round(float(q),1) for q in np.interp(np.linspace(0,s[-1],121),s,hm)]
 smeta['lengthKm']=round(s[-1]/1000,3)
 smeta['archiveAltitudePresent']=bool(np.ptp(v[:,2])>3)
 # Terrain DEM 100m nominal spacing and 1.5 km apron plus all coverage rectangle,
 # values signed 16 bit meters little endian, compressed as base64 for JS fetch.
 minx,minz,maxx,maxz=bounds
 nx=max(17,min(160,math.ceil((maxx-minx)/120)+1)); nz=max(17,min(160,math.ceil((maxz-minz)/120)+1))
 X,Zz=np.meshgrid(np.linspace(minx,maxx,nx),np.linspace(minz,maxz,nz))
 glon,glat=lonlat(X.flatten(),Zz.flatten(),lon0,lat0)
 grid=sample(glon,glat);gcov=float(np.isfinite(grid).mean())
 if gcov<1:
  grid=np.where(np.isfinite(grid),grid,float(np.median(hm)))
 terrain={'width':nx,'height':nz,'minX':round(float(minx),2),'maxX':round(float(maxx),2),'minZ':round(float(minz),2),'maxZ':round(float(maxz),2),'encoding':'int16-le-base64','values':base64.b64encode(np.rint(grid).astype('<i2').tobytes()).decode(),'coverage':round(gcov,4),'source':SOURCE}
 points=[[round(float(x),2),round(float(z),2),round(float(y),2)] for (x,z,_),y in zip(dense,hm)]
 data={'id':smeta['id'],'origin':smeta['origin'],'lengthKm':smeta['lengthKm'],'points':points,'terrain':terrain,'elevationSource':smeta['elevationSource'],'routeSource':smeta['routeSource']}
 dump(OUT/smeta['routeFile'],data)
 all_routes.append(data)
 print(smeta['id'],smeta['name'],smeta['lengthKm'],len(points),'h',smeta['elevationMinM'],smeta['elevationMaxM'],'dem',dem_coverage,gcov,flush=True)
dump(OUT/'full-wrc-rallies.json',manifest)
# One file optional offline debug only; deploy separate per-route to avoid upfront download.
dump(OUT/'full-wrc-stages.json',{'version':1,'sources':manifest['sources'],'rallies':[dict((k,v) for k,v in a.items() if k!='stages')|{'stages':[dict(s)|next(y for y in all_routes if y['id']==s['id']) for s in a['stages']]} for a in rallies]})
print('Total',len(all_routes),sum(s['lengthKm'] for s in all_routes),'km',sum(len(s['points']) for s in all_routes),'points',sum(len(v['terrain']['values']) for v in all_routes),'terrain characters',flush=True)
