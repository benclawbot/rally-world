"""Exact native V141 vs scoped V142 geometry / road cover verification."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
base=Path(__file__).resolve().parent.parent/'proof';stage=sys.argv[1];suffix=sys.argv[2] if len(sys.argv)>2 else 'after'
old=base/f'{stage}-before';new=base/f'{stage}-{suffix}'
a=json.load(open(str(old)+'.json'));b=json.load(open(str(new)+'.json'))
assert (a['d'],a['eye'],a['width'],a['height'],a['stage'])==(b['d'],b['eye'],b['width'],b['height'],b['stage'])
def data(t):
 c=t['commands'];V=next(x[2] for x in c if x[0]=='bufferData' and x[1]==34962 and isinstance(x[2],dict) and x[2]['n']>1000000)
 I=next(x[2] for x in c if x[0]=='bufferData' and x[1]==34963 and isinstance(x[2],dict) and x[2]['n']>1000000)
 assert V['b']==0 and V['n']==I['b']
 return V,I
V,I=data(a);assert (V,I)==data(b)
M=[np.memmap(str(p)+'.bin',mode='r',dtype='<f4',offset=V['b'],shape=(V['n']//48,12)) for p in [old,new]]
K=[np.memmap(str(p)+'.bin',mode='r',dtype='<u4',offset=I['b'],shape=(I['n']//4,)) for p in [old,new]]
assert np.array_equal(K[0],K[1]);assert np.array_equal(M[0][:,:2],M[1][:,:2]);assert np.array_equal(M[0][:,11],M[1][:,11])
r=json.load(open(str(base/f'{stage}-preview-mesh.json')));end=r['ribbonVertices']
shoulder=(M[0][:,11]==2)&(np.arange(len(M[0]))<end)
assert np.array_equal(M[0][~shoulder],M[1][~shoulder]);assert (M[1][:,2]<=M[0][:,2]).all()
D0=M[0][shoulder];D1=M[1][shoulder]
edges=D0[:,6]==0;assert np.array_equal(D0[edges,2],D1[edges,2])
maxZ=float(np.max(D0[:,2]-D1[:,2]));assert maxZ<=.8501
assert np.isfinite(M[1]).all()
assert not np.any((D1[:,5]<0)&(D0[:,5]>=0))
key=np.ascontiguousarray(D0[:,[0,1,2,6,7]]);_,inverse=np.unique(key.view('V20').ravel(),return_inverse=True)
lo=np.full(inverse.max()+1,np.inf);hi=np.full_like(lo,-np.inf);np.minimum.at(lo,inverse,D1[:,2]);np.maximum.at(hi,inverse,D1[:,2]);assert np.max(hi-lo)==0
# Find actual main scene (last terrain+road VP). Only use indices actually
# submitted by these programs in the locked visible frame.
c=a['commands'];l7=max(i for i,q in enumerate(c) if q[0]=='uniformMatrix4fv' and q[1] and q[1].get('loc')==7 and q[1].get('s')=='vp');l1=max(i for i,q in enumerate(c) if q[0]=='uniformMatrix4fv' and q[1] and q[1].get('loc')==1 and q[1].get('s')=='vp')
assert l1>l7
endDraw=next(i for i in range(l1+1,len(c)) if c[i][0]=='useProgram' and c[i][1]['i'] not in (1,7))
draws=[q for q in c[l7:endDraw] if q[0]=='drawElements'];idx=np.concatenate([K[0][q[4]//4:q[4]//4+q[2]] for q in draws]).reshape(-1,3)
A=M[0][idx];eye=np.array(a['eye'][:3]);vp=np.array(c[l1][-1]).reshape(4,4).T
sel=(np.linalg.norm(A[:,:,:3]-eye,axis=-1).min(1)<115)&np.isin(A[:,0,11].round(),[1,2]);idx=idx[sel]
def draw(verts):
 a=verts[idx].astype(float);p=a[:,:,:3];v0=p[:,0];e1=p[:,1]-v0;e2=p[:,2]-v0;T=eye-v0;Q=np.cross(T,e1)
 W=b['width'];H=b['height'];px,py=np.meshgrid(np.arange(W),np.arange(H));xy=np.stack([2*(px+.5)/W-1,1-2*(py+.5)/H,np.ones_like(px),np.ones_like(px)],-1).reshape(-1,4)
 q=xy@np.linalg.inv(vp).T;q=q[:,:3]/q[:,3:];d=q-eye;d/=np.linalg.norm(d,axis=-1)[:,None];tags=[]
 for start in range(0,len(d),256):
  D=d[start:start+256];det=D@np.cross(e2,e1).T;good=np.abs(det)>1e-9;safe=np.where(good,det,1)
  u=(D@np.cross(e2,T).T)/safe;v=(D@Q.T)/safe;dist=np.sum(e2*Q,axis=-1)[None,:]/safe
  valid=good&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.+1e-7)&(dist>.01)
  near=np.where(valid,dist,np.inf);ix=near.argmin(1);value=near[np.arange(len(ix)),ix]
  tags.extend(np.where(np.isfinite(value),a[ix,0,11].round(),0).astype(np.uint8))
 return np.array(tags).reshape(H,W)
z0,z1=map(draw,M);road0=z0==1;road1=z1==1;lost=road0&~road1;gained=road1&~road0
assert lost.sum()==0,(stage,int(lost.sum()))
a0=np.array(Image.open(str(old)+'-normal-scene.png').convert('RGB'));a1=np.array(Image.open(str(new)+'-normal-scene.png').convert('RGB'))
mask=a1.copy();mask[gained]=[0,255,0];Image.fromarray(mask).save(str(new)+'-road-mask.png')
result={'stage':stage,'station':a['d'],'allVertices':len(M[0]),'indices':len(K[0]),'shoulderVertices':len(D0),'affectedVertices':int(np.any(D0!=D1,axis=1).sum()),'negativeNormalsBefore':int(np.sum(D0[:,5]<0)),'negativeNormalsAfter':int(np.sum(D1[:,5]<0)),'allNonShoulderFloatsExact':True,'allXYAndTagsExact':True,'allIndicesExact':True,'allHeightsNonIncreasing':True,'roadEdgeAnchors':int(edges.sum()),'duplicates':int(len(inverse)-len(lo)),'maxGap':float(np.max(hi-lo)),'maxDeltaZ':maxZ,'actualNearDrawnTriangles':len(idx),'roadPixelsBefore':int(road0.sum()),'roadPixelsAfter':int(road1.sum()),'roadPixelsLost':int(lost.sum()),'roadPixelsGained':int(gained.sum()),'renderedPixelsChanged5':int(np.sum(np.max(abs(a0.astype(float)-a1.astype(float)),2)>5)),'oldCommands':len(a['commands']),'newCommands':len(b['commands'])}
assert result['oldCommands']==result['newCommands']
(base/f'{stage}-{suffix}-geometry.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
