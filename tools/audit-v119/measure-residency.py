"""Conservative decoded resource estimate from production GLES trace.
Tracks actual uploaded image sizes and mip chains; excludes driver overhead.
No inferred GPU hardware telemetry.
"""
import json,sys,math
from pathlib import Path
from collections import defaultdict
from PIL import Image
T=Path('dist/assets')
def key(o):return o.get('i') if isinstance(o,dict) else o
def image_size(o):
 if not isinstance(o,dict) or 'image' not in o:return None
 path=o['image']
 if path=='dash':return (384,192)
 with Image.open(T/path) as i:return i.size
def bpp(internal,fmt,typ):
 # Sized color/depth formats and WebGL RGBA upload. Conservatively charge RGBA.
 return {0x8058:4,0x881a:8,0x822b:2,0x8229:1,0x81a6:4,0x1902:4,0x1908:4,0x8c43:4,0x8814:16,0x8d7c:4}.get(internal,8 if typ==0x140b else 4)
def mips(w,h,z,b):
 # texture arrays retain depth on every mip
 out=0
 while True:
  out+=w*h*z*b
  if w==1 and h==1:break
  w=max(1,w//2);h=max(1,h//2)
 return out
def measure(path):
 r=json.load(open(path));active=0;bound=defaultdict(dict);buffers={};bnd={};tex={};mi=set();peak=0;peakb=0;peakT=0;max_slot=0;shots=[];frames=[];samplecount=0;texturesizes={};miptargets={};assetmaps={};name_by_id={};renderb={};rb=None
 def texcost(i,entry):
  return sum(mips(w,h,z,b) if i in mi and lev==0 else w*h*z*b for (target,lev),(w,h,z,b) in entry.items())
 for c in r['commands']:
  op,*a=c
  if op=='activeTexture':active=a[0]-0x84c0;max_slot=max(active,max_slot)
  elif op=='bindTexture':bound[active][a[0]]=key(a[1])
  elif op=='texImage2D':
   target,lev,internal,*params=a;bindtarget=0x8513 if 0x8515<=target<=0x851a else target;i=bound[active].get(bindtarget)
   if i is not None:
    if len(a)==6:
     fmt,typ,o=params;wh=image_size(o);w,h=wh or (0,0);z=1
     if wh and isinstance(o,dict):name_by_id[i]=o.get('image')
    else:w,h,border,fmt,typ,o=params;z=1
    tex.setdefault(i,{})[(target,lev)]=(w,h,z,bpp(internal,fmt,typ))
  elif op=='texImage3D':
   target,lev,internal,w,h,z,border,fmt,typ,o=a;i=bound[active].get(target)
   if i is not None:tex.setdefault(i,{})[(target,lev)]=(w,h,z,bpp(internal,fmt,typ))
  elif op=='generateMipmap':
   i=bound[active].get(a[0])
   if i is not None:mi.add(i)
  elif op=='deleteTexture':
   i=key(a[0]);tex.pop(i,None);mi.discard(i)
  elif op=='bindBuffer':bnd[a[0]]=key(a[1])
  elif op=='bufferData':
   i=bnd.get(a[0]);q=a[1]
   if i is not None:buffers[i]=q['n'] if isinstance(q,dict) else q
  elif op=='deleteBuffer':buffers.pop(key(a[0]),None)
  elif op=='bindRenderbuffer':rb=key(a[1])
  elif op=='renderbufferStorage':renderb[rb]=a[2]*a[3]*bpp(a[1],0,0)
  elif op=='renderbufferStorageMultisample':renderb[rb]=a[1]*a[3]*a[4]*bpp(a[2],0,0)
  elif op=='deleteRenderbuffer':renderb.pop(key(a[0]),None)
  if op in ('qaDamageStart','qaDamageEnd','qaDamageShot','texImage2D','texImage3D','generateMipmap','bufferData','deleteBuffer','deleteTexture'):
   t=sum(texcost(i,v) for i,v in tex.items());b=sum(buffers.values());f=sum(renderb.values())
   peak=max(peak,t+b+f);peakb=max(peakb,b);peakT=max(peakT,t)
   if op=='qaDamageEnd':frames.append((t,b,f))
 n=float(1024**2);return {'path':str(path),'output':[r['width'],r['height']],'maxTextureUnit':max_slot,'peakDecodedTexturesMiB':round(peakT/n,2),'peakBuffersMiB':round(peakb/n,2),'peakTotalKnownMiB':round(peak/n,2),'finalTextureMiB':round(sum(texcost(i,v) for i,v in tex.items())/n,2),'finalBufferMiB':round(sum(buffers.values())/n,2),'textures':[{ 'asset':name_by_id.get(i,'render target or array'),'MiB':round(texcost(i,v)/n,3)} for i,v in tex.items()],'frameCount':len(frames)}
for p in sys.argv[1:]:print(json.dumps(measure(p)))
