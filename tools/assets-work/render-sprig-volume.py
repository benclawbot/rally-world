"""Actual generated asset inspection, not game or generated concept imagery.
Draw exported indexed mesh+maps in native GLES3 with neutral direct/fill light.
Texture orientation is the same unflipped GL row convention as upstream.
"""
import ctypes as C,ctypes.util,os,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path(__file__).parent.resolve();assets=D/'sprig-cards-volume'
M=json.loads((assets/'manifest.json').read_text())
W,H=320,280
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
 vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
 vec2 dx=dFdx(UV),dy=dFdy(UV);vec3 px=dFdx(P),py=dFdy(P);
 vec3 T=px*dy.y-py*dx.y,B=py*dx.x-px*dy.x;
 if(dot(T,T)>.00000001&&dot(B,B)>.00000001){
  T=normalize(T-n*dot(T,n));B=normalize(B-n*dot(B,n));
  vec3 nm=texture(normalMap,UV).xyz*2.-1.;n=normalize(mix(n,mat3(T,B,n)*nm,.32));
 }
 vec3 base=pow(max(tex.rgb,vec3(.001)),vec3(2.2))*max(C,vec3(0.));
 vec3 orm=texture(ormMap,UV).rgb;
 vec3 light=normalize(vec3(.37,-.60,.78));
 float key=max(0.,dot(n,light)),hemi=clamp(.5+.5*n.z,0.,1.);
 vec3 fill=mix(vec3(.30,.26,.20),vec3(.67,.73,.81),hemi);
 vec3 col=base*(fill*.86*mix(.55,1.,orm.r)+key*vec3(1.14,1.04,.88));
 // Match the same physical geometry cutouts and color data, no fancy accent.
 pixel=vec4(pow(clamp(col,0.,1.),vec3(1./2.2)),1.);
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
lines=[];images=[]
for m in M['models']:
 for lod in ['near','medium']:
  parts=[(part,np.fromfile(assets/part['vertexFile'],'<f4').reshape(-1,11),np.fromfile(assets/part['indexFile'],'<u4')) for part in m['lods'][lod]['parts']]
  positions=np.concatenate([v[:,:3] for part,v,i in parts])
  vp=camera(positions,m['kind'],-1.14)
  gf('Viewport','iiii')(0,0,W,H);gf('ClearColor','ffff')(.80,.84,.81,1);gf('Clear','u')(0x4100)
  gf('UniformMatrix4fv','iibp')(getloc(p,b'vp'),1,0,vp.ctypes.data)
  for part,v,i in parts:
   for unit,key in enumerate(['albedo','normal','orm']):tex(m['textures'][part['material']][key],unit)
   gf('Uniform1f','if')(getloc(p,b'cutoff'),max(.015,part['alphaTest']))
   gf('BufferData','ulpu')(0x8892,v.nbytes,v.ctypes.data,0x88E4);gf('BufferData','ulpu')(0x8893,i.nbytes,i.ctypes.data,0x88E4)
   gf('DrawElements','uiup')(4,len(i),0x1405,None)
  buf=np.empty((H,W,4),'u1');gf('ReadPixels','iiiiuup')(0,0,W,H,0x1908,0x1401,buf.ctypes.data);assert gf('GetError','',U)()==0
  if lod=='near':images.append(Image.fromarray(buf[::-1],'RGBA').convert('RGB'))
  fg=np.any(np.abs(buf[:,:,:3].astype(float)-np.rint(np.array([.80,.84,.81])*255))>5,axis=2)
  assert fg.sum()>20,(m['id'],lod,fg.sum())
  lines.append(dict(id=m['id'],lod=lod,triangles=m['lods'][lod]['triangles'],foregroundPixels=int(fg.sum())))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
cols=4;rows=math.ceil(len(images)/cols);sheet=Image.new('RGB',(W*cols,(H+42)*rows),(25,30,27));draw=ImageDraw.Draw(sheet)
for i,(m,img) in enumerate(zip(M['models'],images)):
 x=(i%cols)*W;y=(i//cols)*(H+42);sheet.paste(img,(x,y));draw.text((x+8,y+H+4),m['species'],font=font,fill=(232,240,234));draw.text((x+8,y+H+22),f"Actual source mesh · {m['lods']['near']['triangles']:,} triangles",font=small,fill=(178,197,182))
sheet.save(D/'procthree-real-sprig-volume.jpg',quality=92)
result=dict(renderer=renderer,models=len(M['models']),views=len(lines),glErrors=0,scope='actual upstream generated binary geometry and PBR maps in diagnostic native EGL; not live game or physical GPU FPS',measurements=lines)
(D/'sprig-volume-native-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
