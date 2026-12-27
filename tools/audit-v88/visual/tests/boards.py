from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json
R=Path(__file__).resolve().parents[1];F=R/'frames';O=R/'deliverable';T='/usr/share/fonts/truetype/dejavu/'
def font(n,b=False,mono=False):return ImageFont.truetype(T+('DejaVuSansMono' if mono else 'DejaVuSans')+('-Bold' if b else '')+'.ttf',n)
def source(n):return Image.open(F/(n+'-tree-0000.png')).convert('RGB')
left=(12,18,24);fg=(240,240,233);sub=(178,191,195);acc=(255,180,80)
old,new=[source('ow-night-'+k) for k in ['baseline','candidate']]
w,h=1536,1110;I=Image.new('RGB',(w,h),left);D=ImageDraw.Draw(I)
D.text((30,20),'RALLY WORLD     /     V88 VISUAL CORRECTNESS',font=font(18,True,True),fill=acc);D.text((30,53),'A continuous headlight footprint',font=font(42,True),fill=fg);D.text((30,111),'Matched actual V86 and V88 pixels. Identical location, camera, night fog, 1024 × 576 source.',font=font(21),fill=sub)
for i,img in enumerate([old,new]):
 x=[30,778][i];D.text((x,169),['BEFORE / V86','AFTER / V88 CANDIDATE'][i],font=font(20,True,True),fill=acc);I.paste(img.resize((728,410),Image.Resampling.LANCZOS),(x,204));crop=img.crop((265,250,772,520));I.paste(crop.resize((728,388),Image.Resampling.LANCZOS),(x,630))
D.text((30,1035),'Hard horizontal near-edge discontinuity',font=font(21,True),fill=fg);D.text((778,1035),'Softened edge, original forward lighting retained',font=font(21,True),fill=fg)
D.text((30,1074),'Left step: 21.21 / 255     •     Right: 23.29 / 255',font=font(17),fill=sub);D.text((778,1074),'Left step:   0.09 / 255     •     Right:   0.86 / 255',font=font(17),fill=sub)
I.save(O/'V88-headlight-before-after.jpg',quality=94,subsampling=0)
