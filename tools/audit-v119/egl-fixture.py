#!/usr/bin/env python3
"""Native GLES validation of fully expanded Three.js occlusion variants."""
import ctypes as C, os, pathlib, re, json, struct, time, subprocess, sys
import numpy as np
from PIL import Image,ImageDraw
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LP_NUM_THREADS','2')
os.environ.setdefault('MESA_SHADER_CACHE_DISABLE','true')
ROOT=pathlib.Path(__file__).resolve().parents[1];ASSET=ROOT/'assets/runtime'
W,H=960,540
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2')
I=C.c_int;P=C.c_void_p;U=C.c_uint;F=C.c_float;B=C.c_ubyte
def bind(lib,n,r,args):
 f=getattr(lib,n);f.restype=r;f.argtypes=args;return f
for n,r,a in [('eglGetDisplay',P,[P]),('eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)]),('eglBindAPI',U,[U]),('eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)]),('eglCreatePbufferSurface',P,[P,P,C.POINTER(I)]),('eglCreateContext',P,[P,P,P,C.POINTER(I)]),('eglMakeCurrent',U,[P,P,P,P])]:bind(E,n,r,a)
D=E.eglGetDisplay(None);a=I();b=I();assert E.eglInitialize(D,C.byref(a),C.byref(b));assert E.eglBindAPI(0x30A0)
config=P();cnt=I();attr=(I*15)(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3021,8,0x3038)
assert E.eglChooseConfig(D,attr,C.byref(config),1,C.byref(cnt)) and cnt.value
surf=E.eglCreatePbufferSurface(D,config,(I*5)(0x3057,W,0x3056,H,0x3038));ctx=E.eglCreateContext(D,config,None,(I*3)(0x3098,3,0x3038))
assert E.eglMakeCurrent(D,surf,surf,ctx)
for n,r,a in [
 ('glGetString',C.c_char_p,[U]),('glGetError',U,[]),('glCreateShader',U,[U]),('glShaderSource',None,[U,I,C.POINTER(C.c_char_p),C.POINTER(I)]),
 ('glCompileShader',None,[U]),('glDeleteShader',None,[U]),('glGetShaderiv',None,[U,U,C.POINTER(I)]),('glGetShaderInfoLog',None,[U,I,C.POINTER(I),P]),
 ('glCreateProgram',U,[]),('glDeleteProgram',None,[U]),('glAttachShader',None,[U,U]),('glLinkProgram',None,[U]),('glGetProgramiv',None,[U,U,C.POINTER(I)]),('glGetProgramInfoLog',None,[U,I,C.POINTER(I),P]),('glUseProgram',None,[U]),
 ('glGetUniformLocation',I,[U,C.c_char_p]),('glUniform1f',None,[I,F]),('glUniform1i',None,[I,I]),('glUniform3f',None,[I,F,F,F]),('glUniformMatrix4fv',None,[I,I,B,P]),
 ('glGenVertexArrays',None,[I,C.POINTER(U)]),('glBindVertexArray',None,[U]),('glGenBuffers',None,[I,C.POINTER(U)]),('glBindBuffer',None,[U,U]),('glBufferData',None,[U,C.c_ssize_t,P,U]),
 ('glEnableVertexAttribArray',None,[U]),('glVertexAttribPointer',None,[U,I,U,B,I,P]),('glDrawElements',None,[U,I,U,P]),
 ('glGenTextures',None,[I,C.POINTER(U)]),('glActiveTexture',None,[U]),('glBindTexture',None,[U,U]),('glTexImage2D',None,[U,I,I,I,I,I,U,U,P]),('glTexImage3D',None,[U,I,I,I,I,I,I,U,U,P]),('glTexParameteri',None,[U,U,I]),('glGenerateMipmap',None,[U]),
 ('glViewport',None,[I,I,I,I]),('glClearColor',None,[F,F,F,F]),('glClear',None,[U]),('glEnable',None,[U]),('glDisable',None,[U]),('glBlendFunc',None,[U,U]),('glDepthMask',None,[B]),('glFinish',None,[]),('glReadPixels',None,[I,I,I,I,U,U,P])
 ]:bind(G,n,r,a)
print('renderer',G.glGetString(0x1f02),G.glGetString(0x1f01),flush=True)
def shader(kind,src):
 h=G.glCreateShader(kind);s=C.c_char_p(src.encode());G.glShaderSource(h,1,C.byref(s),None);G.glCompileShader(h);ok=I();G.glGetShaderiv(h,0x8B81,C.byref(ok))
 if not ok.value:
  log=C.create_string_buffer(24000);G.glGetShaderInfoLog(h,len(log),None,log);raise RuntimeError(log.value.decode())
 return h
def program(vs,fs):
 p=G.glCreateProgram()
 for kind,s in [(0x8B31,vs),(0x8B30,fs)]:
  h=shader(kind,s);G.glAttachShader(p,h);G.glDeleteShader(h)
 G.glLinkProgram(p);ok=I();G.glGetProgramiv(p,0x8B82,C.byref(ok))
 if not ok.value:
  log=C.create_string_buffer(24000);G.glGetProgramInfoLog(p,len(log),None,log);raise RuntimeError(log.value.decode())
 return p
def attr(p,n):return G.glGetUniformLocation(p,n.encode())
def uniform(p,n,v):
 if isinstance(v,np.ndarray) and v.shape==(4,4):
  q=np.ascontiguousarray(v.T,dtype=np.float32);G.glUniformMatrix4fv(attr(p,n),1,0,q.ctypes.data)
 elif isinstance(v,(tuple,list,np.ndarray)):G.glUniform3f(attr(p,n),*map(float,v))
 elif isinstance(v,int):G.glUniform1i(attr(p,n),v)
 else:G.glUniform1f(attr(p,n),float(v))

programs=json.loads(pathlib.Path(sys.argv[1]).read_text() if len(sys.argv)>1 else subprocess.check_output(['node','tools/circuit-three-programs.mjs'],cwd=ROOT,text=True))
# GLES 3.1+ program-interface introspection reports which linked stage truly
# uses a sampler (not merely a declaration or a #ifdef inactive uniform).
# Arrays count once per texture element; shared vertex+fragment samplers count
# against both stage limits. No texture memory or FPS claims are inferred.
bind(G,'glGetProgramInterfaceiv',None,[U,U,U,C.POINTER(I)])
bind(G,'glGetProgramResourceiv',None,[U,U,U,I,C.POINTER(U),I,C.POINTER(I),C.POINTER(I)])
bind(G,'glGetProgramResourceName',None,[U,U,U,I,C.POINTER(I),P])
bind(G,'glGetIntegerv',None,[U,C.POINTER(I)])
SAMPLER_TYPES={0x8B5D,0x8B5E,0x8B5F,0x8B60,0x8B61,0x8B62,0x8DC0,0x8DC1,0x8DC2,0x8DC3,0x8DC4,0x8DC5,0x8DC9,0x8DCA,0x8DCB,0x8DCC,0x8DCD,0x8DCE,0x8DCF,0x8DD0,0x8DD1,0x8DD2,0x8DD3,0x8DD4,0x8DD5,0x8DD6,0x8DD7,0x8DD8,0x9108,0x9109,0x910A,0x8D66,0x900C,0x900D,0x900E,0x900F}
def sampler_counts(p):
 interface=0x92E1; count=I();G.glGetProgramInterfaceiv(p,interface,0x92F5,C.byref(count))
 props=(U*4)(0x92FA,0x92FB,0x9306,0x930A); values=(I*4)();v=f=unique=0; names=[]
 for i in range(count.value):
  G.glGetProgramResourceiv(p,interface,i,len(props),props,len(values),None,values)
  typ,size,vertex,fragment=values
  if typ not in SAMPLER_TYPES:continue
  name=C.create_string_buffer(1024);G.glGetProgramResourceName(p,interface,i,len(name),None,name)
  v+=size*bool(vertex);f+=size*bool(fragment);unique+=size
  names.append((name.value.decode(),size,bool(vertex),bool(fragment)))
 return {'vertex':v,'fragment':f,'combined':v+f,'unique':unique,'samplers':names}
budgets=[]
for symbol in [0x8B4C,0x8872,0x8B4D]:
 n=I();G.glGetIntegerv(symbol,C.byref(n));budgets.append(n.value)
print('Native sampler hardware limits (vertex, fragment, combined):',budgets,flush=True)
sampler_records=[]
for q in programs:
 try:
  p=program(q['vertex'],q['fragment']);counts=sampler_counts(p);G.glDeleteProgram(p);sampler_records.append({'name':q['name'],**counts})
  print('Linked:',q['name'],flush=True)
 except RuntimeError as ex:raise RuntimeError(q['name']+': '+str(ex)) from ex
assert G.glGetError()==0
print('Native GLES programs linked:',len(programs),flush=True)
for stage in ['vertex','fragment','combined','unique']:
 worst=max(sampler_records,key=lambda q:q[stage]);print('Peak active samplers ('+stage+'):',json.dumps(worst),flush=True)
