"""Plan road links against exact current geometry. Output is a design preview,
not an installed runtime. All connectors attach to existing nodes initially."""
import sys,json,math,random,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D=json.load(open(sys.argv[1])); nodes=D['nodes'];edges=D['edges'];n=len(nodes)
xy=np.array([[v['x'],v['z']] for v in nodes]);deg=np.array([len(v['links']) for v in nodes]);dead=np.flatnonzero(deg==1);tree=cKDTree(xy)
coords=[];eids=[]
for e in edges:
 p=np.array(e['points'])[:,:2];coords.append(p);eids.extend([e['id']]*len(p))
road=np.concatenate(coords);ei=np.array(eids);rt=cKDTree(road)
lake=np.concatenate([np.array(l['polygon'])[::3] for l in D['lakes']]);lt=cKDTree(lake)
arm=[];neigh=[]
def unit(v):
 d=np.linalg.norm(v);return v/max(1e-9,d)
def ang(a,b):return math.degrees(math.acos(np.clip(np.dot(unit(a),unit(b)),-1,1)))
for v in nodes:
 a=[];b=[];p=xy[v['id']]
 for eid in v['links']:
  e=edges[eid];r=np.array(e['points'])[:,:2];other=e['b'] if e['a']==v['id'] else e['a'];b.append(other)
  r=r if e['a']==v['id'] else r[::-1]
  a.append(unit(r[min(4,len(r)-1)]-p))
 arm.append(a);neigh.append(b)
def direction(node,want):
 # Closest free tangent separated from every incident road. A dead end is
 # preferentially a continuous continuation; moderate deviation permitted.
 a=arm[node];w=unit(want)
 if len(a)==1:
  u=-a[0];delta=ang(w,u)
  if delta<52:return unit(.82*u+.18*w)
  if delta<114:return unit(.68*u+.32*w)
  return None
 angle=math.atan2(w[1],w[0]);options=[]
 for off in [0,15,-15,28,-28,43,-43,60,-60]:
  q=np.array([math.cos(angle+math.radians(off)),math.sin(angle+math.radians(off))])
  clear=min(ang(q,k) for k in a)
  if clear>=35:options.append((abs(off)-.07*clear,q))
 return min(options,key=lambda o:o[0])[1] if options else None
def sampleBezier(A,B,d1,d2,k1,k2,offset=0):
 L=np.linalg.norm(B-A);N=max(15,int(np.ceil(L*1.35/6)))
 t=np.linspace(0,1,N);u=1-t;C=A+d1*k1*L;E=B+d2*k2*L
 p=u[:,None]**3*A+3*u[:,None]**2*t[:,None]*C+3*u[:,None]*t[:,None]**2*E+t[:,None]**3*B
 if offset:
  v=unit(B-A);norm=np.array([-v[1],v[0]])
  p+=norm[None,:]*(np.sin(np.pi*t)**2*offset*L)[:,None]
 return p
def metrics(p):
 d=np.diff(p,axis=0);lens=np.linalg.norm(d,axis=1)
 if np.min(lens)<.001:return None
 u=d/lens[:,None];a=np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))
 radius=np.min((lens[1:]+lens[:-1])*.5/np.maximum(a,1e-7)) if len(a) else 99999
 return lens.sum(),radius
def legal(p,A,B):
 # KDTree clearance against exact runtime centerline samples (<10m spacing).
 # Junction approaches are the only deliberate contact with existing roads.
 da=np.linalg.norm(p-xy[A],axis=1);db=np.linalg.norm(p-xy[B],axis=1)
 if np.min(np.minimum(p[:,0]+16000,16000-p[:,0]))<35 or np.min(np.minimum(p[:,1]+9000,9000-p[:,1]))<35:return False
 d,i=rt.query(p,k=8);nearids=ei[i]
 ok=((da[:,None]<27)&np.isin(nearids,nodes[A]['links']))|((db[:,None]<27)&np.isin(nearids,nodes[B]['links']))
 # Base road ribbon + new ribbon and separation. Close branches are rejected.
 if np.any((d<15.2)&~ok):return False
 if np.min(lt.query(p,k=1)[0])<78:return False
 M=metrics(p)
 if M is None or M[1]<26 or M[0]>np.linalg.norm(p[-1]-p[0])*1.75+200:return False
 return True
def candidate(A,B):
 if A==B or B in neigh[A] or deg[B]>=4:return None
 d=xy[B]-xy[A];L=np.linalg.norm(d)
 if L<48 or L>5500:return None
 x=direction(A,d);y=direction(B,-d)
 if x is None or y is None:return None
 for k in [.28,.38,.20,.47]:
  for off in [0,.16,-.16,.30,-.30]:
   p=sampleBezier(xy[A],xy[B],x,y,k,k,off)
   if legal(p,A,B):
    length,rad=metrics(p)
    # Prefer pair closures over a new spur or an unnecessary long diagonal.
    score=length/(1.65 if deg[B]==1 else 1)+.9*(ang(x,d)+ang(y,-d))
    return {'a':int(A),'b':int(B),'points':p.tolist(),'length':round(length,3),'radius':round(rad,2),'score':round(score,2)}
 return None
allC=[]
for k,A in enumerate(dead):
 ds,idx=tree.query(xy[A],k=min(65,n))
 for B,L in zip(idx,ds):
  if deg[B]==1 and B<A:continue
  if L>5500:break
  q=candidate(A,B)
  if q:allC.append(q)
 if k%20==0:print('planned',k,len(allC),file=sys.stderr,flush=True)
# Prefer endpoints with few viable alternatives. Recompute planned road
# clearance during selection; no overlapping new paths except shared nodes.
allC.sort(key=lambda c:c['score']);picked=[];avail=set(map(int,dead));degrees=deg.copy();used=[]
def overlaps(q):
 p=np.array(q['points']);A=q['a'];B=q['b']
 for z in used:
  shared=set((A,B))&set((z['a'],z['b']))
  d=z['tree'].query(p,k=1)[0]
  allow=np.zeros(len(p),bool)
  for K in shared:allow|=np.linalg.norm(p-xy[K],axis=1)<30
  if np.any((d<14.5)&~allow):return True
 return False
def active(q):
 A=q['a'];B=q['b'];return (A in avail or B in avail) and (A in avail or degrees[A]<4) and (B in avail or degrees[B]<4)
while True:
 options=[q for q in allC if active(q) and (q['a'] not in avail or q['b'] not in avail or q['score']<5000)]
 if not options:break
 count={A:0 for A in avail}
 for q in options:
  for A in [q['a'],q['b']]:
   if A in avail:count[A]+=1
 options.sort(key=lambda q:q['score']+min(count.get(q['a'],99),count.get(q['b'],99))*15-(300 if q['a'] in avail and q['b'] in avail else 0))
 chosen=None
 for q in options:
  if overlaps(q):continue
  # New departure headings must also separate from previously selected arms.
  A,B=q['a'],q['b'];p=np.array(q['points']);ok=True
  for z in used:
   for K,t in [(A,unit(p[min(2,len(p)-1)]-p[0])),(B,unit(p[-3]-p[-1]))]:
    if K==z['a'] and ang(t,z['ha'])<30 or K==z['b'] and ang(t,z['hb'])<30:ok=False
  if ok:chosen=q;break
 if not chosen:break
 a,b=chosen['a'],chosen['b'];p=np.array(chosen['points'])
 picked.append(chosen);used.append({**chosen,'tree':cKDTree(p),'ha':unit(p[2]-p[0]),'hb':unit(p[-3]-p[-1])});degrees[a]+=1;degrees[b]+=1;avail.discard(a);avail.discard(b)
 allC.remove(chosen)
print(json.dumps({'added':len(picked),'resolved':len(dead)-len(avail),'remaining':sorted(avail),'km':sum(c['length'] for c in picked)/1000,'minimumRadius':min(c['radius'] for c in picked)},indent=2))
Path(sys.argv[2]).write_text(json.dumps({'connectors':picked,'remaining':sorted(avail),'degrees':degrees.tolist()},separators=(',',':')))
