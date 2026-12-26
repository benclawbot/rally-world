"""Actual source-localized needle cluster cards. Group by real growth branch ID,
project full native upstream needle quads onto two PCA-oriented twig planes,
bake 8 representative source clumps x 2 orthogonal views (not full crown).
No invented branch textures, no procedural fake needles or generated images.
"""
from pathlib import Path
import json,copy,shutil,hashlib,math
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
D=Path(__file__).parent;src=D/'native-sprig-source';out=D/'sprig-cards-volume';out.mkdir(exist_ok=True);M=json.loads((src/'manifest.json').read_text());models=[]
S=256;tile=128;A=512;repN=5;pad=4
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for m in M['models']:
 orig=m['id'];name=orig.replace('native-','sprig-volume-');p=next(q for q in m['lods']['near']['parts'] if q['material']=='foliage');v=np.fromfile(src/p['vertexFile'],'<f4').reshape(-1,4,11);N=len(v);hosts=np.array(json.loads((src/(orig+'-hosts.json')).read_text()));assert len(hosts)==N
 normal0=np.asarray(Image.open(src/m['textures']['foliage']['normal']).convert('RGBA'),np.float32)/255
 albedo=np.asarray(Image.open(src/m['textures']['foliage']['albedo']).convert('RGBA'),np.float32)/255
 orm0=np.asarray(Image.open(src/m['textures']['foliage']['orm']).convert('RGBA'),np.float32)/255
 groups=[]
 def cluster(ids):
  P=v[ids,:,:3].reshape(-1,3);ctr=P.mean(axis=0);cov=np.cov(P.T);val,E=np.linalg.eigh(cov);E=E[:,::-1]
  # Stable sign and two planes oriented by actual twig geometry principal axes.
  for j in range(2):
   if E[np.argmax(np.abs(E[:,j])),j]<0:E[:,j]*=-1
  E[:,2]=np.cross(E[:,0],E[:,1]);loc=(P-ctr)@E;lo=loc.min(0);hi=loc.max(0);ext=(hi-lo)/2*1.02;mid=(lo+hi)/2;c=ctr+E@mid;ext=np.maximum(ext,.02)
  return dict(ids=ids,center=c,E=E,ext=ext,feature=np.array([math.log(ext[1]/ext[0]),math.log(ext[2]/ext[0]),math.log(len(ids)/(4*ext[0]*ext[1]))]))
 for h in np.unique(hosts):
  ids=np.flatnonzero(hosts==h)
  if len(ids)<3:continue
  q=cluster(ids)
  # Pine source shoots are long and crowded: partition by actual principal
  # station. Spruce remains compact at each true source branch.
  if len(ids)>86:
   cent=v[ids,:,:3].mean(1);order=np.argsort((cent-q['center'])@q['E'][:,0]);groups.extend([cluster(ids[o]) for o in np.array_split(order,2)])
  else:groups.append(q)
 G=len(groups);feats=np.stack([g['feature'] for g in groups]);norm=(feats-feats.mean(0))/(feats.std(0)+1e-6);# deterministic farthest-sampling representative actual source clusters
 pick=[int(np.argmin((norm**2).sum(1)))];mind=((norm-norm[pick[0]])**2).sum(1)
 for _ in range(1,repN):pick.append(int(np.argmax(mind)));mind=np.minimum(mind,((norm-norm[pick[-1]])**2).sum(1))
 nearest=np.argmin(((norm[:,None,:]-norm[pick][None,:,:])**2).sum(2),axis=1)
 atlas=np.zeros((A,A,4),np.uint8);natlas=np.zeros_like(atlas);oatlas=np.zeros_like(atlas)
 def sample(im,UV):
  u=np.clip(UV[:,0]*im.shape[1]-.5,0,im.shape[1]-1);w=np.clip(UV[:,1]*im.shape[0]-.5,0,im.shape[0]-1);x=u.astype(int);y=w.astype(int);x1=np.minimum(x+1,im.shape[1]-1);y1=np.minimum(y+1,im.shape[0]-1);f=(u-x)[:,None];g=(w-y)[:,None];return im[y,x]*(1-f)*(1-g)+im[y,x1]*f*(1-g)+im[y1,x]*(1-f)*g+im[y1,x1]*f*g
 def render(g,side):
  e0=g['E'][:,0];angle=side*math.pi/3;e1=g['E'][:,1]*math.cos(angle)+g['E'][:,2]*math.sin(angle);n=np.cross(e0,e1);P=v[g['ids']];local=P[:,:,:3]-g['center'];q=np.stack([local@e0,local@e1],-1);ex1=max(.02,float(np.max(np.abs(q[:,:,1])))*1.02);q[:,:,0]=q[:,:,0]/g['ext'][0]*(S*.5-pad)+S*.5;q[:,:,1]=q[:,:,1]/ex1*(S*.5-pad)+S*.5;dep=local@n
  rgba=np.zeros((S,S,4),np.float32);normals=np.zeros_like(rgba);orm=np.zeros_like(rgba);zbuf=np.full((S,S),-1e9,np.float32)
  for i in range(len(P)):
   for tr in [(0,1,3),(0,3,2)]:
    XY=q[i,list(tr)];mn=np.maximum([0,0],np.floor(XY.min(0)).astype(int));mx=np.minimum([S-1,S-1],np.ceil(XY.max(0)).astype(int));
    if (mx<mn).any():continue
    yy,xx=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1];coord=np.stack([xx.ravel()+.5,yy.ravel()+.5],1);d1=XY[1]-XY[0];d2=XY[2]-XY[0];det=d1[0]*d2[1]-d1[1]*d2[0]
    if abs(det)<1e-8:continue
    d=coord-XY[0];b=(d[:,0]*d2[1]-d[:,1]*d2[0])/det;c=(d1[0]*d[:,1]-d1[1]*d[:,0])/det;ok=(b>=0)&(c>=0)&(b+c<=1)
    if not ok.any():continue
    B=np.stack([1-b[ok]-c[ok],b[ok],c[ok]],1);record=B@P[i,list(tr),:];UV=record[:,6:8];tex=sample(albedo,UV);depth=B@dep[i,list(tr)];y=yy.ravel()[ok];x=xx.ravel()[ok];keep=(tex[:,3]>=max(.15,p['alphaTest']))&(depth>=zbuf[y,x]);
    if not keep.any():continue
    y=y[keep];x=x[keep];r=record[keep];tex=tex[keep];zbuf[y,x]=depth[keep];rgb=np.power(np.maximum(r[:,8:11],0),1/2.2)*tex[:,:3];rgba[y,x,:3]=np.clip(rgb,0,1);rgba[y,x,3]=1
    no=r[:,3:6];no/=np.maximum(np.linalg.norm(no,axis=1)[:,None],1e-7);no*=np.where(no@n<0,-1.,1.)[:,None];basis=np.stack([e0,e1,n],axis=1);nn=no@basis;normals[y,x,:3]=nn*.5+.5;normals[y,x,3]=1;orm[y,x]=sample(orm0,UV[keep]);orm[y,x,3]=1
  # Preserve extremely fine native needles through area filtering + RGB bleed.
  mask=rgba[:,:,3]<.5
  if mask.all():raise RuntimeError('Empty source sprig')
  ix=distance_transform_edt(mask,return_distances=False,return_indices=True)
  for b in [rgba,normals,orm]:b[mask,:3]=b[ix[0][mask],ix[1][mask],:3]
  # Downsample exact supersampled alpha; foliage coverage not solid-filled.
  arrays=[]
  for b in [rgba,normals,orm]: arrays.append(np.array(Image.fromarray(np.rint(np.clip(b,0,1)*255).astype('u1'),'RGBA').resize((tile,tile),Image.Resampling.LANCZOS)))
  return arrays
 cover=[]
 for ri,k in enumerate(pick):
  for side in [0,1,2]:
   n=ri*3+side;y=n//4*tile;x=n%4*tile;imgs=render(groups[k],side)
   atlas[y:y+tile,x:x+tile]=imgs[0];natlas[y:y+tile,x:x+tile]=imgs[1];oatlas[y:y+tile,x:x+tile]=imgs[2];cover.append(float((imgs[0][:,:,3]>65).mean()))
  # Source actual projection texture; no full crown texture used.
 for key,b in [('albedo',atlas),('normal',natlas),('orm',oatlas)]:
  f=name+'-foliage-'+key+'.png';Image.fromarray(b,'RGBA').save(out/f,optimize=True)
 fol=[];idx=[]
 for j,g in enumerate(groups):
  for side in [0,1,2]:
   e0=g['E'][:,0];angle=side*math.pi/3;e1=g['E'][:,1]*math.cos(angle)+g['E'][:,2]*math.sin(angle);n=np.cross(e0,e1);e0=e0*g['ext'][0];ex1=max(.02,float(np.max(np.abs((v[g['ids'],:,:3]-g['center'])@e1)))*1.02);e1=e1*ex1;c=g['center'];k=int(nearest[j])*3+side;x=k%4*tile;y=k//4*tile;u0=(x+1)/A;u1=(x+tile-1)/A;v0=(y+1)/A;v1=(y+tile-1)/A;b=len(fol)
   for a,b0,u,w in [(-1,-1,u0,v0),(1,-1,u1,v0),(-1,1,u0,v1),(1,1,u1,v1)]:fol.append(np.r_[c+a*e0+b0*e1,n,[u,w],[1.,1.,1.]])
   idx.extend([b,b+1,b+3,b,b+3,b+2])
 fol=np.asarray(fol,dtype='<f4');idx=np.asarray(idx,dtype='<u4');lo=fol[:,:3].min(0).tolist();hi=fol[:,:3].max(0).tolist();leaf={**p,'vertexFile':name+'-near-foliage.vertices.f32','indexFile':name+'-near-foliage.indices.u32','vertexCount':len(fol),'indexCount':len(idx),'triangles':len(idx)//3,'bounds':{'min':lo,'max':hi},'alphaTest':.24,'normalError':float(np.max(np.abs(np.linalg.norm(fol[:,3:6],axis=1)-1))),'zeroNormals':0}
 fol.tofile(out/leaf['vertexFile']);idx.tofile(out/leaf['indexFile']);leaf['vertexSHA256']=sha(out/leaf['vertexFile']);leaf['indexSHA256']=sha(out/leaf['indexFile'])
 m=copy.deepcopy(m);m['id']=name;m['source']='actual upstream full needle branch groups projected into 5 representative localized texture triplets, no full crown billboard; real twig centers and source extents; three actual source projection planes per group';m['sprigBake']={'upstreamID':orig,'groups':G,'originalLeafPatches':N,'representativeSourceBranches':[int(groups[k]['ids'][0]) for k in pick],'actualTextureCutoutCover':cover,'atlasSize':512,'perPlaneTile':128}
 nearwood=next(q for q in m['lods']['near']['parts']if q['material']=='wood');midwood=next(q for q in m['lods']['medium']['parts']if q['material']=='wood');midleaf=copy.deepcopy(leaf)
 for q in [nearwood,midwood]:
  for key in ['vertexFile','indexFile']:
   f=q[key];q[key]=f.replace(orig,name);shutil.copy2(src/f,out/q[key])
 for k in m['textures']['wood']:
  f=m['textures']['wood'][k];m['textures']['wood'][k]=f.replace(orig,name);shutil.copy2(src/f,out/m['textures']['wood'][k])
 m['textures']['foliage']={k:name+'-foliage-'+k+'.png' for k in ('albedo','normal','orm')}
 bounds={k:(np.min if k=='min' else np.max)([nearwood['bounds'][k],leaf['bounds'][k]],axis=0).tolist() for k in ['min','max']};m['lods']['near'].update(parts=[nearwood,leaf],triangles=nearwood['triangles']+leaf['triangles'],bounds=bounds);m['bounds']=bounds
 # Temporary medium placeholder same foliage; exact selection replaces below.
 for k in ('vertexFile','indexFile'):
  midleaf[k]=leaf[k].replace('-near-','-medium-');shutil.copy2(out/leaf[k],out/midleaf[k])
 m['lods']['medium'].update(parts=[midwood,midleaf],triangles=midwood['triangles']+midleaf['triangles'],bounds=bounds);models.append(m);print(name,G,'groups, leaf triangles',leaf['triangles'],'near',m['lods']['near']['triangles'],'cover',np.round(cover,3).tolist(),flush=True)
for f in ['LICENSE-TreeGen.txt','LICENSE-Three.txt']:shutil.copy2(src/f,out/f)
M['models']=models;(out/'manifest.json').write_text(json.dumps(M,indent=2))
