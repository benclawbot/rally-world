import numpy as np,json,os
from PIL import Image,ImageDraw
from pathlib import Path
import hashlib
a=json.load(open('combined-base.json'));b=json.load(open('combined-integrated.json'))
A=a['commands'];B=b['commands'];assert len(A)==len(B)
D=[(i,x[0]) for i,(x,y) in enumerate(zip(A,B)) if x!=y]
print('command changes',D)
assert len(D)==1 and D[0][1]=='shaderSource'
assert A[D[0][0]][1]==B[D[0][0]][1]
assert len([x for x in A if x[0].startswith('draw')])==len([x for x in B if x[0].startswith('draw')])
x=Path('combined-base.bin').read_bytes();y=Path('combined-integrated.bin').read_bytes()
assert len(x)==len(y)
def data(c):
 for obj in c:
  if isinstance(obj,dict) and 'b' in obj and 'n' in obj:return obj
changed=[];unchangedStatic=0
for i,c in enumerate(A):
 chunk=data(c)
 if not chunk:continue
 at,n=chunk['b'],chunk['n']
 if x[at:at+n]==y[at:at+n]:
  if c[0]=='bufferData':unchangedStatic+=n
  continue
 assert c[0]=='bufferSubData',c
 assert n%48==0,(i,n)
 z=np.frombuffer(x[at:at+n],np.float32).reshape((-1,12))
 q=np.frombuffer(y[at:at+n],np.float32).reshape((-1,12))
 fields=np.where(np.any(z!=q,axis=0))[0].tolist()
 assert set(fields)<={3,11}
 assert np.all(np.isfinite(q))
 changed.append((i,n,fields,int(np.count_nonzero(np.any(z!=q,axis=1)))))
print('unchanged static geometry bytes',unchangedStatic,'changed spray uploads',changed)
assert len(changed)>0
a2=json.load(open('combined-base-native.json'));b2=json.load(open('combined-integrated-native.json'));print('native frame',a2['frames'],b2['frames'])
for k in ['draws','triangles','uploaded','uniforms']:assert a2['frames'][0][k]==b2['frames'][0][k]
assert a2['glErrors']==b2['glErrors']==0
a3=json.load(open('combined-base-weather-fixture.json'))['stats'][0];b3=json.load(open('combined-integrated-weather-fixture.json'))['stats'][0]
for k in ['t','d','lat','yaw','vel','side','slip','steer','pitch','roll','gas','brake','hits','frameEye','cameraMatrix','worldMatrix','weather','uniforms','stats']:assert a3[k]==b3[k],k
A=Image.open('combined-base-fast-0000.png').convert('RGB');B=Image.open('combined-integrated-fast-0000.png').convert('RGB');d=np.max(np.abs(np.array(A).astype(int)-np.array(B).astype(int)),axis=2);print('changed px',np.count_nonzero(d),'significant',np.count_nonzero(d>3),'outside spray ROI',np.count_nonzero(d[:250]>3))
C=Image.new('RGB',(1280,685),(16,23,29));C.paste(A,(0,25));C.paste(B,(640,25));C.paste(A.crop((195,252,440,360)).resize((590,260)),(25,405));C.paste(B.crop((195,252,440,360)).resize((590,260)),(665,405));dr=ImageDraw.Draw(C);dr.text((10,7),'V140 combined baseline, exact 108km/h pose',fill='white');dr.text((650,7),'V140 combined with compact liquid tyre droplets',fill='white');C.save('combined-spray-proof.jpg',quality=94)
print('passed')
