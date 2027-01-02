from PIL import Image,ImageDraw
import numpy as np,gzip,json,pathlib
from bake_glo30_common import decode,old_sample
for id in ['portugal-ss09','germany-ss17','spain-ss08']:
 s=json.load(gzip.open('pilot/sidecars/'+id+'.json.gz','rt'));old=json.load(gzip.open('../rally-v136-cloud/dist/assets/full-wrc-v135/'+id+'.json.gz','rt'));x=np.linspace(s['minX'],s['maxX'],s['width']);y=np.linspace(s['minZ'],s['maxZ'],s['height']);new=decode(s);old=old_sample(old,x,y)
 r=json.load(gzip.open('../rally-v136-cloud/dist/assets/full-wrc-v132/'+id+'.json.gz','rt'))['points']
 def image(z):
  gy,gx=np.gradient(z,y[1]-y[0],x[1]-x[0]);v=np.stack([-gx,-gy,np.ones_like(z)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
  sun=np.array([-0.55,-.42,.722]);sun/=np.linalg.norm(sun);shade=np.clip(v@sun,0,1)
  hi=np.max(new);lo=np.min(new);e=np.clip((z-lo)/(hi-lo),0,1)
  color=(1-e[...,None])*np.array([135.,162.,112.])+e[...,None]*np.array([192.,180.,155.])
  rgb=np.uint8(np.clip(color*(.31+.82*shade[...,None]),0,255));p=Image.fromarray(rgb[::-1]);p=p.resize((650,int(650*len(y)/len(x))),Image.Resampling.LANCZOS)
  d=ImageDraw.Draw(p);ww,hh=p.size;line=[((q[0]-x[0])/(x[-1]-x[0])*(ww-1),(1-(q[1]-y[0])/(y[-1]-y[0]))*(hh-1)) for q in r];d.line(line,fill='#df5530',width=2);return p
 A=image(old);B=image(new);w,h=A.size;out=Image.new('RGB',(2*w,h+48),'#111820');d=ImageDraw.Draw(out);d.text((12,8),id.upper()+' / PRIOR 80m VISUAL DSM',fill='white');d.text((w+12,8),'V142 / COPERNICUS GLO-30 / 35m SAMPLE GRID',fill='white');d.text((12,25),'Identical bounds, route in red, equal hillshade. Data visualization (not game capture).',fill='#cad3dc');out.paste(A,(0,48));out.paste(B,(w,48));out.save(id+'-dem-evidence.png')
