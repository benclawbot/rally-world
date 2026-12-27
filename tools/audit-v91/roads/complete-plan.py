"""Complete six remaining road connections using existing junctions or safe
new splits on actual original road vertices (no race-road splits)."""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
# Load only first-pass helpers/geometry; no duplicate first-pass generation.
exec(Path(__file__).with_name('plan-connectors.py').read_text().split('allC=[]')[0])
initial=json.load(open(sys.argv[2]));picked=initial['connectors'];avail=set(initial['remaining']);degrees=np.array(initial['degrees']);splits=[]
used=[]
for q in picked:
 a,b=q['a'],q['b'];p=np.array(q['points']);ha=unit(p[2]-p[0]);hb=unit(p[-3]-p[-1])
 arm[a].append(ha);arm[b].append(hb)
 neigh[a].append(b);neigh[b].append(a)
 used.append({**q,'tree':cKDTree(p),'ha':ha,'hb':hb})
def overlaps(q):
 p=np.array(q['points']);A=q['a'];B=q['b']
 for z in used:
  shared=set((A,B))&set((z['a'],z['b']))
  d=z['tree'].query(p,k=1)[0];allow=np.zeros(len(p),bool)
  for K in shared:allow|=np.linalg.norm(p-xy[K],axis=1)<30
  if np.any((d<14.5)&~allow):return True
 return False
def dirs(A,d):
 base=math.atan2(d[1],d[0]);ans=[]
 for off in [0,15,-15,28,-28,43,-43,60,-60,78,-78,100,-100,130,-130]:
  v=np.array([math.cos(base+math.radians(off)),math.sin(base+math.radians(off))])
  clear=min(ang(v,o) for o in arm[A])
  if clear>=42:ans.append((abs(off)-.07*clear,v))
 return [v for _,v in sorted(ans,key=lambda p:p[0])[:5]]
def stronger(A,B):
 d=xy[B]-xy[A];L=np.linalg.norm(d)
 if A==B or B in neigh[A] or L<45 or L>8000 or degrees[B]>=5:return None
 u=dirs(A,d);v=dirs(B,-d)
 for a in u:
  for b in v:
   for k in [.24,.35,.15,.46]:
    for off in [0,.16,-.16,.33,-.33,.50,-.50]:
     p=sampleBezier(xy[A],xy[B],a,b,k,k,off)
     if not legal(p,A,B):continue
     q={'a':int(A),'b':int(B),'points':p.tolist()}
     if overlaps(q):continue
     length,r=metrics(p);q.update(length=round(length,3),radius=round(r,2),score=round(length/(1.65 if B in avail else 1),2));return q
 return None
def add(q):
 a,b=q['a'],q['b'];p=np.array(q['points']);ha=unit(p[2]-p[0]);hb=unit(p[-3]-p[-1])
 picked.append(q);used.append({**q,'tree':cKDTree(p),'ha':ha,'hb':hb})
 arm[a].append(ha);arm[b].append(hb);neigh[a].append(b);neigh[b].append(a)
 degrees[a]+=1;degrees[b]+=1;avail.discard(a);avail.discard(b)
 print("added",a,b,q['length'],"remaining",sorted(avail),file=sys.stderr,flush=True)
# Try a direct connection permitting a genuine rounded corner at the node.
for A in sorted(avail.copy()):
 if A not in avail:continue
 dd=np.linalg.norm(xy-xy[A],axis=1);idx=np.argsort(dd);best=None
 for B in idx[1:35]:
  if dd[B]>6400:break
  q=stronger(A,int(B))
  if q and (not best or q['score']<best['score']):best=q
  if best and dd[B]>best['length']*1.35:break
 if best:add(best)
# Remaining leaf attached to a proper, actual T-junction inserted at an
# existing road vertex. Protected race roads/stations never split here.
protected={346,81,508,103,494,237,290,84,310}
for A in sorted(avail.copy()):
 if A not in avail:continue
 p=xy[A];cand=[]
 for e in edges:
  if e['id'] in protected:continue
  pp=np.array(e['points']);L=e['length'];inds=np.arange(3,len(pp)-3,7)
  for j in inds:
   if not (65<pp[j,3]<L-65):continue
   dd=np.linalg.norm(pp[j,:2]-p)
   if dd>5000 or dd<75:continue
   if any(z['edge']==e['id'] and abs(z['station']-pp[j,3])<80 for z in splits):continue
   if any(z['tree'].query(pp[j,:2],k=1)[0]<38 for z in used):continue
   cand.append((dd,e,j))
 cand.sort(key=lambda x:x[0]);best=None;B=len(nodes)
 print("virtual targets",A,len(cand),file=sys.stderr,flush=True)
 for distance,e,j in cand[:55]:
  pp=np.array(e['points']);pos=pp[j,:2];h=unit(pp[j+1,:2]-pp[j-1,:2])
  # Temporary node models both old-road directions at this exact vertex.
  o={'id':B,'x':float(pos[0]),'z':float(pos[1]),'y':float(pp[j,2]),'links':[e['id']]}
  oldxy=xy;olddegree=degrees;olddeg=deg
  xy=np.concatenate((xy,pos[None,:]));degrees=np.append(degrees,2);deg=np.append(deg,2);nodes.append(o);arm.append([h,-h]);neigh.append([])
  q=stronger(A,B)
  xy=oldxy;degrees=olddegree;deg=olddeg;nodes.pop();arm.pop();neigh.pop()
  if q and (not best or q['score']<best[0]['score']):best=(q,e,j,o,h)
  if best and distance>best[0]['length']*1.3:break
 if best:
  q,e,j,o,h=best;xy=np.concatenate((xy,np.array([[o['x'],o['z']]])));degrees=np.append(degrees,2);deg=np.append(deg,2);nodes.append(o);arm.append([h,-h]);neigh.append([])
  splits.append({'node':B,'edge':e['id'],'vertex':int(j),'station':e['points'][j][3],'x':o['x'],'z':o['z'],'y':o['y']})
  add(q)
print(json.dumps({'added':len(picked),'resolved':138-len(avail),'remaining':sorted(avail),'km':sum(c['length'] for c in picked)/1000,'minimumRadius':min(c['radius'] for c in picked),'splits':splits},indent=2))
Path(sys.argv[3]).write_text(json.dumps({'connectors':picked,'remaining':sorted(avail),'degrees':degrees.tolist(),'splits':splits},separators=(',',':')))
