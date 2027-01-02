#!/usr/bin/python3
from osgeo import ogr
import json,gzip,base64,numpy as np,pathlib
p=pathlib.Path('scenery-v143');raw=json.load(open(p/'ftw-v147-raw/oittila-ftw-local-fields.json'));mask=json.load(gzip.open(p/'assets/full-wrc-v147-ftw/finland-ss02.json.gz'));idx=np.load(p/'ftw-v147-raw/oittila-ftw-field-index.npy');a=np.frombuffer(base64.b64decode(mask['mask']),np.uint8).reshape(idx.shape)
checks=0;outside=[]
for i,f in enumerate(raw['fields']):
 g=ogr.CreateGeometryFromJson(json.dumps({'type':'MultiPolygon','coordinates':f['parts']}));ys,xs=np.where((idx==i+1)&(a>0));code=1+f['category']*8+f['axisBin']
 for j,k in zip(ys,xs):
  assert a[j,k]==code
  pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(raw['minX']+(k+.5)*4,raw['minY']+(j+.5)*4)
  if not g.Intersects(pt):outside.append([int(i),int(j),int(k)])
  checks+=1
assert not outside,outside[:10]
assert checks==int(np.count_nonzero(a))
print(json.dumps({'verifiedActualSourceRasterCellCenters':checks,'allInsideExactSourcePolygons':True,'cropAndOrientationCodesExact':True}))
