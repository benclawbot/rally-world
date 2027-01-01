from PIL import Image
from pathlib import Path
import base64,json,hashlib
base=Path('asset-sources')
tile=96;atlas=Image.new('RGBA',(tile*4,tile*4))
meta=[]
for j,name in enumerate(('black-tailed-deer','dairy-cow')):
 im=Image.open(base/(name+'.png')).convert('RGBA')
 assert im.size==(2048,1024)
 for i in range(8):
  x=(i%4)*512;y=(i//4)*512;frame=im.crop((x,y,x+512,y+512))
  box=frame.getchannel('A').point(lambda p:255 if p>15 else 0).getbbox();assert box
  # Same 512px source scale and centered X pivot; align hoof ground to common bottom.
  shift=488-box[3];canvas=Image.new('RGBA',(512,512));canvas.paste(frame,(0,shift))
  dst=(i%4*tile,(j*2+i//4)*tile)
  atlas.paste(canvas.resize((tile,tile),Image.Resampling.LANCZOS),dst)
  meta.append(dict(species=name,direction=i,bounds=box,shift=shift))
atlas.save(base/'ambient-wildlife-atlas.png')
# 256 RGB colours, full independent alpha. Transparency RGB set to zero.
rgb=atlas.convert('RGB');idx=rgb.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
pal=bytes(idx.getpalette()[:768]); alpha=atlas.getchannel('A').tobytes(); ix=idx.tobytes()
# RLE triplets for transparent runs; absolute literal sequence otherwise
out=bytearray(pal);p=0
while p<len(ix):
 if alpha[p]==0:
  end=p+1
  while end<len(ix) and alpha[end]==0 and end-p<127:end+=1
  out.append(end-p);p=end
 else:
  end=p+1
  while end<len(ix) and alpha[end]!=0 and end-p<127:end+=1
  out.append(128+end-p)
  for k in range(p,end):out.extend((ix[k],alpha[k]))
  p=end
Path('atlas-packed.b64').write_text(base64.b64encode(out).decode())
Path('atlas-meta.json').write_text(json.dumps(dict(tile=tile,width=tile*4,height=tile*4,frames=meta,packedBytes=len(out),sourceSHA256={n:hashlib.sha256((base/(n+'.png')).read_bytes()).hexdigest() for n in ('black-tailed-deer','dairy-cow')}),indent=2))
print(len(out))
