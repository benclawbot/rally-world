"""Align new roads to existing land instead of excavating mountain-height
trenches. Preserve actual connector XY, endpoint elevations, smooth grades."""
import sys,json, numpy as np
from scipy.ndimage import gaussian_filter1d
p=json.load(open(sys.argv[1]));res=[]
for q in p['connectors']:
 a=np.array(q['points']);x=a[:,:2];ds=np.linalg.norm(np.diff(x,axis=0),axis=1);d=np.r_[0,np.cumsum(ds)]
 # Some endpoints are naturally steep. No extra vertical discontinuity at any
 # old driveway: preserve exact endpoint datum and first graded transition.
 mid=d[-1];dist=np.minimum(d,mid-d)
 q0,q1=q['aY'],q['bY'];base=a[:,2];raw=a[:,3]
 delta=np.clip((dist-22)/max(10,min(95,mid*.22)),0,1);blend=delta*delta*(3-2*delta)
 uniform=np.linspace(0,mid,len(d));step=mid/max(1,len(d)-1)
 target=np.interp(d,uniform,gaussian_filter1d(np.interp(uniform,d,raw),max(.4,40/step),mode='nearest'))
 y=base*(1-blend)+target*blend;y[0]=q0;y[-1]=q1
 G=max(.108,abs(q1-q0)/mid+.001);G=min(.138,G)
 assert abs(q1-q0)<=G*mid,(q['a'],q['b'],mid,q0,q1)
 lo=np.maximum(q0-G*d,q1-G*(mid-d));hi=np.minimum(q0+G*d,q1+G*(mid-d))
 for i in range(10):
  y=np.clip(y,lo,hi);y[0]=q0;y[-1]=q1
  for k in range(1,len(y)):y[k]=np.clip(y[k],y[k-1]-G*ds[k-1],y[k-1]+G*ds[k-1])
  y[-1]=q1
  for k in range(len(y)-2,-1,-1):y[k]=np.clip(y[k],y[k+1]-G*ds[k],y[k+1]+G*ds[k])
  y[0]=q0
  if i<9:
   sm=np.interp(d,uniform,gaussian_filter1d(np.interp(uniform,d,y),max(.4,12/step),mode='nearest'))
   smooth=np.clip(dist/20,0,1);y=y*(1-smooth)+sm*smooth
 y[0]=q0;y[-1]=q1
 g=np.max(np.abs(np.diff(y)/ds));assert g<=G+1e-7,(q['a'],q['b'],g,G)
 q['points']=[[float(x[i,0]),float(x[i,1]),float(y[i])] for i in range(len(y))]
 q['maxGradePct']=round(g*100,3)
 q['baseCutM']=round(float(np.max(np.abs(raw-base))),3)
 q['newCutM']=round(float(np.max(np.abs(raw-y))),3)
 q['rmsCutBefore']=round(float(np.sqrt(np.mean((raw-base)**2))),3)
 q['rmsCutAfter']=round(float(np.sqrt(np.mean((raw-y)**2))),3)
 res.append(q)
p['connectors']=res
open(sys.argv[2],'w').write(json.dumps(p,separators=(',',':')))
print(json.dumps({'maxGrade':max(q['maxGradePct'] for q in res),'maxCutBefore':max(q['baseCutM'] for q in res),'maxCutAfter':max(q['newCutM'] for q in res),'medianRmsBefore':float(np.median([q['rmsCutBefore'] for q in res])),'medianRmsAfter':float(np.median([q['rmsCutAfter'] for q in res])),'largest':[{'a':q['a'],'b':q['b'],'before':q['baseCutM'],'after':q['newCutM']} for q in sorted(res,key=lambda q:q['newCutM'],reverse=True)[:6]]},indent=2))
