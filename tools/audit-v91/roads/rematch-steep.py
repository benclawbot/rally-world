"""Replace five stubborn steep connections with short real T-junction links
or nearby node rematches. Existing trial road IDs/geometry protected."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
# Import common terrain and geometry functions from reroute planner.
exec(Path(__file__).with_name('reroute-terrain.py').read_text().split('# Rework highest')[0])
protected={346,81,508,103,494,237,290,84,310}
N0=len(w['nodes']);nextId=len(nodes);splits=plan['splits'][:]
# Build candidate existing-edge vertices; sampling spacing near 50m.
targets=[]
for e in edges:
 if e['id'] in protected and e['id']!=290:continue
 a=np.array(e['points']);j0=3
 for j in range(3,len(a)-3,7):
  p=a[j];station=p[3]
  if not (65<station<e['length']-65):continue
  if e['id']==290 and not (3290<station<e['length']-65):continue
  if any(s['edge']==e['id'] and abs(s['station']-station)<80 for s in splits):continue
  targets.append((e,j,p))
txy=np.array([v[2][:2] for v in targets]);ttree=cKDTree(txy)
def angle(a,b):return math.degrees(math.acos(np.clip(np.dot(unit(a),unit(b)),-1,1)))
def nodeArms(n):
 p=np.array([nodes[n]['x'],nodes[n]['z']]);out=[]
 for id in nodes[n]['links']:
  e=edges[id];a=np.array(e['points'])[:,:2]
  if n==e['a']:v=a[min(4,len(a)-1)]-p
  elif n==e['b']:v=a[max(0,len(a)-5)]-p
  else:
   j=np.argmin(np.sum((a-p)**2,axis=1));v=a[min(len(a)-1,j+1)]-p;z=a[max(0,j-1)]-p;out.extend([unit(v),unit(z)]);continue
  out.append(unit(v))
 for q in P:
  if q['a']==n:out.append(unit(np.array(q['points'][min(3,len(q['points'])-1)][:2])-p))
  if q['b']==n:out.append(unit(np.array(q['points'][-4][:2])-p))
 return out
def dirs(arms,want):
 h=math.atan2(want[1],want[0]);out=[]
 for off in [0,20,-20,37,-37,55,-55,75,-75,100,-100,130,-130]:
  v=np.array([math.cos(h+math.radians(off)),math.sin(h+math.radians(off))])
  clear=min(angle(v,a) for a in arms)
  if clear>=44:out.append((abs(off)-.07*clear,v))
 return [v for k,v in sorted(out,key=lambda a:a[0])[:3]]
def candidate(A,B,armA,armB,Y0,Y1,others):
 va=np.array([nodes[A]['x'],nodes[A]['z']]);vb=np.array([nodes[B]['x'],nodes[B]['z']]);d=vb-va;L=np.linalg.norm(d)
 if L<80:return None
 u=dirs(armA,d);v=dirs(armB,-d)
 best=None
 for a in u:
  for b in v:
   for handle in [.24,.38,.16]:
    for off in [0,.16,-.16,.33,-.33]:
     n=max(24,int(L*1.35/6));t=np.linspace(0,1,n);q=1-t;ca=va+a*L*handle;cb=vb+b*L*handle
     p=q[:,None]**3*va+3*q[:,None]**2*t[:,None]*ca+3*q[:,None]*t[:,None]**2*cb+t[:,None]**3*vb
     if off:
      r=unit(d);p+=np.array([-r[1],r[0]])[None,:]*(np.sin(np.pi*t)**2*off*L)[:,None]
     r={'a':A,'b':B,'aY':Y0,'bY':Y1}
     if not validate(p,r,-1,others):continue
     Y=gradeCost(p,r);l=length(p);score=Y[0]+Y[1]*.70+l/1100
     if best is None or score<best[0]:best=(score,Y,p)
     if Y[0]<7 and l<L*1.25:return best
 return best
def connect(A):
 va=np.array([nodes[A]['x'],nodes[A]['z']]);Y0=nodes[A]['y'];armA=nodeArms(A);neighbors=set()
 for eid in nodes[A]['links']:
  e=edges[eid];neighbors.update([e['a'],e['b']])
 others=[(j,r,cKDTree(np.array(r['points'])[:,:2])) for j,r in enumerate(P)]
 # Potential actual nearby junction nodes and virgin T-junction locations.
 choices=[]
 xy=np.array([[v['x'],v['z']] for v in nodes]);dd=np.linalg.norm(xy-va,axis=1)
 for B in np.argsort(dd)[1:25]:
  if B in neighbors or len(nodeArms(B))>=4 or dd[B]<80:continue
  choices.append((dd[B],int(B),None))
 dist,idx=ttree.query(va,k=min(190,len(targets)))
 for d,j in zip(dist,idx):
  e,k,p=targets[j]
  if d<80 or d>4100:continue
  if any(s['edge']==e['id'] and abs(s['station']-p[3])<80 for s in splits):continue
  if any(tt.query(p[:2],k=1)[0]<40 for _,_,tt in others):continue
  if e['id'] in nodes[A]['links'] and min(p[3],e['length']-p[3])<160 and not(e['id']==290 and A==168 and p[3]>3290):continue
  choices.append((d,-1,(e,k,p)))
 choices.sort(key=lambda t:t[0]);best=None
 seen=[]
 for d,B,info in choices:
  if d>5000:break
  if info:
   e,k,p=info;point=p[:2]
   if any(np.linalg.norm(point-t)<90 for t in seen):continue
   seen.append(point);h=unit(np.array(e['points'][k+1][:2])-np.array(e['points'][k-1][:2]));B=len(nodes)
   nd={'id':B,'x':float(p[0]),'z':float(p[1]),'y':float(p[2]),'links':[e['id']]}
   nodes.append(nd);armB=[h,-h];Y1=float(p[2])
  else:nd=None;armB=nodeArms(B);Y1=nodes[B]['y']
  c=candidate(A,B,armA,armB,Y0,Y1,others)
  if nd:nodes.pop()
  if c and (best is None or c[0]<best[0]):best=(c[0],c[1],c[2],B,info,nd)
  if best and best[1][0]<13 and len(seen)>5 and d>length(best[2])*.8:break
  if len(seen)>32:break
 if not best:return None
 _,Y,p,B,info,nd=best
 if nd:
  e,k,v=info;assert B==len(nodes);nodes.append(nd)
  splits.append({'node':B,'edge':e['id'],'vertex':int(k),'station':float(v[3]),'x':nd['x'],'z':nd['z'],'y':nd['y']})
 q={'a':A,'b':B,'points':p.tolist(),'length':round(length(p),3),'radius':round(maxradius(p),2),'score':round(best[0],2),'estimate':Y,'aY':Y0,'bY':nodes[B]['y'],'newCutM':Y[0]}
 return q
bad=[q for q in P if q.get('estimate',[q['newCutM']])[0]>27]
for q in sorted(bad,key=lambda r:r.get('estimate',[r['newCutM']])[0],reverse=True):
 before=P[:];sp=splits[:];n0=len(nodes);P=[r for r in P if r is not q]
 req=[A for A in [q['a'],q['b']] if A<N0 and len(nodes[A]['links'])==1 and not any(A in (r['a'],r['b']) for r in P)]
 added=[];ok=True
 for A in req:
  c=connect(A)
  if not c:ok=False;break
  added.append(c);P.append(c)
 old=q.get('estimate',[q['newCutM']])[0]
 if ok and (not added or max(r['estimate'][0] for r in added)<old*.86):
  print('REPLACED',q['a'],q['b'],old,'→',[(r['a'],r['b'],r['estimate'][0],r['length']) for r in added],file=sys.stderr,flush=True)
 else:
  P=before;splits=sp;nodes=nodes[:n0]
  print('KEPT',q['a'],q['b'],old,'candidate',[(r['a'],r['b'],r['estimate'][0]) for r in added],file=sys.stderr,flush=True)
 out={**plan,'connectors':[dict(r,points=np.array(r['points'])[:,:2].tolist()) for r in P],'splits':splits}
 Path(sys.argv[4]).write_text(json.dumps(out,separators=(',',':')))
print('done',len(P),len(splits),file=sys.stderr,flush=True)
