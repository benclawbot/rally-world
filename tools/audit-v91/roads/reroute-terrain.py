"""Refine steep shoulder-cut candidates with terrain-constrained routing.
A* uses existing height field, curvature-tested smooth paths and no crossings."""
import sys,json,heapq,math,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
from scipy.interpolate import CubicSpline, splprep, splev
w=json.load(open(sys.argv[1]));plan=json.load(open(sys.argv[2]));grid=np.fromfile(sys.argv[3],dtype=np.float32).reshape(361,641,2)
raw=grid[:,:,0];H=gaussian_filter(raw,.85);S=50.;P=plan['connectors'];nodes=w['nodes']+[{'x':s['x'],'z':s['z'],'y':s['y'],'links':[s['edge']]} for s in plan['splits']]
edges=w['edges'];road=np.concatenate([np.array(e['points'])[:,:2] for e in edges]);ei=np.concatenate([np.full(len(e['points']),e['id']) for e in edges]);tree=cKDTree(road)
lake=np.concatenate([np.array(l['polygon'])[::3] for l in w['lakes']]);lt=cKDTree(lake)
gx,gz=np.meshgrid(np.arange(641)*S-16000,np.arange(361)*S-9000);G=np.column_stack([gx.ravel(),gz.ravel()]);roadDist=tree.query(G,k=1)[0].reshape(H.shape);lakeDist=lt.query(G,k=1)[0].reshape(H.shape)
def unit(v):return v/max(1e-10,np.linalg.norm(v))
def hsample(p,field=H):return map_coordinates(field,[(p[:,1]+9000)/S,(p[:,0]+16000)/S],order=1,mode='nearest')
def length(p):return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def cumulative(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def maxradius(p):
 v=np.diff(p,axis=0);d=np.linalg.norm(v,axis=1);u=v/np.maximum(d[:,None],1e-9);theta=np.arccos(np.clip(np.einsum('ij,ij->i',u[1:],u[:-1]),-1,1));return np.min((d[1:]+d[:-1])*.5/np.maximum(theta,1e-8))
def gradeCost(p,q):
 d=cumulative(p);at=hsample(p,raw);base=hsample(p,grid[:,:,1]);mid=d[-1];dist=np.minimum(d,mid-d)
 u=np.linspace(0,mid,len(d));step=mid/max(1,len(d)-1)
 target=np.interp(d,u,gaussian_filter1d(np.interp(u,d,at),max(.4,40/step),mode='nearest'))
 blend=np.clip((dist-22)/max(10,min(95,mid*.22)),0,1);blend=blend*blend*(3-2*blend);y=base*(1-blend)+target*blend
 y0=q['aY'];y1=q['bY'];g=max(.108,abs(y1-y0)/mid+.001);ds=np.diff(d)
 lo=np.maximum(y0-g*d,y1-g*(mid-d));hi=np.minimum(y0+g*d,y1+g*(mid-d))
 y=np.clip(y,lo,hi);y[0]=y0;y[-1]=y1
 for k in range(1,len(y)):y[k]=np.clip(y[k],y[k-1]-g*ds[k-1],y[k-1]+g*ds[k-1])
 y[-1]=y1
 for k in range(len(y)-2,-1,-1):y[k]=np.clip(y[k],y[k+1]-g*ds[k],y[k+1]+g*ds[k])
 y[0]=y0
 cut=np.abs(at-y);return (float(np.max(cut)),float(np.sqrt(np.mean(cut**2))))
def validate(p,q,k,others):
 A,B=p[0],p[-1];da=np.linalg.norm(p-A,axis=1);db=np.linalg.norm(p-B,axis=1);a,b=q['a'],q['b']
 if np.any(np.abs(p[:,0])>15970) or np.any(np.abs(p[:,1])>8970):return False
 dist,i=tree.query(p,k=8);nearids=ei[i];ok=((da[:,None]<27)&np.isin(nearids,nodes[a]['links']))|((db[:,None]<27)&np.isin(nearids,nodes[b]['links']))
 if np.any((dist<17)&~ok) or np.min(lt.query(p,k=1)[0])<83:return False
 for j,other,tt in others:
  if j==k:continue
  share=set((a,b))&set((other['a'],other['b']));allow=np.zeros(len(p),bool)
  for n in share:allow|=np.linalg.norm(p-np.array([nodes[n]['x'],nodes[n]['z']]),axis=1)<30
  if np.any((tt.query(p,k=1)[0]<15.5)&~allow):return False
 if maxradius(p)<27:return False
 return True
def simplify(p,eps):
 if len(p)<3:return p
 a=p[0];b=p[-1];d=b-a;t=np.clip(((p-a)*d).sum(1)/max(1e-9,np.dot(d,d)),0,1);err=np.linalg.norm(p-a-t[:,None]*d,axis=1);i=np.argmax(err)
 if err[i]<=eps:return np.array([a,b])
 return np.concatenate([simplify(p[:i+1],eps)[:-1],simplify(p[i:],eps)])
def runA(start,goal,mask,z0,z1,x0,x1,H,oldDistance,weight,preferredElev=None):
 # 8-neighbor terrain-weighted A*. Favor terrain grade under 10%; penalize
 # traversing steep relief so detours/switchbacks form naturally.
 def gridxy(p):return (int(round((p[1]+9000)/S))-z0,int(round((p[0]+16000)/S))-x0)
 a=gridxy(start);b=gridxy(goal);hh,ww=mask.shape
 if not(0<=a[0]<hh and 0<=b[0]<hh and 0<=a[1]<ww and 0<=b[1]<ww):return None
 if mask[a] or mask[b]:mask=mask.copy();mask[a]=mask[b]=False
 gh=H[z0:z1,x0:x1];g=np.full((hh,ww),np.inf);g[a]=0.;prev={};heap=[(math.hypot(a[0]-b[0],a[1]-b[1])*S,0.,a)]
 neigh=[(-1,0,50),(1,0,50),(0,-1,50),(0,1,50),(-1,-1,70.71),(-1,1,70.71),(1,-1,70.71),(1,1,70.71)]
 while heap:
  _,cost,u=heapq.heappop(heap)
  if cost>g[u]+1e-6:continue
  if u==b:
   path=[u]
   while path[-1]!=a:path.append(prev[path[-1]])
   path=np.array(path[::-1]);return np.column_stack(((path[:,1]+x0)*S-16000,(path[:,0]+z0)*S-9000))
  uy,ux=u
  for dy,dx,L in neigh:
   v=(uy+dy,ux+dx)
   if v[0]<0 or v[0]>=hh or v[1]<0 or v[1]>=ww or mask[v]:continue
   if dx and dy and (mask[uy+dy,ux] or mask[uy,ux+dx]):continue
   slope=abs(float(gh[v]-gh[u]))/L
   # Strong penalty for steep relief, no absolute avoidance near endpoints.
   c=L*(1+weight*max(0,slope-.08)**2+5*max(0,slope-.22)**2+min(.40,oldDistance[v]/6500))
   if preferredElev:
    flat=preferredElev[0];c+=L*.12*abs(gh[v]-flat)/max(35,preferredElev[1])
   z=cost+c
   if z<g[v]:g[v]=z;prev[v]=u;heapq.heappush(heap,(z+math.hypot(v[0]-b[0],v[1]-b[1])*S,z,v))
 return None
def route(k,q):
 old=np.array(q['points'])[:,:2];dd=cumulative(old);A=old[0];B=old[-1];L=dd[-1];others=[(j,r,cKDTree(np.array(r['points'])[:,:2])) for j,r in enumerate(P) if j!=k]
 origScore=gradeCost(old,q);best=old;bestScore=origScore;bestVal=origScore[0]+.8*origScore[1]
 # Keep an original short endpoint-approach lead for visually consistent
 # junction angles. Try varied distances and terrain-route cost weights.
 for lead in [50,85,125]:
  a=old[np.searchsorted(dd,min(lead,L*.15))];b=old[max(1,np.searchsorted(dd,L-min(lead,L*.15)))]
  # Entire corridor plus room for real contour detours.
  pad=min(3600,max(1100,L*.58));x0=max(0,int(np.floor((min(A[0],B[0],a[0],b[0])-pad+16000)/S)));x1=min(641,int(np.ceil((max(A[0],B[0],a[0],b[0])+pad+16000)/S))+1)
  z0=max(0,int(np.floor((min(A[1],B[1],a[1],b[1])-pad+9000)/S)));z1=min(361,int(np.ceil((max(A[1],B[1],a[1],b[1])+pad+9000)/S))+1)
  X=gx[z0:z1,x0:x1];Z=gz[z0:z1,x0:x1];loc=np.column_stack((X.ravel(),Z.ravel()))
  nearA=np.hypot(X-A[0],Z-A[1]);nearB=np.hypot(X-B[0],Z-B[1])
  dRoad=roadDist[z0:z1,x0:x1];dLake=lakeDist[z0:z1,x0:x1]
  # Actual road plus buffer; 50 m lattice requires extra centerline clearance.
  blocked=(dRoad<40)|(dLake<103)|(np.abs(X)>15950)|(np.abs(Z)>8950)
  for j,qq,tt in others:
   if not (min(v[0] for v in qq['points'])<=X.max()+80 and max(v[0] for v in qq['points'])>=X.min()-80 and min(v[1] for v in qq['points'])<=Z.max()+80 and max(v[1] for v in qq['points'])>=Z.min()-80):continue
   dist=tt.query(loc,k=1)[0].reshape(X.shape);blocked|=dist<38
  # Endpoint vicinity is a known junction; allow the first/last approach.
  blocked&=~((nearA<85)|(nearB<85));blocked|=dLake<100
  oldD=cKDTree(old).query(loc,k=1)[0].reshape(X.shape)
  for weight in [180,430,900]:
   path=runA(a,b,blocked.copy(),z0,z1,x0,x1,H,oldD,weight)
   if path is None or len(path)<3:continue
   for eps in [15,30,50,70]:
    core=simplify(path,eps)
    # Use exact original start/end and tangent-preserving short lead.
    poly=np.concatenate((A[None,:],a[None,:],core[1:-1],b[None,:],B[None,:]))
    keep=np.r_[True,np.linalg.norm(np.diff(poly,axis=0),axis=1)>8]
    poly=poly[keep]
    d=cumulative(poly)
    if len(d)<4:continue
    for smooth in [0,5,20]:
     try:
      # Endpoint derivatives use connector's original actual directions.
      if smooth==0:
       spline=CubicSpline(d,poly,axis=0,bc_type=((1,unit(old[2]-A)),(1,unit(B-old[-3]))))
       v=spline(np.linspace(0,d[-1],max(40,int(d[-1]/4))))
      else:
       u=d/d[-1];tck,_=splprep(poly.T,u=u,s=len(poly)*smooth,k=min(3,len(poly)-1));v=np.asarray(splev(np.linspace(0,1,max(40,int(d[-1]/4))),tck)).T
       v[0]=A;v[-1]=B
     except Exception:continue
     if length(v)>max(1.0,L*2.7+700) or not validate(v,q,k,others):continue
     m=gradeCost(v,q);val=m[0]+.8*m[1]+2.5*max(0,length(v)/L-1)
     if val<bestVal*.98:
      best=v;bestScore=m;bestVal=val
   if bestScore[0]<14:break
  if bestScore[0]<14:break
 print(q['a'],q['b'],'actual-before',q['newCutM'],'estimated',origScore,'=>',bestScore,'length',round(L),'=>',round(length(best)),flush=True,file=sys.stderr)
 return best,bestScore
# Rework highest cut/fill roads first; updates become obstacle truth for all
# later links so no two authored new roads cross.
klist=sorted(range(len(P)),key=lambda i:P[i]['newCutM'],reverse=True)
for k in klist:
 q=P[k]
 if q['newCutM']<26:continue
 old=np.array(q['points']);best,score=route(k,q)
 q['points']=best.tolist();q['length']=round(length(best),3);q['radius']=round(maxradius(best),2);q['estimate']=score
 # Recoverability checkpoint after each revised connector.
 out={**plan,'connectors':[dict(r,points=np.array(r['points'])[:,:2].tolist()) for r in P]}
 Path(sys.argv[4]).write_text(json.dumps(out,separators=(',',':')))
print('finished',file=sys.stderr)
