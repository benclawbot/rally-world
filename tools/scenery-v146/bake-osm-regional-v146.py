#!/usr/bin/env python3
"""Bounded offline OSM-derived source layer; ODbL 1.0, no contributor metadata."""
import argparse,collections,gzip,hashlib,json,math,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def area(a):
 b=np.roll(a,-1,axis=0);return float(abs(np.sum(a[:,0]*b[:,1]-a[:,1]*b[:,0]))/2)
def inside(q,p):
 x,y=q;inside=False
 for a,b in zip(p,np.roll(p,-1,axis=0)):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
 return inside
def rect(p):
 best=None
 for a,b in zip(p,np.roll(p,-1,axis=0)):
  d=b-a
  if np.linalg.norm(d)<.1:continue
  axis=math.atan2(d[1],d[0])%math.pi
  co,si=math.cos(axis),math.sin(axis);R=np.array([[co,-si],[si,co]]);q=p@R;lo=q.min(0);hi=q.max(0);w,l=hi-lo;A=w*l
  if best is None or A<best[0]:best=(A,axis,R,lo,hi)
 if not best:return
 A,axis,R,lo,hi=best
 if A<=0 or area(p)/A<.85:return
 c=((lo+hi)/2)@R.T;dims=hi-lo
 if dims.min()<4.1 or dims.max()>28 or area(p)<32:return
 for f in [.96,.92,.88,.84,.80,.74,.68]:
  H=dims*f/2
  corners=np.array([[-H[0],-H[1]],[H[0],-H[1]],[H[0],H[1]],[-H[0],H[1]]])@R.T+c
  if all(inside(q,p) for q in corners):
   return [round(float(v),3) for v in c],round(axis,8),[round(float(v),3) for v in dims*f],round(f,2),round(area(p)/A,3)
def num(s):
 try:return float(s) if 0<float(s)<90 else None
 except:return None
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,default=HERE.parent/'rally-v136-cloud/dist/assets/full-wrc-v132');p.add_argument('--out',type=Path,default=HERE/'assets/full-wrc-v146-osm');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 raws={p.stem:p for p in (HERE/'osm-v146-raw').glob('*.osm')};m=[];report=[]
 for sid,file in sorted(raws.items()):
  rp=a.base/(sid+'.json.gz');r=json.load(gzip.open(rp));lon0,lat0=r['origin'];R=6371008.8
  def local(lon,lat):return [round(math.radians(lon-lon0)*R*math.cos(math.radians(lat0)),2),round(math.radians(lat-lat0)*R,2)]
  root=ET.parse(file).getroot();bound=root.find('bounds');assert bound is not None
  nodes={n.get('id'):local(float(n.get('lon')),float(n.get('lat'))) for n in root.findall('node')};powerNodes={n.get('id'):next((t.get('v') for t in n.findall('tag')if t.get('k')=='power'),None)for n in root.findall('node')}
  road=np.array(r['points'])[:,:2];aa=road[:-1];bb=road[1:];d=bb-aa;d2=np.sum(d*d,axis=1)
  def dist(x):
   t=np.clip(np.sum((x-aa)*d,axis=1)/np.maximum(d2,1e-9),0,1);return float(np.sqrt(np.min(np.sum((x-aa-d*t[:,None])**2,axis=1))))
  buildings=[];lines=[];sourceCounts=collections.Counter()
  for w in root.findall('way'):
   tags={n.get('k'):n.get('v') for n in w.findall('tag')};ids=[q.get('ref') for q in w.findall('nd')]
   if len(ids)<2 or len(ids)>4096 or any(v not in nodes for v in ids):continue
   btype=tags.get('building');lt=next((key for key in ['barrier','power','railway'] if key in tags),None)
   if btype:sourceCounts['building:'+btype]+=1
   if lt:sourceCounts[lt+':'+tags[lt]]+=1
   if btype in ('yes','house','detached','residential','apartments') and len(ids)>3 and ids[0]==ids[-1]:
    ring=np.array([nodes[n] for n in ids[:-1]],dtype=float);ring=ring[np.r_[True,np.any(ring[1:]!=ring[:-1],axis=1)]]
    if len(ring)<3 or len(ring)>36:continue
    fitted=rect(ring)
    if not fitted:continue
    c,axis,dims,shrink,fit=fitted;rd=dist(c)
    if rd<24 or rd>230:continue
    height=num(tags.get('height'));levels=num(tags.get('building:levels'));
    if height is not None and not 3.5<height<20:height=None
    if levels is not None and not 1<=levels<=5:levels=None
    buildings.append({'way':int(w.get('id')),'type':btype,'ring':ring.tolist(),'center':c,'axis':axis,'extent':dims,'fitRatio':fit,'shrink':shrink,'height':height,'levels':levels,'roadM':round(rd,2)})
   kind=tags.get(lt) if lt else None
   if lt=='barrier' and kind in ('wall','retaining_wall','guard_rail','fence','hedge') or lt=='power' and kind in ('minor_line','line') or lt=='railway' and kind=='rail':
    pp=[nodes[n] for n in ids]
    near=min(dist(p) for p in pp)
    if near>240:continue
    if np.sum(np.linalg.norm(np.diff(np.array(pp),axis=0),axis=1))<7:continue
    lines.append({'way':int(w.get('id')),'kind':kind,'feature':lt,'points':pp,'height':num(tags.get('height')),'supports':[j for j,n in enumerate(ids)if powerNodes.get(n)in('pole','tower')],'nearRouteM':round(near,2)})
  buildings.sort(key=lambda p:p['roadM']);buildings=buildings[:120]
  lines.sort(key=lambda p:p['nearRouteM']);lines=lines[:40]
  bounds={k:float(v) for k,v in bound.attrib.items()}
  source='https://api.openstreetmap.org/api/0.6/map?bbox='+','.join(str(bounds[k]) for k in ['minlon','minlat','maxlon','maxlat'])
  data={'version':1,'stage':sid,'origin':r['origin'],'license':'ODbL-1.0','attribution':'© OpenStreetMap contributors','source':source,'sourceAssetSHA256':sha(file),'routePackSHA256':sha(rp),'sourceBBox':bounds,'buildings':buildings,'lines':lines,'note':'Separable derived ODbL data, footprint polygons and mapped feature lines. Geometry is representative only: inferred regional mesh height/roof when no surveyed source; no calendar-era identity claim. No contributor names/timestamps.'}
  raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode();out=a.out/(sid+'.json.gz');out.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))
  info={'id':sid,'file':'assets/full-wrc-v146-osm/'+out.name,'bytes':out.stat().st_size,'sha256':sha(out),'source':source,'sourceSHA256':sha(file),'buildingCandidates':len(buildings),'lineCandidates':len(lines),'lineTypes':dict(collections.Counter(x['kind']for x in lines))}
  m.append(info);report.append({**info,'sourceCounts':sourceCounts,'buildingsWithMeasuredHeight':sum(x['height'] is not None for x in buildings),'buildingsWithLevels':sum(x['levels'] is not None for x in buildings),'sourceNodeCount':len(nodes)})
 manifest={x['id']:{'path':x['file'],'sha256':x['sha256'],'bytes':x['bytes'],'license':'ODbL-1.0'} for x in m if x['id'] in ('corsica-ss13','estonia-ss03','finland-ss15','portugal-ss16') and x['buildingCandidates']+x['lineCandidates']>0}
 (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(HERE/'osm-regional-bake-proof-v146.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(m,indent=2))
if __name__=='__main__':main()
