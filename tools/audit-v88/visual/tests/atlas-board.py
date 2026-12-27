from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1];tex=R.parent/'canonical/.sites-checkout/dist/assets';O=R/'deliverable';pairs=[]
for atlas in sorted(tex.glob('proc-forest-*.webp')):
 im=Image.open(atlas).convert('RGBA');w,h=im.size
 for i in range(28):
  cells=[]
  for k in [2*i,2*i+1]:
   cw=w//8;ch=h//7;x=k%8*cw;y=k//8*ch;cells.append(np.asarray(im.crop((x+.012*cw,y+.012*ch,x+.988*cw,y+.988*ch)).resize((24,32),Image.Resampling.BOX),dtype=float)/255.)
  A,B=cells;aa=A[...,3]>.32;bb=B[...,3]>.32
  if min(aa.sum(),bb.sum())<8:continue
  val=np.sum(aa!=bb)/np.sum(aa|bb);pairs.append((val,atlas.name,i,A,B))
pairs.sort(key=lambda t:t[0]);v,name,i,A,B=pairs[len(pairs)//2];print('atlas example',v,name,i)
W,H=1130,770;I=Image.new('RGB',(W,H),(12,18,24));D=ImageDraw.Draw(I);T='/usr/share/fonts/truetype/dejavu/'
def f(n,b=False,mono=False):return ImageFont.truetype(T+('DejaVuSansMono' if mono else 'DejaVuSans')+('-Bold' if b else '')+'.ttf',n)
fg=(240,240,233);gray=(185,190,195);accent=(253,182,89);D.text((24,16),'RALLY WORLD   /   SHIPPED TREE ATLAS — ISOLATED TEST',font=f(17,True,True),fill=accent);D.text((24,48),'A smoother turn of the camera.',font=f(34,True),fill=fg);D.text((24,102),'Same old tree, same 24 × 32 coverage; 220 m distance. Actual atlas pixels, not a gameplay frame.',font=f(18),fill=gray)
angles=[42,43.5,44.75,45.25,46.5,48]
def smooth(a,b,t):
 x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
for v,angle in enumerate(angles):D.text((30+v*182,153),f'{angle:.2f}°',font=f(17,True,True),fill=fg)
for row in [0,1]:
 y=188+row*253;D.text((25,y),['BEFORE / HARD SECTOR SWITCH','AFTER / NARROW PREMULTIPLIED TRANSITION'][row],font=f(18,True,True),fill=accent)
 for col,angle in enumerate(angles):
  a=np.deg2rad(angle);u=np.cos(a)/(np.cos(a)+np.sin(a));band=.055+(.014-.055)*smooth(150.,340.,220.);m=float(u>=.5) if row==0 else smooth(.5-band,.5+band,u);alpha=A[...,3]*(1-m)+B[...,3]*m;rgb=((1-m)*A[...,:3]*A[...,3,None]+m*B[...,:3]*B[...,3,None])/np.maximum(alpha[:,:,None],.001)
  pix=np.where(alpha[:,:,None]>.32,rgb,np.array([.15,.22,.28]));img=Image.fromarray(np.uint8(np.clip(pix*255,0,255)),'RGB').resize((133,178),Image.Resampling.NEAREST);I.paste(img,(25+col*182,y+34));D.text((25+col*182,y+218),f'blend {m:.2f}',font=f(14,mono=True),fill=gray)
D.line((24,713,W-24,713),fill=(59,74,79));D.text((24,725),'All 78 view pairs @ 340 m: median maximum silhouette jump 45.3% → 9.9%; extra atlas lookup in 3.56% of headings.',font=f(17),fill=gray);I.save(O/'V88-tree-yaw-atlas-proof.jpg',quality=94,subsampling=0)
