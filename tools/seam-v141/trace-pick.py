from pathlib import Path
import json,numpy as np
from PIL import Image
base=Path(__file__).resolve().parents[2];pre=base/'regional-material-v141/monte-final'
t=json.load(open(str(pre)+'.json'));commands=t['commands'];buf=Path(str(pre)+'.bin')
data=np.memmap(buf,mode='r',dtype='uint8')
verts=np.memmap(buf,mode='r',dtype='<f4',offset=0,shape=(29090112//48,12))
ind=np.memmap(buf,mode='r',dtype='<u4',offset=29090112,shape=(3636264//4,))
# Actual last world mesh draw (main view; loc=1 scene, loc=7 asphalt).
vp=np.array([q[-1] for q in commands if q[0]=='uniformMatrix4fv' and q[1] and q[1].get('loc')==1 and q[1].get('s')=='vp'][-1]).reshape(4,4).T
eye=np.array(t['eye'][:3]);inv=np.linalg.inv(vp)
indices=np.concatenate([ind[q[4]//4:q[4]//4+q[2]] for q in commands[2900:2930] if q[0]=='drawElements']).reshape(-1,3)
a=verts[indices];sel=(np.linalg.norm(a[:,:,:3]-eye,axis=-1).min(1)<100)&np.isin(a[:,0,11].round(),[1,2]);a=a[sel].astype(float);indices=indices[sel]
p=a[:,:,:3];v0=p[:,0];e1=p[:,1]-v0;e2=p[:,2]-v0;T=eye-v0
print('near actual triangles',len(a),'eye',eye,'vp',vp)
def hit(px,py):
 q=inv@np.array([2*(px+.5)/t['width']-1,1-2*(py+.5)/t['height'],1,1]);q=q[:3]/q[3];d=q-eye;d/=np.linalg.norm(d)
 h=np.cross(d,e2);det=(e1*h).sum(1);good=np.abs(det)>1e-9
 u=np.divide((T*h).sum(1),det,out=np.full_like(det,-1),where=good)
 Q=np.cross(T,e1);v=np.divide(Q@d,det,out=np.full_like(det,-1),where=good)
 dist=np.divide((e2*Q).sum(1),det,out=np.full_like(det,-1),where=good)
 good&=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.+1e-8)&(dist>.01)
 ix=np.where(good)[0];ix=ix[np.argsort(dist[ix])]
 return [dict(distance=float(dist[i]),ind=indices[i].tolist(),position=(eye+d*dist[i]).tolist(),tag=float(a[i,0,11]),uv=((1-u[i]-v[i])*a[i,0,6:8]+u[i]*a[i,1,6:8]+v[i]*a[i,2,6:8]).tolist(),rgb=((1-u[i]-v[i])*a[i,0,8:11]+u[i]*a[i,1,8:11]+v[i]*a[i,2,8:11]).tolist(),normal=((1-u[i]-v[i])*a[i,0,3:6]+u[i]*a[i,1,3:6]+v[i]*a[i,2,3:6]).tolist(),triangle=p[i].tolist()) for i in ix[:3]]
img=np.array(Image.open(str(pre)+'-normal-scene.png'))
rows=[]
for y in [100,120,135,145,165,195,225,245,275,310,345]:
 print('y',y)
 for x in [4,8,55,62,66,67,68,69,70,73,80,85,92,112,132,150,165,180,200]:
  h=hit(x,y)
  if not h:continue
  f=h[0];record=dict(x=x,y=y,rgb=img[y,x].tolist(),hits=h);rows.append(record)
  if x in [4,8,62,66,68,70,73,92,132,180]:
   print(x,img[y,x,:3], 'tag',f['tag'],'d',round(f['distance'],2),'pos',np.round(f['position'],2),'uv',np.round(f['uv'],2),'c',np.round(f['rgb'],3),'n',np.round(f['normal'],2),'inds',f['ind'])
(base/'rally-v141-seam/proof/pixel-picks.json').write_text(json.dumps(rows,indent=2))
