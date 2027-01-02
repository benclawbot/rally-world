#!/usr/bin/env python3
"""OpenStreetMap-derived *separate* Dhrontal vineyard layer (ODbL 1.0).
Read an explicitly provided OSM XML extract and existing WRC route pack, preserve
mapped vineyard geometry; infer only a rough planting direction from polygon axis.
Never copies OSM contributor account names, timestamps or unrelated source tags.
No network calls; source acquisition is one bounded API bbox request, recorded below.
"""
import argparse,collections,gzip,hashlib,json,math,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('osm',type=Path);p.add_argument('route',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 r=json.load(gzip.open(a.route));assert r['id']=='germany-ss17';lon0,lat0=r['origin'];R=6371008.8
 root=ET.parse(a.osm).getroot();bound=root.find('bounds');assert bound is not None
 def local(lon,lat):return [round(math.radians(lon-lon0)*R*math.cos(math.radians(lat0)),2),round(math.radians(lat-lat0)*R,2)]
 nodes={n.get('id'):local(float(n.get('lon')),float(n.get('lat'))) for n in root.findall('node')}
 road=np.array(r['points'])[:,:2];aa=road[:-1];bb=road[1:];d=bb-aa;d2=np.sum(d*d,axis=1)
 def distance(x):
  t=np.clip(np.sum((x-aa)*d,axis=1)/np.maximum(d2,1e-9),0,1);return float(np.sqrt(np.min(np.sum((x-aa-d*t[:,None])**2,axis=1))))
 polys=[]
 for w in root.findall('way'):
  tags={n.get('k'):n.get('v') for n in w.findall('tag')}
  if tags.get('landuse')!='vineyard':continue
  ids=[q.get('ref') for q in w.findall('nd')]
  if len(ids)<4 or ids[0]!=ids[-1] or len(ids)>1025 or any(v not in nodes for v in ids):continue
  ring=np.array([nodes[n] for n in ids[:-1]],dtype=float)
  if len(ring)<3:continue
  # Remove duplicate consecutive vertices from the source polygon only.
  ring=ring[np.r_[True,np.any(ring[1:]!=ring[:-1],axis=1)]]
  if len(ring)<3:continue
  roll=np.roll(ring,-1,axis=0);cross=ring[:,0]*roll[:,1]-roll[:,0]*ring[:,1];A=float(np.sum(cross)/2)
  if abs(A)<50:continue
  centroid=((ring+roll)*cross[:,None]).sum(axis=0)/(6*A)
  dist=min(distance(x) for x in [*ring,centroid]);
  if dist>350:continue
  # Approximate row direction along principal long axis, not surveyed vine rows.
  # Weight samples by actual edge length to remove irregular-node-density bias.
  ds=np.linalg.norm(roll-ring,axis=1);mids=(ring+roll)/2
  mean=np.sum(ds[:,None]*mids,axis=0)/np.sum(ds);C=(mids-mean).T@((mids-mean)*ds[:,None]);_,V=np.linalg.eigh(C);v=V[:,-1];axis=math.atan2(v[1],v[0])%math.pi
  bbox=[*ring.min(axis=0),*ring.max(axis=0)];polys.append({'way':int(w.get('id')),'ring':ring.tolist(),'axis':round(axis,8),'bbox':bbox,'area':round(abs(A),2),'nearRouteM':round(dist,2)})
 polys.sort(key=lambda a:a['way']);assert polys
 data={'version':1,'stage':r['id'],'origin':r['origin'],'license':'ODbL-1.0','attribution':'© OpenStreetMap contributors','source':'https://www.openstreetmap.org/copyright','sourceAssetSHA256':sha(a.osm),'routePackSHA256':sha(a.route),'sourceBBox':{k:float(v) for k,v in bound.attrib.items()},'note':'Mapped vineyard boundaries; planting row direction inferred, not surveyed. This is a separable derived database under ODbL 1.0.','vineyards':polys}
 raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0));print(json.dumps({'vineyards':len(polys),'vertices':sum(len(p['ring']) for p in polys),'areasM2':sum(p['area'] for p in polys),'gzipBytes':a.out.stat().st_size,'sha256':sha(a.out),'sourceSHA256':sha(a.osm)},indent=2))
if __name__=='__main__':main()
