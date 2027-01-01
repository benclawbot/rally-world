import json,numpy as np,base64,hashlib
from PIL import Image
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
from pathlib import Path
p=Path('source');meta=json.load(open(p/'mountainside_1k.gltf')); b=(p/'mountainside.bin').read_bytes();data=[]
for i,v in enumerate(meta['bufferViews']):data.append(np.frombuffer(b,dtype=np.float32 if i<3 else np.uint32,offset=v['byteOffset'],count=v['byteLength']//4).reshape(-1,[3,3,2,3][i]))
p0,n0,uv0,faces=data
# Preserve shape and UV chart seams: voxel-cluster together only neighbors whose UVs/normals match.
features=np.concatenate((np.floor(p0/.085),np.floor(uv0*128),np.floor(n0*4)),axis=1).astype('i4');_,ix,rev=np.unique(features,axis=0,return_index=True,return_inverse=True);print('unique',len(ix));f=rev[faces];valid=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f=f[valid];_,keep=np.unique(np.sort(f,axis=1),axis=0,return_index=True);f=f[np.sort(keep)];print('faces',len(f))
# Choose coarser voxel threshold only when needed: original 153472 triangle geometry.
print('verts',len(ix))
# Read Blender QEM-decimated UV-preserving export.
m=json.load(open('source/scan-low.gltf'));b=Path('source/scan-low.bin').read_bytes();a=[]
for i,v in enumerate(m['bufferViews']):a.append(np.frombuffer(b,dtype=np.float32 if i<3 else np.uint16,offset=v['byteOffset'],count=v['byteLength']//(4 if i<3 else 2)).reshape(-1,[3,3,2,3][i]))
p,n,uv,f=a; r=np.array(json.load(open('source/course.json'))['road']);v=np.fromfile('source/earth.raw',dtype='f4').reshape(-1,12);g=v[v[:,11]==2,:3];uu,ii=np.unique(g[:,:2],axis=0,return_index=True);h=LinearNDInterpolator(uu,g[ii,2]);
s=528; d=-11; c=r[s+50];t=np.array([np.sin(c[3]),np.cos(c[3])]);side=np.array([np.cos(c[3]),-np.sin(c[3])]);back=np.sign(d)*side;root=c[:2]+side*d;rootz=float(h(root).item());
# Orient source face (+Z) toward road. Rotate the face back into existing hillside. The scan's rock face central geometry, normals, and UV survive; only edges tuck into ground.
ang=np.deg2rad(42); a0=np.array([*t,0]);a1=np.array([*(back*np.sin(ang)),np.cos(ang)]);a2=np.array([*(-back*np.cos(ang)),np.sin(ang)]); M=np.vstack((a0,a1,a2));
if np.linalg.det(M)<0:a0=-a0;M=np.vstack((a0,a1,a2));
center=np.array([0,4.6,-1.4]);scale=.85;q=(p-center)@M*scale+np.r_[root,rootz+1.2];normal=n@M
# Weld original geometric positions for boundary detection (UV chart seams are not open edges).
_,_,j=np.unique(np.round(p*10000).astype('i4'),axis=0,return_index=True,return_inverse=True);edges=np.sort(j[f[:,[0,1,1,2,2,0]]].reshape(-1,2),axis=1);ed,counts=np.unique(edges,axis=0,return_counts=True);boundary=np.isin(j,np.unique(ed[counts==1]));ground=h(q[:,:2]);assert np.all(np.isfinite(ground));nearest,near=cKDTree(p[boundary]).query(p);delta=np.minimum(0,ground[boundary]-q[boundary,2]-.16);weight=np.clip(1-nearest/1.1,0,1)**2;q[:,2]+=delta[near]*weight
print('boundary vertices',boundary.sum(),'max exposed',np.max(q[boundary,2]-ground[boundary]),'visible vertices',np.sum(q[:,2]>ground+.01),'height',q[:,2].min(),q[:,2].max(),'root',root,rootz)
print('road min separation',cKDTree(r[:,:2]).query(q[:,:2])[0].min()); assert cKDTree(r[:,:2]).query(q[:,:2])[0].min()>6
# Select diffuse texture, retain original UV, bake mild same-source cavity AO.
im=Image.open('source/mountainside_diff_1k.jpg').convert('RGB').resize((512,512),Image.Resampling.LANCZOS);arm=Image.open('source/mountainside_arm_1k.jpg').convert('RGB').resize((512,512),Image.Resampling.LANCZOS);rgb=np.array(im,dtype='f4')*(.82+.18*np.array(arm,dtype='f4')[:,:,:1]/255);pic=Image.fromarray(np.rint(rgb).clip(0,255).astype('u1')).quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);pal=bytes(pic.getpalette());tex=pal+pic.tobytes();verts=np.c_[q,normal,uv].astype('<f4').tobytes();idx=f.astype('<u2').tobytes();
for name,d in [('verts',verts),('idx',idx),('tex',tex)]: Path(name+'.b64').write_bytes(base64.b64encode(d));print(name,len(d),hashlib.sha256(d).hexdigest())
Path('mesh-meta.json').write_text(json.dumps({'vertices':len(p),'triangles':len(f),'root':[float(root[0]),float(root[1]),rootz],'roadAnchor':s,'minRoadSeparation':float(cKDTree(r[:,:2]).query(q[:,:2])[0].min()),'visibleVertices':int(np.sum(q[:,2]>ground+.01)),'boundaryVertices':int(boundary.sum()),'maxBoundaryExposure':float(np.max(q[boundary,2]-ground[boundary]))}))
