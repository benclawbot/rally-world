"""Native Mesa GLES shader link and matched night precipitation raster tests. Synthetic uniform replay, not physical PC FPS."""
import sys
import ctypes as C, ctypes.util, os, json, time
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
D=Path(sys.argv[1]);J=json.loads((D/'native-input.json').read_text());W,H=640,360
os.environ.setdefault('EGL_PLATFORM','surfaceless')
egl=C.CDLL(ctypes.util.find_library('EGL'));gl=C.CDLL(ctypes.util.find_library('GLESv2'))
I,U,P,B,F,L,S=C.c_int,C.c_uint,C.c_void_p,C.c_ubyte,C.c_float,C.c_ssize_t,C.c_char_p
types=dict(i=I,u=U,p=P,b=B,f=F,l=L,s=S)
def sig(lib,n,r,args):
 f=getattr(lib,n);f.restype=r;f.argtypes=[types[t] for t in args];return f
def eg(n,r,args):return sig(egl,'egl'+n,r,args)
def gf(n,args,r=None):return sig(gl,'gl'+n,r,args)
ints=lambda xs:(I*len(xs))(*xs)
d=eg('GetPlatformDisplay',P,'upp')(0x31DD,None,None);assert d
assert eg('Initialize',I,'ppp')(d,None,None);assert eg('BindAPI',I,'u')(0x30a0)
cfg=P();ct=I()
assert eg('ChooseConfig',I,'pppip')(d,ints([0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038]),C.byref(cfg),1,C.byref(ct)) and ct.value
surf=eg('CreatePbufferSurface',P,'ppp')(d,cfg,ints([0x3057,W,0x3056,H,0x3038]))
ctx=eg('CreateContext',P,'pppp')(d,cfg,None,ints([0x3098,3,0x3038]))
assert surf and ctx and eg('MakeCurrent',I,'pppp')(d,surf,surf,ctx)
err=gf('GetError','',U); renderer=gf('GetString','u',S)(0x1f01).decode()
def shader(kind,src):
 a=gf('CreateShader','u',U)(kind);s=S(src.encode());gf('ShaderSource','uipp')(a,1,C.byref(s),None);gf('CompileShader','u')(a)
 result=I();gf('GetShaderiv','uup')(a,0x8b81,C.byref(result));m=C.create_string_buffer(8192);gf('GetShaderInfoLog','uipp')(a,8192,None,C.addressof(m));assert result.value,m.value.decode()
 return a
def program(v,f):
 vs,fs=shader(35633,v),shader(35632,f);p=gf('CreateProgram','',U)()
 gf('AttachShader','uu')(p,vs);gf('AttachShader','uu')(p,fs);gf('LinkProgram','u')(p);r=I();gf('GetProgramiv','uup')(p,0x8b82,C.byref(r));log=C.create_string_buffer(8192);gf('GetProgramInfoLog','uipp')(p,8192,None,C.addressof(log));assert r.value,log.value
 return p
programs=[program(x['vs'],x['fs']) for x in J['programs']]
p=programs[0]
vao=U();gf('GenVertexArrays','ip')(1,C.byref(vao));gf('BindVertexArray','u')(vao.value)
def loc(p,n):return gf('GetUniformLocation','us',I)(p,n.encode())
def pixels():
 a=np.empty((H,W,4),dtype='u1');gf('ReadPixels','iiiiuup')(0,0,W,H,0x1908,0x1401,a.ctypes.data);return a[::-1].copy()
gf('Viewport','iiii')(0,0,W,H);gf('ClearColor','ffff')(.026,.039,.056,1.);gf('ClearDepthf','f')(1.)
def clear():
 gf('DepthMask','b')(1);gf('Clear','u')(0x4000|0x100);gf('DepthMask','b')(0)
clear();ref=pixels()
gf('Enable','u')(0x0b71)
def render_new(s):
 clear();gf('Enable','u')(0x0be2);gf('BlendFunc','uu')(0x0302,0x0303);gf('UseProgram','u')(p)
 for name,value in s['u'].items():
  l=loc(p,name)
  if l<0:continue
  if len(value)==16:
   m=np.array(value,dtype='f4');gf('UniformMatrix4fv','iibp')(l,1,0,m.ctypes.data)
  elif len(value)==4:
   if name=='viewportTime':value=[W,H,*value[2:]]
   gf('Uniform4f','iffff')(l,*value)
  else:gf('Uniform2f','iff')(l,*value)
 gf('DrawArraysInstanced','uiii')(5,0,4,s['n']);gf('Finish','')();return pixels()
results={}
for kind in ('rain','snow','dust'):
 a=render_new(J['scenes'][kind+'-off']);b=render_new(J['scenes'][kind+'-forward']);c=render_new(J['scenes'][kind+'-backward'])
 diff=np.max(np.abs(a[:,:,:3].astype('i2')-b[:,:,:3].astype('i2')),axis=2);back=np.max(np.abs(a[:,:,:3].astype('i2')-c[:,:,:3].astype('i2')),axis=2)
 n=int((diff>0).sum());f=float(diff.sum());r=float(back.sum());assert n>5 and f>r*1.4,(kind,n,f,r)
 results[kind]={'changedPixels':n,'forwardRGBPeakDelta':int(diff.max()),'forwardDeltaIntegral':int(f),'awayDeltaIntegral':int(r),'particles':J['scenes'][kind+'-forward']['n']}
 assert err()==0
 if kind=='rain':
  sheet=Image.new('RGB',(W*2,H+25));sheet.paste(Image.fromarray(a),(0,25));sheet.paste(Image.fromarray(b),(W,25));draw=ImageDraw.Draw(sheet);draw.text((10,5),'Headlamps off',fill='white');draw.text((W+10,5),'Headlamps on: precipitation shader in real GLES',fill='white');sheet.save(D/'headlamp-air-night.png')
res=dict(backend=renderer,programsLinked=len(programs),glErrors=0,matchedWeatherPixels=results);print(json.dumps(res,indent=2));(D/'native-results.json').write_text(json.dumps(res,indent=2))
