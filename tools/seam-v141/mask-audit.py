from pathlib import Path
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
B=Path(__file__).resolve().parents[2];old=B/'regional-material-v141/monte-final';new=B/'rally-v141-seam/proof/monte-integrated-final'
t=json.load(open(str(old)+'.json'));c=t['commands']
idx=np.memmap(str(old)+'.bin',mode='r',dtype='<u4',offset=29090112,shape=(3636264//4,))
v=np.memmap(str(old)+'.bin',mode='r',dtype='<f4',offset=0,shape=(29090112//48,12))
idx=np.concatenate([idx[q[4]//4:q[4]//4+q[2]] for q in c[2900:2930] if q[0]=='drawElements']).reshape(-1,3)
a=v[idx];eye=np.array(t['eye'][:3]);vp=np.array([q[-1] for q in c if q[0]=='uniformMatrix4fv' and q[1] and q[1].get('loc')==1 and q[1].get('s')=='vp'][-1]).reshape(4,4).T
sel=(np.linalg.norm(a[:,:,:3]-eye,axis=-1).min(1)<100)&np.isin(a[:,0,11].round(),[1,2]);idx=idx[sel]
def draw(prefix):
 verts=np.memmap(str(prefix)+'.bin',mode='r',dtype='<f4',offset=0,shape=(29090112//48,12));a=verts[idx].astype(float)
 p=a[:,:,:3];v0=p[:,0];e1=p[:,1]-v0;e2=p[:,2]-v0;T=eye-v0;Q=np.cross(T,e1)
 W=t['width'];H=t['height'];px,py=np.meshgrid(np.arange(W),np.arange(H));xy=np.stack([2*(px+.5)/W-1,1-2*(py+.5)/H,np.ones_like(px),np.ones_like(px)],-1).reshape(-1,4)
 q=xy@np.linalg.inv(vp).T;q=q[:,:3]/q[:,3:];d=q-eye;d/=np.linalg.norm(d,axis=-1)[:,None];tags=[];dists=[]
 # Only lower half and actual foreground; low memory ray batches.
 for start in range(0,len(d),256):
  D=d[start:start+256];# exploit dot/cross rearrangements rather than full matrix of 3-vectors
  det=D@np.cross(e2,e1).T
  good=np.abs(det)>1e-9;safe=np.where(good,det,1)
  u=(D@np.cross(e2,T).T)/safe;v=(D@Q.T)/safe
  dist=np.sum(e2*Q,axis=-1)[None,:]/safe
  valid=good&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.+1e-7)&(dist>.01)
  near=np.where(valid,dist,np.inf);i=near.argmin(1);value=near[np.arange(len(i)),i]
  tags.extend(np.where(np.isfinite(value),a[i,0,11].round(),0).astype(np.uint8));dists.extend(value)
 return np.array(tags).reshape(H,W),np.array(dists).reshape(H,W)
A,D0=draw(old);B1,D1=draw(new);oldroad=A==1;newroad=B1==1
lost=oldroad&~newroad;gained=newroad&~oldroad
print('near ray-picked geometry',np.count_nonzero(oldroad),np.count_nonzero(newroad),'lost',lost.sum(),'gained',gained.sum())
for mask,name in [(lost,'lost'),(gained,'gained')]:
 y,x=np.where(mask)
 if len(x):print(name,'extent',x.min(),x.max(),y.min(),y.max())
# Geometry test only: overlay losses/gains on matched actual screenshots for QA.
a=np.array(Image.open(str(old)+'-normal-scene.png').convert('RGB'));b=np.array(Image.open(str(new)+'-normal-scene.png').convert('RGB'))
show=b.copy();show[lost]=[255,0,0];show[gained]=[0,255,0]
Image.fromarray(show).save(str(new)+'-road-mask-check.png')
np.savez_compressed(str(new)+'-road-mask.npz',old=A,new=B1,lost=lost,gained=gained)
print('rendered diff',np.count_nonzero(np.max(abs(a.astype(float)-b.astype(float)),2)>5),'pixels over 5 RGB.')
