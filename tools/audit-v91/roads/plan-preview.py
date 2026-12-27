import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w=1600;h=1050
out=Image.new('RGB',(w,h),(12,25,33));d=ImageDraw.Draw(out)
p=Path(sys.argv[1]);world=json.loads(p.read_text());plan=json.loads(Path(sys.argv[2]).read_text())
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F=lambda size,b=False:ImageFont.truetype(bold if b else font,size)
d.rectangle((0,0,w,8),fill='#f9c764');d.text((48,35),'RALLY WORLD  /  PROPOSED ROAD LOOPS',font=F(24,True),fill='#f9c764')
d.text((48,86),'From cul-de-sacs to connected driving routes',font=F(44,True),fill='#f0f7f7')
d.text((48,153),'Exact road centerlines from the V89 game. Cyan: proposed additional real roads, not decorative map lines.',font=F(21),fill='#c0d0d5')
mapPath='audit-v86/v89-cartography/map-atlas-61-v89.webp'
atlas=Image.open(mapPath).resize((736,414)).convert('RGB');atlas=Image.blend(atlas,Image.new('RGB',atlas.size,'#10252c'),.55)
for k,(x,y) in enumerate([(48,240),(816,240)]):
 out.paste(atlas,(x,y));d=ImageDraw.Draw(out)
 def pr(q):return (x+(q[0]+16000)/32000*736,y+(q[1]+9000)/18000*414)
 for q in world['edges']:d.line([pr(v[:2]) for v in q['points']],fill='#7c9097',width=1)
 if k==0:
  for n in world['dead']:
   X,Y=pr([n['x'],n['z']]);d.ellipse((X-3,Y-3,X+3,Y+3),fill='#ff8a55')
 else:
  for q in plan['connectors']:d.line([pr(v[:2]) for v in q['points']],fill='#48e3d6',width=3)
  for n in plan['remaining']:
   v=world['nodes'][n];X,Y=pr([v['x'],v['z']]);d.ellipse((X-4,Y-4,X+4,Y+4),fill='#ffc663',outline='#fff',width=1)
 d.rectangle((x,y,x+736,y+414),outline='#314753',width=2)
 d.text((x,y-50), 'BEFORE — 138 dead ends' if not k else 'FIRST PLAN — 6 terminals remain',font=F(26,True),fill='#e3eef0')
s=plan['connectors'];km=sum(c['length'] for c in s)/1000
d.text((48,701),'132 / 138',font=F(58,True),fill='#72e3d7');d.text((48,779),'dead ends already connected in this draft',font=F(24),fill='#dce7ea')
d.text((816,701),f'{len(s)}  /  {km:.1f} km',font=F(58,True),fill='#72e3d7');d.text((816,779),'new links / additional connected length',font=F(24),fill='#dce7ea')
d.text((48,860),'Remaining six: targeted junction designs still under study, not silently deleted.',font=F(25,True),fill='#ffce79')
d.text((48,910),'Before commissioning: verify road widths, elevation, shore clearance, geometry streaming, traffic and all original stages.',font=F(20),fill='#9cb6bf')
out.save(sys.argv[3])
