"""Build source-scan foliage and matched two-view impostors into existing slots.
Poly Haven CC0: fir_tree_01 twig, pine_tree_01 twig/bark; no new geometry or samplers.
"""
import json,hashlib,gzip,math,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
from scipy.ndimage import distance_transform_edt
BASE=Path('../rally-recovery/.sites-checkout').resolve()
SRC=Path('../rally-assets').resolve()
OUT=Path('tree-patch');OUT.mkdir(exist_ok=True)
DIST=BASE/'dist/assets'; JS=(BASE/'dist/rally-16db418392b169f4.js').read_text();i=JS.index('PROC_META=')+10;j=JS.index(';',i);META=json.loads(JS[i:j]);rects=np.array(META['rects'])
oldA='proc-flora-v84-9609e4cf00c266dd.webp';oldD='proc-detail-v84-82354084ad3b815f.webp'
atlas=Image.open(DIST/oldA).convert('RGBA');detail=Image.open(DIST/oldD).convert('RGBA')
def crop(p,maptype,c):
 im=Image.open(SRC/f'{p}_twig_{maptype}_2k.jpg')
 return im.crop(tuple(round(a*im.width) if k%2==0 else round(a*im.height) for k,a in enumerate(c)))
def source(p,c):
 a=crop(p,'alpha',c).convert('L');d=crop(p,'diff',c).convert('RGBA');d.putalpha(a)
 n=crop(p,'nor_gl',c).convert('RGB')
 # Map AO from source twig opacity only, rough (0.76); source normal retained.
 nd=Image.new('RGBA',n.size);nd.paste(n);nr=np.asarray(n).copy();data=np.dstack((nr[:,:,:2],np.full(nr.shape[:2],235,np.uint8),np.full(nr.shape[:2],196,np.uint8)))
 return d,Image.fromarray(data,'RGBA')
# normalized crop rectangles: photographed upright, oblique, and compound fir twigs.
fir=[(.17,.025,.44,.32),(.64,.025,.96,.38),(.30,.40,.65,.81),(.63,.43,.97,.84),(.48,.25,.64,.41)]
pine=[(.005,.02,.245,.45),(.64,.306,.985,.53)]
def padded(a):
 q=np.array(a);m=q[:,:,3]<10
 if m.any() and (~m).any():
  ix=distance_transform_edt(m,return_distances=False,return_indices=True);q[m,:3]=q[ix[0][m],ix[1][m],:3]
 return Image.fromarray(q)
def bbox(rect,size):
 return tuple(int(round(v*size)) for v in [rect[0],rect[1],rect[0]+rect[2],rect[1]+rect[3]])
def variant(p,rectangles,k,size,old):
 # Preserve projected twig proportions/coverage. Layer distinct actual
 # branches, not solid alpha or synthesized needles. Align each vertical sprig
 # with the original atlas cell's major axis. Deterministic rotation and flip.
 col=Image.new('RGBA',(size,size));mat=Image.new('RGBA',(size,size),(128,128,235,196))
 cands=[]
 for nr,c in enumerate(rectangles):
  x,y=source(p,c); cands.append((x,y))
 target=float(np.asarray(old)[:,:,3].mean()/255)
 for idx in range(5):
  if idx>=2 and float(np.asarray(col)[:,:,3].mean()/255)>=target*.96:break
  a,d=cands[(k+idx)%len(cands)]
  # Pine source second crop is horizontal.
  if p=='pine_tree_01' and (k+idx)%len(cands)==1:
   a=a.rotate(90,expand=True);d=d.rotate(90,expand=True)
  angle=[-18,31,-40,8,49][(idx+k)%5]
  a=a.rotate(angle,Image.Resampling.BICUBIC,expand=True);d=d.rotate(angle,Image.Resampling.BICUBIC,expand=True)
  if (k+idx)%2:a=ImageOps.mirror(a);d=ImageOps.mirror(d)
  s=[.94,.86,.75,.66,.58][idx]; ratio=s*size/max(a.size)
  a=a.resize((max(1,round(a.width*ratio)),max(1,round(a.height*ratio))),Image.Resampling.LANCZOS);d=d.resize(a.size,Image.Resampling.LANCZOS)
  # align twig clusters horizontally/vertically across varied source cards
  px=int((size-a.width)*.5+size*[0,-.08,.10,.16,-.14][idx]);py=int((size-a.height)*.5+size*[0,.05,-.08,-.12,.12][idx])
  col.alpha_composite(a,(px,py));mat.paste(d,(px,py),a.getchannel('A'))
 return padded(col),mat
for slot,p,src in [(0,'fir_tree_01',fir),(1,'pine_tree_01',pine)]:
 x0,y0,x1,y1=bbox(rects[slot],atlas.width);w=x1-x0;h=y1-y0;cell=w//4;col=Image.new('RGBA',(w,h));nor=Image.new('RGBA',(w,h),(128,128,235,196))
 orig=atlas.crop((x0,y0,x1,y1))
 for k in range(15):
  x=(k%4)*cell;y=(k//4)*cell
  a,d=variant(p,src,k,cell,orig.crop((x,y,x+cell,y+cell)))
  col.paste(a,(x,y));nor.paste(d,(x,y))
 atlas.paste(col,(x0,y0));detail.paste(nor.resize((round(w/2),round(h/2)),Image.Resampling.LANCZOS),(round(x0/2),round(y0/2)))
 print(p,'existing alpha',float(np.asarray(orig)[:,:,3].mean()/255),'new',float(np.asarray(col)[:,:,3].mean()/255),flush=True)
# Source tree bark, no hue tint or invented material.
for slot in [21]:
 b=bbox(rects[slot],atlas.width); w=b[2]-b[0];h=b[3]-b[1]
 a=Image.open(SRC/'pine_tree_01_bark_diff_2k.jpg').convert('RGBA').resize((w,h),Image.Resampling.LANCZOS);atlas.paste(a,b[:2])
 n=np.array(Image.open(SRC/'pine_tree_01_bark_nor_gl_2k.jpg').convert('RGB').resize((round(w/2),round(h/2)),Image.Resampling.LANCZOS));d=Image.fromarray(np.dstack((n[:,:,:2],np.full(n.shape[:2],230,np.uint8),np.full(n.shape[:2],222,np.uint8))))
 detail.paste(d,(round(b[0]/2),round(b[1]/2)))
def save(im,stem,quality):
 p=OUT/(stem+'.webp');im.save(p,'WEBP',quality=quality,method=4,exact=True);h=hashlib.sha256(p.read_bytes()).hexdigest();q=OUT/(stem+'-'+h[:16]+'.webp');p.rename(q);return q.name,h
aa,ash=save(atlas,'ph-flora-v110',88);dd,dsh=save(detail,'ph-detail-v110',87)
# Supersampled CPU orthographic raster of the unchanged packed source mesh
# into the same matched far-card bounds. Sample the SAME source albedo/alpha.
raw=gzip.decompress((DIST/(META['mesh']+'.gz')).read_bytes());data=np.frombuffer(raw,dtype='<i2').reshape(-1,12).astype(np.float32)/np.array(META['scale'],np.float32)
tex=np.asarray(atlas).astype(np.float32)/255
records={m['id']:m for m in META['models']};W,H=240,336
def bake(id,side):
 m=records[id];q=m['lods']['medium'];verts=data[q['first']:q['first']+q['count']].reshape(-1,3,12);f=m['frame']
 # output 'bottom first' card atlas convention used by renderer.
 r=f['radius'];h=f['height'];cz=f['center'];U=0 if side==0 else 1;D=1-U
 x=verts[:,:,U]*(W*.488/r)+W/2;y=(verts[:,:,2]-cz)*(H*.976/h)+H/2
 dep=verts[:,:,D]*(1 if side==0 else -1);buf=np.zeros((H,W,4),np.float32);zbuf=np.full((H,W),-1e9,np.float32)
 for k,v in enumerate(verts):
  tag=int(v[0,11]);leaf=(80<=tag<100);wood=100<=tag<120
  if not leaf and not wood:continue
  ri=tag-80 if leaf else tag-100+20;rr=rects[ri];xy=np.stack([x[k],y[k]],1);mn=np.maximum([0,0],np.floor(xy.min(0)).astype(int));mx=np.minimum([W-1,H-1],np.ceil(xy.max(0)).astype(int))
  if (mx<mn).any():continue
  yy,xx=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1];p=np.stack([xx.ravel()+.5,yy.ravel()+.5],1)-xy[0];a=xy[1]-xy[0];b=xy[2]-xy[0];det=a[0]*b[1]-a[1]*b[0]
  if abs(det)<1e-8:continue
  u=(p[:,0]*b[1]-p[:,1]*b[0])/det;w=(a[0]*p[:,1]-a[1]*p[:,0])/det;ok=(u>=0)&(w>=0)&(u+w<=1)
  if not ok.any():continue
  B=np.stack([1-u[ok]-w[ok],u[ok],w[ok]],1);z=B@dep[k];Y=yy.ravel()[ok];X=xx.ravel()[ok];uv=B@v[:,6:8];uv=(uv%1 if wood else np.clip(uv,0,1))*rr[2:]+rr[:2];px=np.clip((uv[:,0]*atlas.width).astype(int),0,atlas.width-1);py=np.clip((uv[:,1]*atlas.height).astype(int),0,atlas.height-1);s=tex[py,px];sel=(s[:,3]>=.30)&(z>zbuf[Y,X])
  if not sel.any():continue
  Y=Y[sel];X=X[sel];zbuf[Y,X]=z[sel];s=s[sel];color=np.clip(B[sel]@v[:,8:11],0,1);norm=B[sel]@v[:,3:6];light=np.clip(.78+.25*norm[:,2],.60,1.04)
  # Color multiplier reflects same authored foliage, mild directional shading.
  buf[Y,X,:3]=np.clip(s[:,:3]*np.maximum(color,.65)**.35*light[:,None],0,1);buf[Y,X,3]=s[:,3]
 return padded(Image.fromarray(np.rint(buf*255).astype(np.uint8)))
old_names=['proc-forest-warm-v84-ccee7b8c0e1efec0.webp','proc-forest-cold-v84-f1636cb35fb2745c.webp','proc-forest-dry-v84-10e6f1bc3e982a51.webp']
palettes=[META['palettes']['world'],META['palettes']['stages']['swe'],META['palettes']['stages']['por']]
cache={};mapping={oldA:aa,oldD:dd}
for label,old,pal in zip(['warm','cold','dry'],old_names,palettes):
 im=Image.open(DIST/old).convert('RGBA')
 for g,id in enumerate(pal):
  if id not in ['norway-spruce','scots-pine']:continue
  for side in (0,1):
   key=(id,side)
   if key not in cache:cache[key]=bake(id,side)
   tile=cache[key];k=2*(g if g<19 else g+1)+side
   im.paste(tile,(k%8*W,k//8*H))
 name,h=save(im,'ph-forest-'+label+'-v110',86);mapping[old]=name
 print(label,'baked',name,flush=True)
META['atlas']=aa;META['atlasSHA256']=ash
# no runtime mesh count, world layout or texture-unit change.
JS=JS[:i]+json.dumps(META,separators=(',',':'))+JS[j:]
for src,dst in mapping.items():JS=JS.replace(src,dst)
(OUT/'candidate.js').write_text(JS);(OUT/'mapping.json').write_text(json.dumps(mapping,indent=2));print(mapping,flush=True)
