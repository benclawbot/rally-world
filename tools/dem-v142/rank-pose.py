#!/usr/bin/env python3
"""Offline visibility proxy for V142; existing approved 80m & ESA data only.
Ray samples are terrain/landcover estimates, not captured rendered visibility.
Use archived V139/V140 measured uplift as baseline, no new source fetched.
"""
from pathlib import Path
import json,base64,gzip,math,numpy as np
from scipy.ndimage import map_coordinates
root=Path(__file__).resolve().parents[1]
assets=root/'rally-v136-cloud/dist/assets'
previous=json.load(open(root/'wrc-v140-plan/ranked-stages.json'))
demo=json.load(open(root/'wrc-v140-plan/full-v140/data-audit.json'))['stages']
prior=json.load(open(root/'wrc-v139-dem/full-mountain/data-audit.json'))['stages']
done={s['id'] for s in demo+prior};ratios=np.array([x['bytes']/x['oldBytes'] for x in demo+prior])
def load(version,id):return json.load(gzip.open(assets/f'full-wrc-v{version}'/(id+'.json.gz'),'rt'))
def field(o,dtype):
 a=np.frombuffer(base64.b64decode(o['values']),dtype=dtype).reshape(o['height'],o['width'])
 if o['encoding']=='predictive-int16-le-base64':a=a.astype(np.int64).cumsum(0).cumsum(1)
 return a*(o.get('scale',1))
def sample(o,a,x,z,order=1):
 coords=[(z-o['minZ'])*(o['height']-1)/(o['maxZ']-o['minZ']),(x-o['minX'])*(o['width']-1)/(o['maxX']-o['minX'])]
 return map_coordinates(a,coords,order=order,mode='nearest',prefilter=False)
def pctl(vals,q):
 return float(np.percentile(vals,q)) if vals.size else 0.
report=[]
for s in previous:
 id=s['id']
 o=load(135,id);v=field(o,'<i2').astype(float);l=load(136,id);lc=field(l,'uint8').astype(float)
 p=np.asarray(load(132,id)['points'])
 chain=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
 # 100 m route stance; camera 3.3 m above actual route height, sampling forward +-60 degrees.
 stations=np.arange(100,chain[-1]-100,100);x=np.interp(stations,chain,p[:,0]);z=np.interp(stations,chain,p[:,1]);y=np.interp(stations,chain,p[:,2])+3.3
 angle=np.arctan2(np.interp(stations+20,chain,p[:,1])-np.interp(stations-20,chain,p[:,1]),np.interp(stations+20,chain,p[:,0])-np.interp(stations-20,chain,p[:,0]))
 theta=angle[:,None,None]+np.radians(np.linspace(-60,60,17))[None,:,None];d=np.arange(80,3041,80)
 xx=x[:,None,None]+np.cos(theta)*d[None,None,:];zz=z[:,None,None]+np.sin(theta)*d[None,None,:]
 h=sample(o,v,xx,zz)
 cover=sample(l,lc,xx,zz,0)
 # Conservative tree cover obstacle hint: add 8 m on first 320 m of tree cells. DSM
 # already includes unresolved canopy contributions, so calculate with & without this separate proxy.
 elev=np.degrees(np.arctan2(h-y[:,None,None],d))
 oc= np.degrees(np.arctan2(h+np.where((cover==10)&(d<=320),8,0)-y[:,None,None],d))
 near=(d<400)
 far=(d>=400)
 nearH=np.max(oc[:,:,near],axis=2)
 farH=np.max(elev[:,:,far],axis=2)
 farDist=d[far][np.argmax(elev[:,:,far],axis=2)]
 farVisible=farH>nearH+0.15
 farBare=farH>np.max(elev[:,:,near],axis=2)+0.15
 # Surface carrying skyline may be visible even if canopy is partly porous; track both proxies.
 steepSky=farVisible & (farH>0.8)
 openAmp=np.where(farVisible, np.maximum(0,farH-nearH),0)
 skyRelief=np.ptp(np.where(farVisible,farH,nearH),axis=1)
 # Slope/curvature of actually viewed visible far surface at highest angle point.
 gx,gy=np.gradient(v);cur=np.hypot(np.gradient(gx,axis=0),np.gradient(gy,axis=1))
 ii=np.argmax(elev[:,:,far],axis=2)+np.count_nonzero(near)
 cx=np.take_along_axis(xx,ii[:,:,None],axis=2)[:,:,0];cz=np.take_along_axis(zz,ii[:,:,None],axis=2)[:,:,0]
 ridgeCurv=sample(o,cur,cx,cz)
 ret=dict(s);ret.update({'already35m':id in done,'samples':int(len(stations)*17),'farVisibleFraction':float(farVisible.mean()),'farVisibleBareFraction':float(farBare.mean()),'openHighHorizonFraction':float(steepSky.mean()),'visibleFarHorizonP75Deg':pctl(farH[farVisible],75),'visibleFarHorizonRiseP75Deg':pctl(openAmp[farVisible],75),'skylineReliefP75Deg':pctl(skyRelief,75),'visibleFarRidgeCurvP75':pctl(ridgeCurv[farVisible],75),'visibleFarDistMedianM':pctl(farDist[farVisible],50)})
 # Scale score by view opportunities and actual existing absolute relief; modest canopy penalty.
 # Retain source benefit even when partially tree-masked, but favour more out-the-window views.
 ret['visibleScore']=s['score']*(.40+.35*ret['farVisibleFraction']+.25*min(1,max(0,ret['visibleFarHorizonP75Deg'])/12))*(.75+.25*min(1,s['visualReliefP90M']/400))
 ret['byteEstimateP90']=int(math.ceil(s['oldBytes']*np.quantile(ratios,.9)))
 priority=np.mean(np.where(farVisible,np.maximum(farH,0),0),axis=1); order=np.argsort(priority)[::-1]; ret['pilotStations']=[{'m':int(stations[j]),'score':float(priority[j]),'visibleRays':int(farVisible[j].sum())} for j in order[:5]];report.append(ret)
report.sort(key=lambda x:x['visibleScore'],reverse=True)
remaining=[x for x in report if not x['already35m']]
for i,s in enumerate(remaining,1):s['remainingRank']=i
chosen=[];budget=1_450_000;used=0
# Rank high-impact 6–10. Hold >50 kB safety margin, keep candidate broad enough.
for s in remaining:
 if len(chosen)>=10:break
 if s['byteEstimateP90']+used<=budget:chosen.append(s['id']);used+=s['byteEstimateP90']
out={'method':'Existing 80 m DEM + 2021 ESA cover; 100m route stations, 17 rays ±60°, 80m intervals to 3040m; 8m near canopy proxy on first 320m; not rendered visibility, not new GLO30 data. High resolution expected benefit based on V139/V140 measurements and present relief; exact route untouched.','already35m':sorted(done),'priorSizeRatioP90':float(np.quantile(ratios,.9)),'recommended':chosen,'p90EstimatedBytes':used,'ranked':report}
Path(__file__).with_name('ranked-v142-pose.json').write_text(json.dumps(out,indent=2)+'\n')
for s in remaining[:18]:print(s['remainingRank'],s['id'],round(s['visibleScore'],3),round(s['farVisibleFraction'],2),round(s['visibleFarHorizonP75Deg'],1),round(s['skylineReliefP75Deg'],1),s['byteEstimateP90'])
print('chosen',chosen,'est bytes',used)
for group in ['finland','sweden','estonia','germany','spain','wales','portugal']:
 s=next(q for q in remaining if q['rally']==group);print('top per region',group,s['id'],s['remainingRank'],round(s['visibleScore'],3))
