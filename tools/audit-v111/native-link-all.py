"""Native EGL GLES3 link of every unique real shader pair captured during the
eight-stage and seven-car production entry tests. No mock compilation.
"""
import os,sys,json,ctypes as C,ctypes.util
from pathlib import Path
os.environ.setdefault('EGL_PLATFORM','surfaceless')
egl=C.CDLL(ctypes.util.find_library('EGL'));gl=C.CDLL(ctypes.util.find_library('GLESv2'))
I=C.c_int;U=C.c_uint;P=C.c_void_p;B=C.c_ubyte;S=C.c_char_p;classes={'i':I,'u':U,'p':P,'b':B,'s':S}
def sig(lib,name,ret,types):
 f=getattr(lib,name);f.restype=ret;f.argtypes=[classes[t] for t in types];return f
def eg(n,r,args):return sig(egl,'egl'+n,r,args)
def gf(n,args,ret=None):return sig(gl,'gl'+n,ret,args)
ints=lambda a:(I*len(a))(*a)
d=eg('GetPlatformDisplay',P,'upp')(0x31DD,None,None);assert d
assert eg('Initialize',I,'ppp')(d,None,None);assert eg('BindAPI',I,'u')(0x30a0)
cfg=P();ct=I()
assert eg('ChooseConfig',I,'pppip')(d,ints([0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038]),C.byref(cfg),1,C.byref(ct)) and ct.value
surf=eg('CreatePbufferSurface',P,'ppp')(d,cfg,ints([0x3057,32,0x3056,32,0x3038]));ctx=eg('CreateContext',P,'pppp')(d,cfg,None,ints([0x3098,3,0x3038]));assert surf and ctx and eg('MakeCurrent',I,'pppp')(d,surf,surf,ctx)
renderer=gf('GetString','u',S)(0x1f01).decode();device=gf('GetString','u',S)(0x1f02).decode()
pairs=json.load(open(sys.argv[1]));done=[]
def status(obj,key,f,log):
 v=I();gf(f,'uup')(obj,key,C.byref(v))
 if v.value!=1:
  err=C.create_string_buffer(8192);gf(log,'uipp')(obj,8192,None,err);raise RuntimeError(err.value.decode(errors='replace'))
for digest,stages in pairs:
 prog=gf('CreateProgram','',U)();shaders=[]
 for stage in stages:
  sh=gf('CreateShader','u',U)(stage['type']);text=stage['source'].encode();a=(S*1)(text);gf('ShaderSource','uipp')(sh,1,a,None);gf('CompileShader','u')(sh);status(sh,0x8b81,'GetShaderiv','GetShaderInfoLog');gf('AttachShader','uu')(prog,sh);shaders.append(sh)
 gf('LinkProgram','u')(prog);status(prog,0x8b82,'GetProgramiv','GetProgramInfoLog');assert gf('GetError','',U)()==0
 gf('DeleteProgram','u')(prog)
 for sh in shaders:gf('DeleteShader','u')(sh)
 done.append(digest)
print(json.dumps({'renderer':renderer,'device':device,'uniqueProgramPairs':len(done),'linked':len(done),'errors':0,'allPassed':True,'details':done},indent=2))
