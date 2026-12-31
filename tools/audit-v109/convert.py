"""Convert author-approved Supra GLB to the existing FIRCAR01 stream.
No geometric reconstruction; only rigid axis/origin transform, quantized normals,
per-material packed roles and a UV atlas preserving source images.
"""
from pathlib import Path
import sys, json, struct, io, hashlib, gzip, re
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]; A=ROOT/'dist/assets'; O=A/'supra'; O.mkdir(exist_ok=True)
path=Path(sys.argv[1]); data=path.read_bytes(); assert data[:4]==b'glTF'
n=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+n]); b=data[28+n:]; parents={c:i for i,node in enumerate(j['nodes']) for c in node.get('children',[])}
def ac(i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],k),dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize)).copy()
def wm(i):
 d=j['nodes'][i];m=np.eye(4)
 if 'matrix'in d:m=np.array(d['matrix']).reshape(4,4).T
 else:
  m[:3,:3]=Rotation.from_quat(d.get('rotation',[0,0,0,1])).as_matrix()@np.diag(d.get('scale',[1,1,1]))
  m[:3,3]=d.get('translation',[0,0,0])
 return wm(parents[i])@m if i in parents else m
def srgb(v):
 v=np.clip(np.asarray(v),0,1);return np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)
images={}
for i,m in enumerate(j['materials']):
 p=m['pbrMetallicRoughness'];f=np.array(p.get('baseColorFactor',[1,1,1,1]))
 if 'baseColorTexture' not in p:continue
 v=j['bufferViews'][j['images'][j['textures'][p['baseColorTexture']['index']]['source']]['bufferView']];o=v.get('byteOffset',0)
 im=Image.open(io.BytesIO(b[o:o+v['byteLength']])).convert('RGB')
 if not np.allclose(f[:3],1):
  im=Image.fromarray(np.rint(np.asarray(im)*srgb(f[:3])[None,None,:]).clip(0,255).astype('u1'))
 images[i]=im
entries=[]
# Source nodes preserve hierarchy; parent wheel groups name exact. +Z is rear;
# target +Y is front; X remains right. The rigid rotation is right-handed.
T=np.array([[1,0,0],[0,0,-1],[0,1,0]])
for i,node in enumerate(j['nodes']):
 if 'mesh' not in node:continue
 par=j['nodes'][parents[i]]['name'];M=wm(i)
 for p in j['meshes'][node['mesh']]['primitives']:
  assert p.get('mode',4)==4
  at=p['attributes'];pos=(ac(at['POSITION'])@M[:3,:3].T+M[:3,3])@T.T;nt=ac(at['NORMAL'])@np.linalg.inv(M[:3,:3])@T.T;nt/=np.maximum(1e-8,np.linalg.norm(nt,axis=1)[:,None])
  uv=ac(at['TEXCOORD_0']) if 'TEXCOORD_0'in at else np.zeros((len(pos),2));ix=ac(p['indices']).reshape(-1).astype('u4')
  if np.linalg.det(M[:3,:3])<0:ix=ix.reshape(-1,3)[:,[0,2,1]].reshape(-1)
  m=p['material'];name=j['materials'][m]['name'];entries.append(dict(i=i,par=par,p=pos,n=nt,u=uv,ix=ix,m=m,name=name))
print('bounds before adjustment:')
for d in entries:
 if d['name'] in ('Pneu.001','PAINTMAIN','Spoiler','glass.001','REDLIGHT','XEONEMISSION','Lanterna','DigitalRed','Farol','BrakeDIsk'):
  print(d['par'],d['name'],len(d['ix'])//3,np.round(d['p'].min(0),3),np.round(d['p'].max(0),3))
print("image UV ranges",[(i,float(min(d["u"].min() for d in entries if d["m"]==i)),float(max(d["u"].max() for d in entries if d["m"]==i))) for i in images])
SIZE=4096;PADDING=16
tile={2:(16,16),0:(2096,16),6:(2096,1072),12:(16,2096),25:(1072,2096),28:(2128,2096),29:(2128,2200)}
atlas=Image.new('RGB',(SIZE,SIZE),(16,16,16))
# Wrap gutters (matches GLTF REPEAT sampling); shader maps raw UV with fract.
rects={}
for m,im in images.items():
 x,y=tile[m];w,h=im.size;g=PADDING
 pix=np.asarray(im);padding=np.pad(pix,((g,g),(g,g),(0,0)),mode='wrap')
 atlas.paste(Image.fromarray(padding),(x-g,y-g))
 rects[m]=[(x+.5)/SIZE,(y+.5)/SIZE,(w-1)/SIZE,(h-1)/SIZE]
# Preserve encoded color exactly on desktop, downsample for low preset.
def write_atlas(im,prefix):
 stream=io.BytesIO();im.save(stream,format='WEBP',lossless=True,method=5);payload=stream.getvalue();h=hashlib.sha256(payload).hexdigest();file=prefix+h[:16]+'.webp';(A/file).parent.mkdir(exist_ok=True);(A/file).write_bytes(payload);return dict(file=file,sha=h,bytes=len(payload),size=im.width)
paint=write_atlas(atlas,'supra/author-atlas-')
low=write_atlas(atlas.resize((1024,1024),Image.Resampling.LANCZOS),'low-v69/supra-author-atlas-')
# Rear and front tyres are staggered. Exact per-wheel centres are retained for
# visual pivots, while averaged hub radius/track parameterizes game physics.
wheel={'Circle.003_43':1,'Circle.009_45':2,'Circle.001_58':3,'Circle.005_44':4,'Circle.011_46':2}
tyres={wheel[d['par']]:d['p'] for d in entries if d['name']=='Pneu.001'}
assert len(tyres)==4
centers=np.array([(tyres[i].min(0)+tyres[i].max(0))/2 for i in range(1,5)])
radii=np.array([(tyres[i].max(0)[2]-tyres[i].min(0)[2])/2 for i in range(1,5)])
minz=min(v[:,2].min() for v in tyres.values())
# Grounding only: no dimensional scaling or stance changes.
off=np.array([0,-centers[:,1].mean(),-minz]);centers+=off
dtype=np.dtype([('pos','<f4',(3,)),('norm','<i2',(3,)),('ao','<i2'),('rgb','u1',(3,)),('tag','u1'),('uv','<f4',(2,))])
material_roles={0:23,1:3,2:17,3:1,4:1,5:3,6:24,7:3,8:1,9:3,10:4,11:4,12:25,13:1,14:31,15:3,16:2,17:1,18:30,19:3,20:1,21:3,22:1,23:12,24:1,25:26,26:1,27:2,28:27,29:28,30:1,31:1,32:29,33:1,34:3,35:1,36:12,37:1}
roles={17:2,23:0,24:6,25:12,26:25,27:28,28:29}
vs=[];indices=[[],[]];base=0;ledger=[]
for d in entries:
 m=d['m'];p=d['p']+off;n=d['n'];uv=d['u'];ix=d['ix'];tag=material_roles[m];joint=wheel.get(d['par'],0)
 # Wheel brand graphics have authored white faces; preserve their original
 # colour and all wheel hardware. Transparent cover remains separate.
 factor=j['materials'][m]['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3]
 if m==32:factor=j['materials'][m]['emissiveFactor']
 if m==18:factor=j['materials'][m]['emissiveFactor']
 rgb=np.tile(np.rint(srgb(factor)*255).astype('u1'),(len(p),1))
 if m in images:
  im=np.asarray(images[m]);h,w=im.shape[:2];u=uv%1;rgb=im[np.minimum(h-1,(u[:,1]*h).astype(int)),np.minimum(w-1,(u[:,0]*w).astype(int))]
 assert tag<=31
 # Use raw UVs, with source repeat/clamp handled during atlas sampling.
 v=np.zeros(len(p),dtype);v['pos']=np.round(p*10000)/10000;v['norm']=(np.rint(np.clip(n,-1,1)*1023)*32).astype('i2');v['ao']=int(.93*32767);v['rgb']=rgb;v['tag']=tag+32*joint;v['uv']=np.round(uv*16384)/16384
 indices[int(tag==2)].append(ix+base);vs.append(v);base+=len(v)
 ledger.append({'node':d['i'],'name':d['par'],'material':d['name'],'role':tag,'joint':joint,'triangles':len(ix)//3})
# Byte-equal dedup only, never weld or simplify already-optimized geometry.
v=np.concatenate(vs);opaque=np.concatenate(indices[0]);glass=np.concatenate(indices[1]);ix=np.concatenate([opaque,glass]).astype('<u4')
u,keep,inv=np.unique(v.view('V32'),return_index=True,return_inverse=True);packed=v[keep];ix=inv[ix].astype('<u4')
assert np.array_equal(packed[ix]['tag']%32==2,np.arange(len(ix))>=len(opaque));assert np.isfinite(packed['pos']).all() and np.isfinite(packed['uv']).all()
raw=struct.pack('<8s4I',b'FIRCAR01',len(packed),len(ix),len(opaque),32)+packed.tobytes()+ix.tobytes()
z=gzip.compress(raw,compresslevel=8,mtime=0);sha=hashlib.sha256(z).hexdigest();file='supra/dekztrax34-'+sha[:16]+'.bin.gz';(A/file).write_bytes(z)
bounds=[packed['pos'].min(0).tolist(),packed['pos'].max(0).tolist()]
meta={'id':'supra','file':file,'sha256':sha,'vertices':len(packed),'triangles':len(ix)//3,'paint':paint['file'],'paintSha':paint['sha'],'track':float(np.abs(centers[:,0]).mean()),'half':float(np.abs(centers[:,1]).mean()),'radius':float(radii.mean()),'length':bounds[1][1]-bounds[0][1],'width':bounds[1][0]-bounds[0][0],'height':bounds[1][2]-bounds[0][2],'wheelCenters':centers.tolist(),'wheelRadii':radii.tolist(),'sourceSha256':hashlib.sha256(data).hexdigest()}
result={'source':'Toyota Supra "DEKZTRAX" [34] by TRINIKZ (CC BY-NC 4.0)','meta':meta,'paint':paint,'low':low,'meshBytes':len(z),'atlasRoles':{str(role):rects[m] for role,m in roles.items()},'bounds':bounds,'sourceNodes':ledger,'rigidTransform':T.tolist(),'offset':off.tolist()}
(ROOT/'docs/audit-v109/supra-model.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps({k:v for k,v in result.items() if k!='sourceNodes'},indent=2))
