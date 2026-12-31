import json,gzip,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt
OUT=Path('tree-patch');BASE=Path('../rally-recovery/.sites-checkout/dist/assets');SRC=Path('../rally-assets')
s=(OUT/'candidate.js').read_text();i=s.index('PROC_META=')+10;j=s.index(';',i);meta=json.loads(s[i:j]);mp=json.loads((OUT/'mapping.json').read_text());rects=np.array(meta['rects']);scale=np.array(meta['scale'])
old_name=meta['mesh'];raw=gzip.decompress((BASE/(old_name+'.gz')).read_bytes());data=np.frombuffer(raw,'<i2').reshape(-1,12)
ferns=json.loads(Path('fern-lods.json').read_text());new=[];offset=0
for m in meta['models']:
 for lod in ['near','medium']:
  q=m['lods'][lod];prev=data[q['first']:q['first']+q['count']]
  if m['id'] in ferns:
   a=np.array(ferns[m['id']][lod]); # preserve authentic authored geometry, normal & UV
   # source white vertex colors, rely on source photos rather than multiplying by old fluorescent green tint.
   prev=np.rint(a*scale).clip(-32767,32767).astype('<i2')
   assert len(a)//3<=450
   z=a[:,:3];q['bounds']=[z.min(0).tolist(),z.max(0).tolist()];q['radius']=float(np.max(np.linalg.norm(z[:,:2],axis=1)));q['count']=len(a)
  q['first']=offset;offset+=len(prev);new.append(prev)
 if m['id'] in ferns:
  near=m['lods']['near'];mid=m['lods']['medium'];lo=min(near['bounds'][0][2],mid['bounds'][0][2]);hi=max(near['bounds'][1][2],mid['bounds'][1][2]);f=m['frame'];f.update(radius=max(near['radius'],mid['radius']),height=hi-lo,center=(hi+lo)/2,minZ=lo,maxZ=hi)
  m.update(sourceID='polyhaven-fern_02_'+('a' if m['id']=='deer-fern' else 'd'),sourceFolder='fern_02_source',colorTarget=[73,94,51],albedoGain=[1,1,1])
arr=np.concatenate(new);payload=arr.astype('<i2').tobytes();gz=gzip.compress(payload,compresslevel=9,mtime=0);digest=hashlib.sha256(gz).hexdigest();nm='ph-mesh-v110-'+digest[:16]+'.raw';(OUT/(nm+'.gz')).write_bytes(gz)
meta.update(mesh=nm,vertices=len(arr),packedSHA256=hashlib.sha256(payload).hexdigest(),compressedSHA256=digest)
atlas=Image.open(OUT/meta['atlas']).convert('RGBA');detailfile=mp['proc-detail-v84-82354084ad3b815f.webp'];detail=Image.open(OUT/detailfile).convert('RGBA')
d=Image.open(SRC/'fern_02_diff_2k.jpg').convert('RGBA');d.putalpha(Image.open(SRC/'fern_02_alpha_2k.jpg').convert('L'));n=np.array(Image.open(SRC/'fern_02_nor_gl_2k.jpg').convert('RGB'));arm=np.array(Image.open(SRC/'fern_02_arm_2k.jpg').convert('RGB'));normal=Image.fromarray(np.dstack((n[:,:,:2],arm[:,:,0],arm[:,:,1])))
for idx in (9,10):
 x,y,w,h=rects[idx];box=tuple(round(v*atlas.width) for v in (x,y,x+w,y+h));sz=(box[2]-box[0],box[3]-box[1]);atlas.paste(d.resize(sz,Image.Resampling.LANCZOS),box[:2]);detail.paste(normal.resize((round(sz[0]/2),round(sz[1]/2)),Image.Resampling.LANCZOS),(round(box[0]/2),round(box[1]/2)))
def save(im,stem,quality):
 p=OUT/(stem+'.webp');im.save(p,'WEBP',quality=quality,method=4,exact=True);h=hashlib.sha256(p.read_bytes()).hexdigest();q=OUT/(stem+'-'+h[:16]+'.webp');p.rename(q);return q.name,h
aa,ash=save(atlas,'ph-flora-ferns-v110',91);dd,dsh=save(detail,'ph-detail-ferns-v110',90)
s=s.replace(meta['atlas'],aa).replace(detailfile,dd).replace(old_name,nm);meta.update(atlas=aa,atlasSHA256=ash);mp['proc-flora-v84-9609e4cf00c266dd.webp']=aa;mp['proc-detail-v84-82354084ad3b815f.webp']=dd;mp[old_name+'.gz']=nm+'.gz'
# source actual mesh projection, alpha cutout raster, same actual material
T=np.asarray(d).astype('f4')/255
def raster(model,profile='tree',size=(240,336)):
 W,H=size;v=np.array(ferns[model]['medium']).reshape(-1,3,12);M=next(m for m in meta['models'] if m['id']==model);f=M['frame']
 # fit authentic low arcuate frond into existing dimensions; for tufts
 # match runtime fit(heightFactor=.55,widthFactor=.95).
 if profile=='tree':
  x=v[:,:,0]/f['radius']*(W*.488)+W*.5;y=(v[:,:,2]-f['center'])/f['height']*(H*.976)+H*.5
 else:
  x=v[:,:,0]/f['radius']*(.95*.64*W)+W*.5;y=H-v[:,:,2]/f['height']*(.55*H)
 dep=v[:,:,1];buf=np.zeros((H,W,4),'f4');zbuf=np.full((H,W),-1e9,'f4')
 for k,a in enumerate(v):
  p=np.stack([x[k],y[k]],1);mn=np.maximum([0,0],np.floor(p.min(0)).astype(int));mx=np.minimum([W-1,H-1],np.ceil(p.max(0)).astype(int))
  if (mx<mn).any():continue
  yy,xx=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1];P=np.stack([xx.ravel()+.5,yy.ravel()+.5],1)-p[0];a1=p[1]-p[0];b1=p[2]-p[0];det=a1[0]*b1[1]-a1[1]*b1[0]
  if abs(det)<1e-8:continue
  u=(P[:,0]*b1[1]-P[:,1]*b1[0])/det;w=(a1[0]*P[:,1]-a1[1]*P[:,0])/det;ok=(u>=0)&(w>=0)&(u+w<=1)
  if not ok.any():continue
  B=np.stack([1-u[ok]-w[ok],u[ok],w[ok]],1);z=B@dep[k];Y=yy.ravel()[ok];X=xx.ravel()[ok];uv=np.clip(B@a[:,6:8],0,1);px=np.minimum((uv[:,0]*T.shape[1]).astype(int),T.shape[1]-1);py=np.minimum((uv[:,1]*T.shape[0]).astype(int),T.shape[0]-1);c=T[py,px];sel=(c[:,3]>.30)&(z>zbuf[Y,X])
  if not sel.any():continue
  Y=Y[sel];X=X[sel];zbuf[Y,X]=z[sel];buf[Y,X]=c[sel]
 q=np.rint(buf*255).astype(np.uint8);m=q[:,:,3]<3
 if m.any() and (~m).any():
  ix=distance_transform_edt(m,return_distances=False,return_indices=True);q[m,:3]=q[ix[0][m],ix[1][m],:3]
 return Image.fromarray(q,'RGBA')
for old,pal in [('proc-forest-warm-v84-ccee7b8c0e1efec0.webp',meta['palettes']['world']),('proc-forest-cold-v84-f1636cb35fb2745c.webp',meta['palettes']['stages']['swe']),('proc-forest-dry-v84-10e6f1bc3e982a51.webp',meta['palettes']['stages']['por'])]:
 n=mp[old];im=Image.open(OUT/n).convert('RGBA');changed=False
 for g,id in enumerate(pal):
  if id not in ferns:continue
  a=raster(id)
  for side in (0,1):
   k=2*g+side;im.paste(a if side==0 else a.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(k%8*240,k//8*336))
  changed=True
 if changed:
  q,_=save(im,n.split('-v110')[0]+'-ferns-v110',87);s=s.replace(n,q);mp[old]=q
oldV='proc-verge-v84-f91178be29047f0f.webp';im=Image.open(BASE/oldV).convert('RGBA')
for k,id in enumerate(meta['palettes']['tufts']):
 if id in ferns:im.paste(raster(id,'tuft',(192,192)),(k%4*192,k//4*192))
v,_=save(im,'ph-verge-ferns-v110',91);mp[oldV]=v;s=s.replace(oldV,v)
# Runtime tree-fitted and ground fern silhouettes have lower natural frond arches.
s=s.replace('isFern?.95:1,widthFactor=isGrass?.72:isFern?.78','isFern?.55:1,widthFactor=isGrass?.72:isFern?.95')
# avoid old overbright blade ambient addition; authentic diffuse/normal already
# captures leaf and stem hue. Keep air/weather/global lighting intact.
s=s.replace('flux+=ambientLight*(.11+.085*max(0.,normal.z));c*=vec3(1.08,1.07,1.015);','flux+=ambientLight*(.055+.045*max(0.,normal.z));c*=vec3(.98,.95,.99);')
s=s.replace('float lam=.11+.085*max(0.,n.z);flux+=ambientLight*lam*blade;c*=mix(vec3(1.),vec3(1.09,1.085,1.015),blade);','float lam=.055+.045*max(0.,n.z);flux+=ambientLight*lam*blade;c*=mix(vec3(1.),vec3(.98,.95,.99),blade);')
i=s.index('PROC_META=')+10;j=s.index(';',i);s=s[:i]+json.dumps(meta,separators=(',',':'))+s[j:]
(OUT/'candidate-final-tree.js').write_text(s);(OUT/'mapping-final.json').write_text(json.dumps(mp,indent=2));print(mp,flush=True)
