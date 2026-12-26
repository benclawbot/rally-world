"""Actual generated asset inspection, not game or generated concept imagery.
Draw exported indexed mesh+maps in native GLES3 with neutral direct/fill light.
Texture orientation is the same unflipped GL row convention as upstream.
"""
import ctypes as C,ctypes.util,os,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).parent.resolve();assets=D/'regional-final'
M=json.loads((assets/'manifest.json').read_text())
W,H=640,896
os.environ['EGL_PLATFORM']='surfaceless'
egl=C.CDLL(ctypes.util.find_library('EGL'));gl=C.CDLL(ctypes.util.find_library('GLESv2'))
I=C.c_int;U=C.c_uint;P=C.c_void_p;B=C.c_ubyte;F=C.c_float;S=C.c_char_p
types={'i':I,'u':U,'p':P,'b':B,'f':F,'s':S,'l':C.c_ssize_t}
def sig(lib,name,ret,args):
 f=getattr(lib,name);f.restype=ret;f.argtypes=[types[k] for k in args];return f
def eg(n,r,a):return sig(egl,'egl'+n,r,a)
def gf(n,a,r=None):return sig(gl,'gl'+n,r,a)
def ints(a):return (I*len(a))(*a)
d=eg('GetPlatformDisplay',P,'upp')(0x31DD,None,None);assert d
assert eg('Initialize',I,'ppp')(d,None,None);assert eg('BindAPI',I,'u')(0x30a0)
cfg=P();ct=I();assert eg('ChooseConfig',I,'pppip')(d,ints([0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038]),C.byref(cfg),1,C.byref(ct)) and ct.value
surf=eg('CreatePbufferSurface',P,'ppp')(d,cfg,ints([0x3057,W,0x3056,H,0x3038]));ctx=eg('CreateContext',P,'pppp')(d,cfg,None,ints([0x3098,3,0x3038]));assert surf and ctx and eg('MakeCurrent',I,'pppp')(d,surf,surf,ctx)
renderer=gf('GetString','u',S)(0x1f01).decode()
vs="""#version 300 es
precision highp float;layout(location=0)in vec3 pos;layout(location=1)in vec3 normal;layout(location=2)in vec2 uv;layout(location=3)in vec3 color;
uniform mat4 vp;out vec3 P,N,C;out vec2 UV;
void main(){P=pos;N=normal;C=color;UV=uv;gl_Position=vp*vec4(pos,1.);}
"""
fs="""#version 300 es
precision highp float;
in vec3 P,N,C;in vec2 UV;out vec4 pixel;
uniform sampler2D albedo,normalMap,ormMap;uniform float cutoff;
void main(){
 vec4 tex=texture(albedo,UV);if(tex.a<cutoff)discard;
 // Match existing Rally forest atlas bake: no hard directional studio
 // lighting, preserve dynamically relit leaf color and actual alpha mask.
 vec3 c=pow(max(C,vec3(0.)),vec3(1./2.2))*tex.rgb;
 float lit=.89+.17*abs(normalize(N).z);
 pixel=vec4(clamp(c*lit,0.,1.),tex.a);
}
"""
def compile_shader(src,k):
 h=gf('CreateShader','u',U)(k);p=S(src.encode());gf('ShaderSource','uipp')(h,1,C.byref(p),None)
 gf('CompileShader','u')(h);status=I();gf('GetShaderiv','uup')(h,0x8b81,C.byref(status))
 if not status.value:
  msg=C.create_string_buffer(8192);gf('GetShaderInfoLog','uipp')(h,8192,None,msg);raise RuntimeError(msg.value.decode())
 return h
p=gf('CreateProgram','',U)();a=compile_shader(vs,0x8B31);b=compile_shader(fs,0x8B30)
for q in (a,b):gf('AttachShader','uu')(p,q)
gf('LinkProgram','u')(p);status=I();gf('GetProgramiv','uup')(p,0x8b82,C.byref(status));assert status.value
gf('UseProgram','u')(p);getloc=gf('GetUniformLocation','us',I)
for i,n in enumerate(['albedo','normalMap','ormMap']):gf('Uniform1i','ii')(getloc(p,n.encode()),i)
gf('Enable','u')(0x0B71)
gf('Disable','u')(0x0B44)
vao=U();gf('GenVertexArrays','ip')(1,C.byref(vao));gf('BindVertexArray','u')(vao)
vbo=U();ibo=U();gf('GenBuffers','ip')(1,C.byref(vbo));gf('GenBuffers','ip')(1,C.byref(ibo));gf('BindBuffer','uu')(0x8892,vbo);gf('BindBuffer','uu')(0x8893,ibo)
for i,n,off in [(0,3,0),(1,3,12),(2,2,24),(3,3,32)]:
 gf('EnableVertexAttribArray','u')(i);gf('VertexAttribPointer','uiubip')(i,n,0x1406,0,44,off)
textures={}
def tex(fn,unit):
 if fn not in textures:
  img=np.ascontiguousarray(np.asarray(Image.open(assets/fn).convert('RGBA')))
  t=U();gf('GenTextures','ip')(1,C.byref(t));gf('ActiveTexture','u')(0x84C0+unit);gf('BindTexture','uu')(0x0DE1,t)
  gf('TexImage2D','uiiiiiuup')(0x0DE1,0,0x8058,img.shape[1],img.shape[0],0,0x1908,0x1401,img.ctypes.data)
  for k,v in [(0x2801,0x2703),(0x2800,0x2601),(0x2802,0x2901),(0x2803,0x2901)]:gf('TexParameteri','uui')(0x0DE1,k,v)
  gf('GenerateMipmap','u')(0x0DE1);textures[fn]=t
 else:
  gf('ActiveTexture','u')(0x84C0+unit);gf('BindTexture','uu')(0x0DE1,textures[fn])
def camera(positions,kind,az):
 mn=positions.min(axis=0);mx=positions.max(axis=0);ctr=(mn+mx)/2
 elev=.23 if kind=='tree' else .62
 eye=np.array([math.cos(az),math.sin(az),elev]);eye=eye/np.linalg.norm(eye)
 right=np.cross([0,0,1],eye);right=right/np.linalg.norm(right);up=np.cross(eye,right)
 V=np.eye(4);V[:3,:3]=np.asarray([right,up,eye]);V[:3,3]=-V[:3,:3]@ctr
 q=(V[:3,:3]@positions.T).T+V[:3,3]
 # Actual same bounding volume fit, no model-specific optical distortion.
 lo=q.min(axis=0);hi=q.max(axis=0);cen=(lo+hi)/2
 halfx=max((hi[0]-lo[0])/2,.001)*1.11
 halfy=max((hi[1]-lo[1])/2,.001)*1.11
 halfx=max(halfx,halfy*W/H);halfy=max(halfy,halfx*H/W)
 halfz=max(hi[2]-lo[2],.05)
 O=np.eye(4);O[0,0]=1/halfx;O[1,1]=1/halfy;O[2,2]=-1/halfz;O[0,3]=-cen[0]/halfx;O[1,3]=-cen[1]/halfy;O[2,3]=cen[2]/halfz
 return np.ascontiguousarray((O@V).T,dtype='<f4')
from scipy.ndimage import distance_transform_edt
destination=D/'regional-impostors';destination.mkdir(exist_ok=True)
results=[]
for wanted in ['english-oak', 'european-rowan', 'italian-stone-pine', 'mediterranean-olive', 'winter-birch', 'mountain-pine', 'alpine-spruce', 'norway-spruce-compact', 'scots-pine-compact', 'silver-birch-compact']:
 m=next(q for q in M['models'] if q['id']==wanted)
 lodparts={}
 for lod in ['near','medium']:
  lodparts[lod]=[(part,np.fromfile(assets/part['vertexFile'],'<f4').reshape(-1,11),np.fromfile(assets/part['indexFile'],'<u4')) for part in m['lods'][lod]['parts']]
 positions=np.concatenate([v[:,:3] for parts in lodparts.values() for part,v,i in parts])
 r=float(np.linalg.norm(positions[:,:2],axis=1).max());minZ=float(positions[:,2].min());maxZ=float(positions[:,2].max());h=maxZ-minZ;center=(minZ+maxZ)/2
 entry=dict(id=wanted,radius=r,height=h,center=center,minZ=minZ,maxZ=maxZ,views=[])
 for side in [0,1]:
  angle=side*math.pi/2
  right=np.array([math.cos(angle),math.sin(angle),0.]);direction=np.array([-math.sin(angle),math.cos(angle),0.]);up=np.array([0.,0.,1.])
  mat=np.eye(4);mat[:3,:3]=np.stack([right*.976/r,up*2*.976/h,-direction*.8/max(r,1e-6)]);mat[1,3]=-center*2*.976/h
  vp=np.ascontiguousarray(mat.T,dtype='<f4')
  fog={}
  for lod,parts in lodparts.items():
   gf('Viewport','iiii')(0,0,W,H);gf('ClearColor','ffff')(0,0,0,0);gf('Clear','u')(0x4100)
   gf('UniformMatrix4fv','iibp')(getloc(p,b'vp'),1,0,vp.ctypes.data)
   for part,v,i in parts:
    for unit,key in enumerate(['albedo','normal','orm']):tex(m['textures'][part['material']][key],unit)
    gf('Uniform1f','if')(getloc(p,b'cutoff'),max(.015,part['alphaTest']))
    gf('BufferData','ulpu')(0x8892,v.nbytes,v.ctypes.data,0x88E4);gf('BufferData','ulpu')(0x8893,i.nbytes,i.ctypes.data,0x88E4)
    gf('DrawElements','uiup')(4,len(i),0x1405,None)
   buf=np.empty((H,W,4),'u1');gf('ReadPixels','iiiiuup')(0,0,W,H,0x1908,0x1401,buf.ctypes.data);assert gf('GetError','',U)()==0
   fog[lod]=buf[:,:,3]>79
   mask=buf[:,:,3]<3
   if mask.any():
    ids=distance_transform_edt(mask,return_distances=False,return_indices=True);buf[mask,:3]=buf[ids[0][mask],ids[1][mask],:3]
   name=f'{wanted}-{lod}-side{side}.png'
   # Preserve original Rally native Baker's OpenGL row convention: row0 ground.
   Image.fromarray(buf,'RGBA').save(destination/name,optimize=True)
   entry['views'].append(dict(side=side,lod=lod,file=name,coverage=float(fog[lod].mean()),width=W,height=H))
  union=fog['near']|fog['medium'];iou=float((fog['near']&fog['medium']).sum()/max(1,union.sum()))
  entry['views'][-1]['nearMediumAlphaIoU']=iou
 results.append(entry)
out=dict(source='exact selected runtime vegetation mesh and PBR atlas, native EGL no substitute geometry or generated concept',coordinateConvention='PNG row0 ground, raw GL y increasing; straight camera negative Y then positive X; radius,height,center world metres fit to source geometry; no additional lighting beyond mild normal-z bake matching previous Rally atlas',renderer=renderer,models=results,glErrors=0)
(destination/'manifest.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
