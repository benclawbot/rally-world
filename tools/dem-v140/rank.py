#!/usr/bin/env python3
"""Rank additional WRC DSM work using only existing cached 80m/ESA inputs.
No new network/downloads. Corridor metrics, openness and predicted bytes.
"""
import json,gzip,base64,numpy as np,math,pathlib
from scipy.spatial import cKDTree
assets=pathlib.Path('../rally-v136-cloud/dist/assets')
oldm=json.load(open(assets/'full-wrc-v135/manifest.json'))
desc=json.load(open(assets/'full-wrc-v132/manifest.json'))['stages']
mtn=json.load(open('../wrc-v139-dem/full-mountain/data-audit.json'))['stages']
ratio=np.array([s['bytes']/s['oldBytes'] for s in mtn])
print('Actual V139 compressed ratio median / p90:',np.median(ratio),np.quantile(ratio,.9))
def decode(o):
 a=np.frombuffer(base64.b64decode(o['values']),dtype='<i2').reshape(o['height'],o['width']).astype(np.int64)
 if o['encoding']=='predictive-int16-le-base64':a=a.cumsum(0).cumsum(1)
 return a*(o.get('scale',1))
def densify(points):
 seq=[]
 for a,b in zip(points[:-1],points[1:]):
  n=max(1,math.ceil(np.linalg.norm(b[:2]-a[:2])/40));seq.extend(np.linspace(a[:2],b[:2],n,endpoint=False))
 seq.append(points[-1,:2]);return np.asarray(seq)
def grid(o):return np.meshgrid(np.linspace(o['minX'],o['maxX'],o['width']),np.linspace(o['minZ'],o['maxZ'],o['height']))
report=[]
for s in desc:
 if s['rallyId'] in ['monte-carlo','corsica']:continue
 id=s['id'];r=json.load(gzip.open(assets/'full-wrc-v132'/f'{id}.json.gz','rt'));p=np.asarray(r['points']);kd=cKDTree(densify(p))
 old=json.load(gzip.open(assets/'full-wrc-v135'/f'{id}.json.gz','rt'));X,Y=grid(old);distance=kd.query(np.c_[X.ravel(),Y.ravel()])[0].reshape(X.shape)
 z=decode(old);sx=(old['maxX']-old['minX'])/(old['width']-1);sy=(old['maxZ']-old['minZ'])/(old['height']-1)
 gy,gx=np.gradient(z,sy,sx);slope=np.hypot(gx,gy);ddx=np.gradient(gx,sx,axis=1)*sx*sx;ddy=np.gradient(gy,sy,axis=0)*sy*sy;curv=np.hypot(ddx,ddy)
 # Exclude protected road mesh and distant data that is least legible.
 sel=(distance>=180)&(distance<=2300)&(z>-32000);near=(distance>=180)&(distance<=1000)&(z>-32000)
 cover=json.load(gzip.open(assets/'full-wrc-v136'/f'{id}.json.gz','rt'));XX,YY=grid(cover);D=kd.query(np.c_[XX.ravel(),YY.ravel()])[0].reshape(XX.shape)
 labels=np.frombuffer(base64.b64decode(cover['values']),np.uint8).reshape(XX.shape)
 nearcover=(D<220)&(labels!=0)
 openness=1-np.mean(labels[nearcover]==10)
 visual=np.percentile(z[sel],[5,95]);rng=float(visual[1]-visual[0]);rr=float(np.ptp(p[:,2]))
 # Reject old missing data (all usable WRC inputs already had coverage).
 metrics={'id':id,'rally':s['rallyId'],'typ':s['typ'],'routeKm':s['lengthKm'],'routeReliefM':rr,'visualReliefP90M':rng,'slopeP95':float(np.percentile(slope[sel],95)),'nearSlopeP95':float(np.percentile(slope[near],95)),'curvatureP95M':float(np.percentile(curv[sel],95)),'nearCurvatureP95M':float(np.percentile(curv[near],95)),'openness220m':float(openness),'oldBytes':oldm[id]['bytes']}
 a,b,c,e=[old[k] for k in ['minX','minZ','maxX','maxZ']]
 full_cells=(math.ceil((c-a)/35)+1)*(math.ceil((e-b)/35)+1)
 # 4700m is existing visual apron. A 3.0km variant has 400m transition
 # inside its boundary (effective full-res apron ≥2.6km); other terrain uses 80m.
 crop_cells=(math.ceil((c-a-2*(4700-3000))/35)+1)*(math.ceil((e-b-2*(4700-3000))/35)+1)
 metrics.update({'full35mCells':full_cells,'full35mEstBytes':math.ceil(oldm[id]['bytes']*np.quantile(ratio,.9)),'crop3000mCells':crop_cells,'crop3000mEstBytes':math.ceil(oldm[id]['bytes']*np.quantile(ratio,.9)*crop_cells/full_cells)})
 report.append(metrics)
# Relative percentile rank, not arbitrary fabricated meters. Weight measured
# slope/curvature more than route relief and modestly favor open roadside views.
for k,w in [('slopeP95',.24),('nearSlopeP95',.16),('curvatureP95M',.18),('nearCurvatureP95M',.13),('routeReliefM',.12),('visualReliefP90M',.12),('openness220m',.05)]:
 vals=np.array([s[k] for s in report]);order=np.argsort(vals);rank=np.empty(len(vals));rank[order]=np.linspace(0,1,len(vals))
 for s,t in zip(report,rank):s['score']=s.get('score',0)+w*float(t)
for s in report:
 # Mostly flat, heavily forested tracks may have a high DSM texture-slope
 # rating from vegetation; absolute terrain relief protects against ranking
 # canopy noise above open mountains.
 s['score']*=.72+.28*min(1,s['routeReliefM']/250)
report.sort(key=lambda s:s['score'],reverse=True)
for n,s in enumerate(report,1):s['rank']=n
json.dump(report,open('ranked-stages.json','w'),indent=2)
print('RANK | stage | score | route relief | visual relief | slope | open | full/crop cents')
for s in report[:24]:
 print(f"{s['rank']:2d} {s['id']:18} {s['score']:.3f} {s['routeReliefM']:6.0f} {s['visualReliefP90M']:6.0f} {s['slopeP95']:.3f} {s['openness220m']:.2f} {s['full35mEstBytes']//1000:4}k {s['crop3000mEstBytes']//1000:4}k")
# Select strongest prefix with first-order site payload estimate. No
# downloading here; explicit optional recommendation based on budget.
for mode,budget in [('full35mEstBytes',1_400_000),('crop3000mEstBytes',1_400_000)]:
 chosen=[];used=0
 for s in report:
  if used+s[mode]>budget:continue
  if s['score']<.58:continue
  chosen.append(s['id']);used+=s[mode]
 print(mode,used,chosen)
