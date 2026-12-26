#!/usr/bin/env python3
"""Bake real source meshes' own transparent silhouettes in regional atlases.
No image or mesh synthesis outside actual pinned upstream assets."""
from pathlib import Path
from PIL import Image,ImageOps
import hashlib,json,io
import numpy as np
from scipy.ndimage import distance_transform_edt
P=Path(__file__).resolve().parent; A=P.parent.parent/'dist/assets'
O=P/'assets';Q=P.parent/'assets-work'
pack=json.load(open(P/'proc-pack-v8.json'));records={m['id']:m for m in pack['models']};pal=pack['palettes']
def calibrate(im,target):
 a=np.asarray(im).copy();mask=a[:,:,3]>128
 if target and mask.any():
  median=np.median(a[mask,:3],axis=0);gain=np.clip(np.power(np.asarray(target)/np.maximum(1.,median),.72),.68,1.26)
  a[:,:,:3]=np.uint8(np.clip(a[:,:,:3].astype(float)*gain[None,None],0,255))
 return Image.fromarray(a)
def padded(im):
 a=np.asarray(im).copy()
 # Mip-safe, transparent color dilation; never enlarge the source alpha mask.
 for i in range(4):
  f=i/4.;a[i,:,3]=(a[i,:,3]*f).astype('uint8');a[-i-1,:,3]=(a[-i-1,:,3]*f).astype('uint8');a[:,i,3]=(a[:,i,3]*f).astype('uint8');a[:,-i-1,3]=(a[:,-i-1,3]*f).astype('uint8')
 mask=a[:,:,3]<3
 if mask.any() and not mask.all():
  idx=distance_transform_edt(mask,return_distances=False,return_indices=True);a[mask,:3]=a[idx[0][mask],idx[1][mask],:3]
 return Image.fromarray(a)
def getview(m,side,top,lod='medium'):
 f=m['frame'];assert f,('no matched source frame',m['id'])
 views=f['views'];v=next((x for x in views if x['lod']==lod and x['side']==side),None)
 if v is None:v=next(x for x in views if x['lod']==lod)
 im=Image.open(Q/f['folder']/v['file']).convert('RGBA')
 if side!=v['side']:im=ImageOps.mirror(im)
 sourceTop='tuft' in f['folder'] or 'shrub' in f['folder']
 if sourceTop!=top:im=ImageOps.flip(im)
 return im
def save(im,prefix):
 b=io.BytesIO();im.save(b,format='WEBP',quality=92,method=5,exact=True);s=b.getvalue();name=prefix+'-'+hashlib.sha256(s).hexdigest()[:16]+'.webp';(O/name).write_bytes(s);return name
def coverage(a):return float(np.mean(np.asarray(a)[:,:,3]>79))
report=[]
def forest(group_ids,regional=False):
 base=Image.open(A/'forest-d76636a6ebdb21ad.webp').convert('RGBA');assert base.size==(2560,3136)
 for g,id in enumerate(group_ids):
  # Extra OW regional tree slots correspond to atlas indices 20–26.
  atlas_g=g if g<19 else g+1
  if g>=19 and not regional:continue
  m=records[id]
  for side in (0,1):
   k=2*atlas_g+side;im=getview(m,side,False).resize((320,448),Image.Resampling.LANCZOS)
   # Colour target follows species ecology, not historical shape or palette.
   arr=np.asarray(im).copy();gain=np.asarray(m.get('albedoGain',[1,1,1]))*.94
   arr[:,:,:3]=np.uint8(np.clip(arr[:,:,:3].astype(float)*gain[None,None],0,255));im=padded(Image.fromarray(arr))
   base.paste(im,(k%8*320,k//8*448))
   report.append({'forest':regional,'cell':k,'species':id,'alphaCoverage':coverage(im)})
 return base
warm=save(forest(pal['world'],True),'proc-forest-warm-v83')
cold=save(forest(pal['stages']['swe']),'proc-forest-cold-v83')
dry=save(forest(pal['stages']['por']),'proc-forest-dry-v83')
# Fit actual own source ground view to original card anchor convention:
# the card spans a full width, [−.5,+.5] and height [0,1].
def fit(m,H,R):
 a=m['lods']['near'];b=m['lods']['medium'];box=a['bounds']
 h=max(.001,max(box[1][2],b['bounds'][1][2])-min(0,box[0][2],b['bounds'][0][2]));r=max(.001,a['radius'],b['radius'])
 grass=m['kind']=='grass';fern=m['kind']=='fern'
 hf=.82 if grass else .95 if fern else 1;wf=.72 if grass else .78 if fern else .80
 return wf*R/r,hf*H/h
def remap_tuft(m,lod):
 q=m['frame'];src=getview(m,0,True,lod);W,B=src.size;w=h=320;sx,sy=fit(m,1,.64)
 ax=.5/q['radius']/sx*W/w;ay=1/q['height']/sy*B/h
 ox=W*.5-ax*w*.5;oy=B*.5-ay*h*.5-(.5/sy-q['center'])*(.976*B/q['height'])
 im=src.convert('RGBa').transform((w,h),Image.Transform.AFFINE,(ax,0,ox,0,ay,oy),resample=Image.Resampling.BICUBIC).convert('RGBA')
 return im
def grass_cluster(im,seed):
 # Several authentic source blade clumps at different scale and root offsets,
 # represented by one alpha texture. Avoid opaque legacy blob silhouette.
 base=Image.new('RGBA',im.size);w,h=im.size
 for dx,scale in [(-.13,.80),(.13,.73),(-.02,.59)]:
  a=im.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
  if seed%2:a=ImageOps.mirror(a)
  base.alpha_composite(a,(round((w-a.width)/2+dx*w),h-a.height))
 base.alpha_composite(im);return base
verge=Image.open(A/'scenery/tufts-bb29308ff82cc119.webp').convert('RGBA');assert verge.size==(1280,1280)
for cell,id in enumerate(pal['tufts']):
 m=records[id];grass=m['kind']=='grass'
 im=remap_tuft(m,'near' if grass else 'medium')
 if grass:im=grass_cluster(im,cell)
 arr=np.asarray(im).copy();gain=np.asarray(m.get('albedoGain',[1,1,1]));arr[:,:,:3]=np.uint8(np.clip(arr[:,:,:3].astype(float)*gain[None,None],0,255));im=padded(Image.fromarray(arr))
 verge.paste(im,(cell%4*320,cell//4*320));report.append({'tuft':cell,'species':id,'alphaCoverage':coverage(im)})
tufts=save(verge,'proc-verge-v83')
s=(P/'candidate-v8base.js').read_text()
def rw(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
q='typeof location!=="undefined"&&new URLSearchParams(location.search).get("procTrees")==="1"'
stage='new URLSearchParams(location.search).get("stage")'
mode='new URLSearchParams(location.search).get("mode")==="world"'
pick=f'({mode}?{json.dumps(warm)}:["vargasen","turini-entrevaux"].includes({stage})?{json.dumps(cold)}:["fafe","monte-lerno"].includes({stage})?{json.dumps(dry)}:{json.dumps(warm)})'
rw('forestMap:"forest.webp"','forestMap:('+q+'?'+pick+':"forest.webp")')
rw('"vergeMap":"scenery/tufts-bb29308ff82cc119.webp"','"vergeMap":('+q+'?'+json.dumps(tufts)+':"scenery/tufts-bb29308ff82cc119.webp")')
(P/'candidate-v8regional.js').write_text(s)
(P/'impostors-pack-v8.json').write_text(json.dumps({'forestWarm':warm,'forestCold':cold,'forestDry':dry,'tufts':tufts,'records':report},indent=2))
print(json.dumps({'forestWarm':warm,'forestCold':cold,'forestDry':dry,'tufts':tufts,'actualRegions':len(pal['stages']),'assetCoverageRows':len(report)},indent=2))
