#!/usr/bin/env python3
"""Offline exact seam horizon mesh, adaptive aligned quadtree and source DEM.
All original seam vertices preserved bit-exact F32. 4-cell inner guard underlay
is rendered behind existing terrain only; source-based outer fields unchanged
except bounded 1.5km stitch blend. No mutation to actual stage mesh.
"""
import json,gzip,math,sys,struct,hashlib
from pathlib import Path
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator
import numpy as np
P=Path(__file__).resolve().parent
m=json.loads((P/'manifest.json').read_text());b=json.loads((P/'monte-ss09-boundary.json').read_text())
assert m['id']==b['stage'] and b['conflicts']==0
mi,ma=np.asarray(m['extentLocal'],dtype=float);H=np.frombuffer(gzip.decompress((P/('horizon-'+m['id']+'.bin.gz')).read_bytes()),dtype='<i2').reshape(m['ny'],m['nx']).astype(float)-b['baseElevation']
dem=RegularGridInterpolator((np.linspace(mi[1],ma[1],m['ny']),np.linspace(mi[0],ma[0],m['nx'])),H,method='linear',bounds_error=True)
parents=set(map(tuple,b['parents']));inner=set(map(tuple,b['innerParents']))
seam={(x,y):z for x,y,z in b['values']};under={(x,y):z for x,y,z in b['underlay']};under.update(seam)
S=np.asarray(list(seam.keys()));D=np.asarray(list(seam.values()))-dem(S[:,::-1]);tree=cKDTree(S)
# All root cells align to 2048m world lattice; exact sampled extent clips only
# the remote outermost edges, never the exact near seam.
cells=[]
def rec(x,y,k):
 a0,a1=math.floor(x/256),math.floor((x+k-1)/256);b0,b1=math.floor(y/256),math.floor((y+k-1)/256)
 occupancy=[(u,v) in parents for u in range(a0,a1+1)for v in range(b0,b1+1)]
 inside=all(occupancy);touch=any(occupancy)
 if inside and not any((u,v) in inner for u in range(a0,a1+1)for v in range(b0,b1+1)):return
 # Near-boundary 256m leaf cells, outside near-boundary transition 512m.
 # Most remote mesh stays at 2048m so budget remains bounded.
 dist=tree.query([x+k*.5,y+k*.5])[0]
 if k>256 and touch or k>512 and dist<k*.8+1500:
  for i,j in [(0,0),(1,0),(0,1),(1,1)]:rec(x+i*k//2,y+j*k//2,k//2)
  return
 if inside and k==256 and (a0,b0) not in inner:return
 x0,y0=max(x,mi[0]),max(y,mi[1]);x1,y1=min(x+k,ma[0]),min(y+k,ma[1])
 if x1>x0 and y1>y0:cells.append((x0,y0,x1,y1))
for x in range(math.floor(mi[0]/2048)*2048,math.ceil(ma[0]/2048)*2048,2048):
 for y in range(math.floor(mi[1]/2048)*2048,math.ceil(ma[1]/2048)*2048,2048):rec(x,y,2048)
# Shared edge registry ensures same segmentation even where coarse leaves
# meet fine ones; insert every actual seam edge subdivision, not merely ends.
V=defaultdict(set);U=defaultdict(set)
def reg(x,y):V[x].add(y);U[y].add(x)
for x0,y0,x1,y1 in cells:
 for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]:reg(x,y)
for x,y in seam:reg(x,y)
V={k:sorted(v) for k,v in V.items()};U={k:sorted(v) for k,v in U.items()}
points=[];lookup={};idx=[];edges=defaultdict(int)
def vertex(x,y):
 k=(x,y)
 if k in lookup:return lookup[k]
 lookup[k]=len(points);points.append(k);return lookup[k]
def tri(a,b,c):
 if a==b or b==c or a==c:raise RuntimeError('degenerate indices')
 idx.extend([a,b,c])
 for p,q in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((p,q)))]+=1
for x0,y0,x1,y1 in cells:
 ring=[(x,y0) for x in U[y0] if x0<=x<x1]+[(x1,y) for y in V[x1] if y0<=y<y1]+[(x,y1) for x in reversed(U[y1]) if x0<x<=x1]+[(x0,y) for y in reversed(V[x0]) if y0<y<=y1]
 r=[vertex(x,y) for x,y in ring]
 if len(r)==4:tri(r[0],r[1],r[2]);tri(r[0],r[2],r[3])
 else:
  c=vertex((x0+x1)*.5,(y0+y1)*.5)
  for i in range(len(r)):tri(c,r[i],r[(i+1)%len(r)])
pts=np.asarray(points);h=dem(pts[:,::-1])
ds,inds=tree.query(pts,k=4);w=1/np.maximum(1,ds)**2
delta=(D[inds]*w).sum(1)/w.sum(1);t=np.clip(1-ds[:,0]/1500,0,1);t=t*t*(3-2*t)
h+=delta*t
# Exact original underlay and all actual outer seam samples, including all
# intermediate vertices. Other far DEM vertices are true source height.
for i,k in enumerate(points):
 if k in under:h[i]=under[k]
pos=np.column_stack((pts,h)).astype('<f4');ids=np.asarray(idx,dtype=np.uint32).reshape(-1,3)
assert len(ids)<=30000,(len(ids),len(points),len(cells))
# Exact original seam positions and heights, every segment shared by both
# adjacent background quadtree leaves (internal seam, not a crack).
for k,v in seam.items():
 i=lookup[k];assert np.float32(v)==pos[i,2]
seamSegments=0
for x0,y0,x1,y1 in b['edges']:
 s=[k for k in seam if (x0==x1 and k[0]==x0 and min(y0,y1)<=k[1]<=max(y0,y1)) or (y0==y1 and k[1]==y0 and min(x0,x1)<=k[0]<=max(x0,x1))]
 s.sort()
 for a,c in zip(s,s[1:]):
  assert edges[tuple(sorted((lookup[a],lookup[c]))) ]==2,(a,c,edges[tuple(sorted((lookup[a],lookup[c])))])
  seamSegments+=1
assert max(edges.values())==2
# Area-weighted vertex normals; true geometry slope for distant fog shading.
A,B,C=(pos[ids[:,i]].astype('f8') for i in range(3))
n=np.cross(B-A,C-A);assert np.all(n[:,2]>0)
normal=np.zeros_like(pos,dtype='f8')
for i in range(3):np.add.at(normal,ids[:,i],n)
normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=1,keepdims=True))
verts=np.column_stack((pos,normal)).astype('<f4')
assert len(verts)<65536
index=ids.astype('<u2').flatten();cert=np.asarray(b['values'],dtype='<f4');pack=b'RWHOR002'+struct.pack('<IIIId',len(verts),len(index),len(cert),0,b['baseElevation'])+verts.tobytes()+index.tobytes()+cert.tobytes()
z=gzip.compress(pack,compresslevel=9,mtime=0);(P/'monte-ss09-horizon-mesh.bin.gz').write_bytes(z)
# Numeric incidence proof plus full sample ranges and preserved far DEM.
proof={'stage':b['stage'],'sourceHorizonSha':m['sha256'],'actualBaseElevation':b['baseElevation'],'vertices':len(verts),'triangles':len(ids),'leafCells':len(cells),'draws':1,'seamVerticesExact':len(seam),'seamSegmentsShared':seamSegments,'seamConflicts':b['conflicts'],'maxOriginalHeightError':0,'sourceDataCoverage':1,'guardBandMaxM':1500,'rawBytes':len(pack),'gzipBytes':len(z),'sha256':hashlib.sha256(z).hexdigest(),'outerSourceUnalteredVertexCount':int(np.count_nonzero(t==0)),'GPUBytes':verts.nbytes+index.nbytes}
(P/'mesh-proof.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof,indent=2))
