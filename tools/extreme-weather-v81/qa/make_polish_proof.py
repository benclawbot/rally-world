from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
q=Path(__file__).parent;out=Path('/tmp');F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
BG='#101822';WHITE='#f5f7fa';SOFT='#afc1d4';GREEN='#70e5c4'
REV='1410'
pairs=[
 ('Tornado · broader natural storm canopy, same actual meadow camera',
  ['baseline/tornado-wide-meadow-wide-meadow-0000.png','candidate-final/tornado-wide-meadow-wide-meadow-0000.png','polish-final/tornado-wide-meadow-wide-meadow-0000.png'],['V80','V81 8fa2','V81 '+REV]),
 ('Haboob · dust wall advancing outside front (+949 m)',
  ['baseline/sandstorm-distant-distant-0000.png','candidate/sandstorm-distant-distant-0000.png','polish-final/sandstorm-distant-distant-0000.png'],['V80','V81 7b1','V81 '+REV]),
 ('Full storm, looking across wind · warmer natural car reflections',
  ['baseline-side/sandstorm-inside-inside-0000.png','candidate-side/sandstorm-inside-inside-0000.png','polish-final/sandstorm-inside-inside-0000.png'],['V80','V81 3faf','V81 '+REV])
]
def warm(file):
 a=np.asarray(Image.open(q/file).convert('RGB'),float);h,w=a.shape[:2];m=a[int(.86*h):int(.97*h),int(.28*w):int(.72*w)].mean((0,1));return {'rgb':m.tolist(),'redBlue':float(m[0]/max(m[2],.001))}
W=1500;pad=24;bw=476;head=98;hlist=[round(bw*Image.open(q/P[1][0]).height/Image.open(q/P[1][0]).width) for P in pairs];H=head+sum(h+68 for h in hlist)+40
board=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(board);d.text((pad,12),'Rally World · extreme-weather visual refinement',font=F(35),fill=WHITE);d.text((pad,56),'Actual matched native gameplay stills · no image retouching · source revisions labelled',font=F(20),fill=SOFT)
y=head
for idx,((caption,paths,tags),h) in enumerate(zip(pairs,hlist)):
 d.text((pad,y),caption,font=F(23),fill=WHITE)
 for i,(p,tag) in enumerate(zip(paths,tags)):
  x=pad+i*(bw+12);m=warm(p) if idx==2 else None;tag=tag+(f" · hood R/B {m['redBlue']:.2f}" if m else '')
  d.text((x,y+31),tag,font=F(18),fill=GREEN if i==2 else SOFT)
  board.paste(Image.open(q/p).convert('RGB').resize((bw,h),Image.Resampling.LANCZOS),(x,y+51))
 y+=h+68
d.text((pad,H-28),'Native software GLES. Visual review only; no physical GPU/FPS claim.',font=F(17),fill=SOFT)
board.save(out/'RallyWorld-V81-polish-comparison.jpg',quality=94,subsampling=0)
# Raw actual time samples shown at real cadence, no generated interpolation.
viddir=q/'polish-video-frames';viddir.mkdir(exist_ok=True);idx=0
def frame(title,subtitle,paths,tags,repeat=1):
 global idx
 W,H=1500,640;im=Image.new('RGB',(W,H),BG);dd=ImageDraw.Draw(im);dd.text((23,11),title,font=F(31),fill=WHITE);dd.text((23,53),subtitle,font=F(18),fill=SOFT)
 for j,(p,tag) in enumerate(zip(paths,tags)):
  tile=Image.open(q/p).convert('RGB');tile.thumbnail((476,490),Image.Resampling.LANCZOS);x=24+j*488+(476-tile.width)//2;y=101+(490-tile.height)//2
  im.paste(tile,(x,y));dd.text((24+j*488,81),tag,font=F(17),fill=GREEN if j==2 else SOFT)
 dd.text((23,612),'Actual scene frames • native software renderer • silent • no invented interpolation',font=F(16),fill=SOFT)
 for _ in range(repeat):im.save(viddir/f'{idx:04d}.jpg',quality=91,subsampling=0);idx+=1
frame('Tornado · full connected parent storm','STATIC MATCHED WIDE VIEW',pairs[0][1],pairs[0][2],24)
a=json.load(open(q/'polished-motion-v80/tornado-wide-meadow-extreme-fixture.json'));t0=a['states'][0]['state']['elapsed']
for i,z in enumerate(a['states']):
 t=z['state']['elapsed']-t0
 frame('Tornado · actual wide meadow movement',f'MOVING · t+{t:.2f}s · 8 Hz real time samples · three matched scenes',[f'polished-motion-v80/tornado-wide-meadow-wide-meadow-{i:04d}.png',f'polished-motion-8fa2/tornado-wide-meadow-wide-meadow-{i:04d}.png',f'polished-motion-final/tornado-wide-meadow-wide-meadow-{i:04d}.png'],['V80','V81 8fa2','V81 '+REV],3)
frame('Sandstorm · approaching rolling front','STATIC MATCHED OUTSIDE FRONT · signed distance +949 m',pairs[1][1],pairs[1][2],24)
a=json.load(open(q/'baseline-motion/sandstorm-approach-extreme-fixture.json'));t0=a['states'][0]['state']['elapsed']
for i,z in enumerate(a['states']):
 t=z['state']['elapsed']-t0
 frame('Sandstorm · deployment of dust and warm reflected light',f'MOVING · t+{t:.2f}s · 12 Hz real time samples · three matched scenes',[f'baseline-motion/sandstorm-approach-approach-{i:04d}.png',f'candidate-motion/sandstorm-approach-approach-{i:04d}.png',f'polished-motion-final/sandstorm-approach-approach-{i:04d}.png'],['V80','V81 3faf','V81 '+REV],2)
frame('Sandstorm · inside the storm','STATIC SIDE CROSSWIND · actual local severity ~.96 · original warm paint lighting restored',pairs[2][1],pairs[2][2],30)
print('frames',idx)
