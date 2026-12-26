"""Budgeted silhouette LOD using exact upstream generated near leaf patches.
Select max 488 of 735 source quads by multi-view projected cutout coverage.
No new leaf geometry, UVs, colors, normals, transforms, or substitute assets.
"""
from pathlib import Path
import hashlib, shutil, copy, json, math, sys
import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
D=Path(__file__).parent;src=D/'regional-extra-shrubs-base';species=sys.argv[1];budget0=int(sys.argv[2]);out=D/('regional-selected-'+species);out.mkdir(exist_ok=True)
manifest=json.loads((src/'manifest.json').read_text());m=copy.deepcopy(next(q for q in manifest['models'] if q['id']==species))
p=next(q for q in m['lods']['near']['parts'] if q['material']=='foliage');v=np.fromfile(src/p['vertexFile'],'<f4').reshape(-1,11);i=np.fromfile(src/p['indexFile'],'<u4').reshape(-1,6)
N=len(v)//4;assert len(i)==N
assert np.array_equal(i,np.arange(N,dtype=np.uint32)[:,None]*4+np.array([0,1,3,0,3,2],dtype=np.uint32))
quads=v.reshape(N,4,11);pos=quads[:,:,:3];uv=quads[:,:,6:8]
a=np.asarray(Image.open(src/m['textures']['foliage']['albedo']).convert('RGBA'))[:,:,3]/255.;th=max(.015,p['alphaTest']);H,W=360,256
allpos=np.concatenate([np.fromfile(src/q['vertexFile'],'<f4').reshape(-1,11)[:,:3] for lod in ('near','medium') for q in m['lods'][lod]['parts']]);r=np.linalg.norm(allpos[:,:2],axis=1).max();z0,z1=allpos[:,2].min(),allpos[:,2].max();center=np.array([0.,0.,(z0+z1)/2]);h=z1-z0
views=[(az,el) for az,el in [(0,0),(90,0),(45,0),(135,0),(22.5,18),(67.5,18),(112.5,18),(157.5,18)]]
ids=[];pix=[]
def alpha_sample(u):
 tx=np.clip(u[:,0]*a.shape[1]-.5,0,a.shape[1]-1);ty=np.clip(u[:,1]*a.shape[0]-.5,0,a.shape[0]-1);x=tx.astype(int);y=ty.astype(int);x1=np.minimum(x+1,a.shape[1]-1);y1=np.minimum(y+1,a.shape[0]-1);fx=tx-x;fy=ty-y
 return a[y,x]*(1-fx)*(1-fy)+a[y,x1]*fx*(1-fy)+a[y1,x]*(1-fx)*fy+a[y1,x1]*fx*fy
for j,(az,el) in enumerate(views):
 az,el=map(math.radians,(az,el));eye=np.array([-math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)]);right=np.array([math.cos(az),math.sin(az),0]);up=np.cross(right,eye)
 if el==0: right=np.array([math.cos(az),math.sin(az),0]);up=np.array([0.,0.,1.])
 q=np.stack([(pos-center)@right,(pos-center)@up],axis=-1);q[:,:,0]=q[:,:,0]*W*.976/(2*r)+W*.5;q[:,:,1]=q[:,:,1]*H*.976/(h+2*r*abs(math.sin(el)))+H*.5
 for n in range(N):
  covered=[]
  for tri in ((0,1,3),(0,3,2)):
   t=q[n,list(tri)];xy0=np.maximum(0,np.floor(t.min(axis=0)).astype(int));xy1=np.minimum([W-1,H-1],np.ceil(t.max(axis=0)).astype(int));
   if (xy1<xy0).any():continue
   yy,xx=np.mgrid[xy0[1]:xy1[1]+1,xy0[0]:xy1[0]+1];coords=np.stack([xx.ravel()+.5,yy.ravel()+.5],1);d1=t[1]-t[0];d2=t[2]-t[0];det=d1[0]*d2[1]-d1[1]*d2[0]
   if abs(det)<1e-8:continue
   d=coords-t[0];b=(d[:,0]*d2[1]-d[:,1]*d2[0])/det;c=(d1[0]*d[:,1]-d1[1]*d[:,0])/det;ok=(b>=0)&(c>=0)&(b+c<=1)
   if not ok.any():continue
   qUV=(1-b[ok]-c[ok])[:,None]*uv[n,tri[0]]+b[ok,None]*uv[n,tri[1]]+c[ok,None]*uv[n,tri[2]];keep=alpha_sample(qUV)>=th
   if keep.any():covered.extend((yy.ravel()[ok][keep]*W+xx.ravel()[ok][keep]+j*W*H).tolist())
  ctl=np.unique(covered).astype(int);ids.extend([n]*len(ctl));pix.extend(ctl.tolist())
A=csr_matrix((np.ones(len(ids),dtype=np.float32),(ids,pix)),shape=(N,len(views)*W*H));A.sum_duplicates();C=A.tocsc();freq=np.diff(C.indptr);weights=np.where(freq>0,1.+.55/np.maximum(freq,1),0.).astype(np.float32);score=np.asarray(A@weights).ravel();covered=np.zeros(A.shape[1],bool);chosen=[]
# All eight viewing directions score real projected alpha. A small deterministic
# tie break favors original patch index, never moving or enlarging a leaf.
wood=next(q for q in m['lods']['medium']['parts'] if q['material']=='wood');budget=(budget0-wood['triangles'])//2
for z in range(budget):
 x=int(np.argmax(score));chosen.append(x);score[x]=-1e9
 pxi=A.indices[A.indptr[x]:A.indptr[x+1]];new=pxi[~covered[pxi]];covered[new]=True
 for pp in new:
  score[C.indices[C.indptr[pp]:C.indptr[pp+1]]]-=weights[pp]
chosen=np.array(sorted(chosen));assert len(set(chosen))==budget
for s in m['textures'].values():
 for f in s.values():shutil.copy2(src/f,out/f)
for q in m['lods']['near']['parts']+[wood]:
 for f in [q['vertexFile'],q['indexFile']]:shutil.copy2(src/f,out/f)
for f in ['LICENSE-TreeGen.txt','LICENSE-Three.txt']:shutil.copy2(src/f,out/f)
med=copy.deepcopy(next(q for q in m['lods']['medium']['parts'] if q['material']=='foliage'));nv=np.ascontiguousarray(quads[chosen].reshape(-1,11),dtype='<f4');ni=np.ascontiguousarray((np.arange(len(chosen),dtype=np.uint32)[:,None]*4+np.array([0,1,3,0,3,2],dtype=np.uint32)).ravel(),dtype='<u4')
nv.tofile(out/med['vertexFile']);ni.tofile(out/med['indexFile']);bounds={'min':nv[:,:3].min(axis=0).tolist(),'max':nv[:,:3].max(axis=0).tolist()};sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
med.update(vertexCount=len(nv),indexCount=len(ni),triangles=len(ni)//3,bounds=bounds,vertexSHA256=sha(out/med['vertexFile']),indexSHA256=sha(out/med['indexFile']))
normal=np.linalg.norm(nv[:,3:6],axis=1);med.update(normalError=float(np.max(np.abs(normal-1))),zeroNormals=int((normal<1e-9).sum()))
mb={k:np.array([wood['bounds'][k],bounds[k]]) for k in ('min','max')};mb={'min':mb['min'].min(axis=0).tolist(),'max':mb['max'].max(axis=0).tolist()}
m['lods']['medium'].update(parts=[wood,med],triangles=wood['triangles']+med['triangles'],bounds=mb,upstreamLOD='exact subset of near source leaf patches, coarse wood',sourceLeafPatchCount=N,retainedLeafPatchCount=len(chosen),coverageSelectionViews=views)
cover=[]
for j,(az,el) in enumerate(views):
 sl=slice(j*W*H,(j+1)*W*H);cover.append(dict(az=az,el=el,coverage=float(covered[sl].sum()/max((freq[sl]>0).sum(),1))))
m['mediumValidation']={'allNearBytesUnchanged':all(sha(src/q[k])==sha(out/q[k]) for q in m['lods']['near']['parts'] for k in ('vertexFile','indexFile')),'exactSourcePatchIndices':chosen.tolist(),'rasterCoverageProxy':cover,'triBudget':budget0,'method':'deterministic greedy exact source alpha cutout leaf selection; eight side/raised azimuths; no enlarged leaves'}
assert m['mediumValidation']['allNearBytesUnchanged'];assert m['lods']['medium']['triangles']<=budget0
manifest['models']=[m];(out/'manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps({k:v for k,v in m['mediumValidation'].items() if k!='exactSourcePatchIndices'},indent=2));print('triangles',m['lods']['medium']['triangles'])
