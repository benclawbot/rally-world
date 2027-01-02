"""Native GLES fixture: execute exact active halfFS from the V143 bundle on
analytic perspective depth for a plane, a real floor/wall corner, and a large
foreground discontinuity. A geometry-independent correctness test complements
the actual WRC native captures; this is NOT a game screenshot/FPS test."""
import os,sys,json,ctypes as C,ctypes.util
from pathlib import Path
import numpy as np
from PIL import Image
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('MESA_SHADER_CACHE_DISABLE','true')
egl=C.CDLL(ctypes.util.find_library('EGL'));gl=C.CDLL(ctypes.util.find_library('GLESv2'))
I=C.c_int;U=C.c_uint;P=C.c_void_p;B=C.c_ubyte;F=C.c_float;S=C.c_char_p;types={'i':I,'u':U,'p':P,'b':B,'f':F,'s':S}
def sig(lib,name,ret,args):
 fn=getattr(lib,name);fn.restype=ret;fn.argtypes=[types[c] for c in args];return fn
def e(name,ret,args):return sig(egl,'egl'+name,ret,args)
def g(name,args,ret=None):return sig(gl,'gl'+name,ret,args)
def ints(a):return (I*len(a))(*a)
W=320;H=200
d=e('GetPlatformDisplay',P,'upp')(0x31DD,None,None);assert d
assert e('Initialize',I,'ppp')(d,None,None);assert e('BindAPI',I,'u')(0x30a0)
cfg=P();ct=I();assert e('ChooseConfig',I,'pppip')(d,ints([0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038]),C.byref(cfg),1,C.byref(ct)) and ct.value
surf=e('CreatePbufferSurface',P,'ppp')(d,cfg,ints([0x3057,W//2,0x3056,H//2,0x3038]))
ctx=e('CreateContext',P,'pppp')(d,cfg,None,ints([0x3098,3,0x3038]));assert ctx and surf and e('MakeCurrent',I,'pppp')(d,surf,surf,ctx)
def compile_shader(kind,src):
 h=g('CreateShader','u',U)(kind);v=S(src.encode());g('ShaderSource','uipp')(h,1,C.byref(v),None);g('CompileShader','u')(h)
 ok=I();g('GetShaderiv','uup')(h,0x8b81,C.byref(ok))
 if not ok.value:
  msg=C.create_string_buffer(4096);g('GetShaderInfoLog','uipp')(h,4096,None,msg);raise RuntimeError(msg.value)
 return h
src=Path(sys.argv[1]).read_text().split('const halfFS=\x60')[1].split('\x60;',1)[0]
vs="""#version 300 es
precision highp float;
out vec2 uv;
void main(){vec2 t=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));uv=t;gl_Position=vec4(t*2.-1.,0.,1.);}
"""
program=g('CreateProgram','',U)()
for kind,shader in [(0x8B31,vs),(0x8B30,src)]:g('AttachShader','uu')(program,compile_shader(kind,shader))
g('LinkProgram','u')(program);ok=I();g('GetProgramiv','uup')(program,0x8b82,C.byref(ok));assert ok.value
g('UseProgram','u')(program);loc=lambda name:g('GetUniformLocation','us',I)(program,name.encode())
vao=U();g('GenVertexArrays','ip')(1,C.byref(vao));g('BindVertexArray','u')(vao.value)
textures=(U*2)();g('GenTextures','ip')(2,textures)
n=.086;f=4096.;scale=1/np.tan(np.pi/6);aspect=W/H
proj=np.array([[scale/aspect,0,0,0],[0,scale,0,0],[0,0,-(f+n)/(f-n),-2*f*n/(f-n)],[0,0,-1,0]],dtype=np.float32)
iv=np.ascontiguousarray(np.linalg.inv(proj).T,dtype=np.float32);pm=np.ascontiguousarray(proj.T)
for name,v in [('rwInv',iv),('rwVP',pm)]:
 g('UniformMatrix4fv','iibp')(loc(name),1,0,v.ctypes.data)
g('Uniform1i','ii')(loc('frameTex'),0);g('Uniform1i','ii')(loc('sceneDepth'),1)
g('Uniform4f','iffff')(loc('rwParams'),1,0,0,0)
g('ActiveTexture','u')(0x84c0);g('BindTexture','uu')(0x0de1,textures[0]);rgba=np.full((H,W,4),255,dtype=np.uint8)
g('TexImage2D','uiiiiiuup')(0x0de1,0,0x8058,W,H,0,0x1908,0x1401,rgba.ctypes.data)
g('TexParameteri','uui')(0x0de1,0x2801,0x2600);g('TexParameteri','uui')(0x0de1,0x2800,0x2600)
g('ActiveTexture','u')(0x84c1);g('BindTexture','uu')(0x0de1,textures[1])
for param,val in [(0x2801,0x2600),(0x2800,0x2600),(0x2802,0x812f),(0x2803,0x812f)]:g('TexParameteri','uui')(0x0de1,param,val)
def run(z):
 depth=np.ascontiguousarray((f/(f-n)-f*n/((f-n)*z)).astype('f4'))
 g('TexImage2D','uiiiiiuup')(0x0de1,0,0x822E,W,H,0,0x1903,0x1406,depth.ctypes.data)
 g('Viewport','iiii')(0,0,W//2,H//2);g('DrawArrays','uii')(4,0,3);g('Finish','')()
 pix=np.empty((H//2,W//2,4),dtype='u1')
 g('ReadPixels','iiiiuup')(0,0,W//2,H//2,0x1908,0x1401,pix.ctypes.data)
 assert g('GetError','',U)()==0
 return pix
flat=run(np.full((H,W),5.,dtype=np.float32))
# Ray floor intersection y=-1.2, front-facing wall z=-6.
y=((np.arange(H)+.5)/H*2-1)/scale
vf=np.full(H,np.inf);np.divide(-1.2,y,out=vf,where=y<0)
corner=np.repeat(np.minimum(vf,6.)[:,None],W,axis=1)
wall=run(corner)
z=np.full((H,W),20.);z[55:145,110:210]=3.;step=run(z)
report={'renderer':g('GetString','u',S)(0x1f01).decode(),'planeMaxAO':int(flat[:,:,3].max()),'cornerMaxAO':int(wall[:,:,3].max()),'cornerNonzeroPixels':int(np.count_nonzero(wall[:,:,3])),'isolatedLargeDepthStepMaxAO':int(step[:,:,3].max())}
assert report['planeMaxAO']<=1,report
assert report['cornerMaxAO']>=25 and report['cornerNonzeroPixels']>=30,report
assert report['isolatedLargeDepthStepMaxAO']<=1,report
print(json.dumps(report,indent=2))
# Visualise AO channel only; it is not an in-game screenshot.
out=Path(sys.argv[2]);Image.fromarray(wall[::-1,:,3]).save(out)
