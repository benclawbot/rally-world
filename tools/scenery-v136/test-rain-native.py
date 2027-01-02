import ctypes as C,json,os
os.environ['EGL_PLATFORM']='surfaceless'
os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2')
P=C.c_void_p;I=C.c_int;U=C.c_uint;F=C.c_float;B=C.c_char_p
def f(lib,name,ret,*args):
 fn=getattr(lib,name);fn.restype=ret;fn.argtypes=args;return fn
def egl(n,r,*a):return f(E,'egl'+n,r,*a)
def gl(n,r,*a):return f(G,'gl'+n,r,*a)
d=egl('GetDisplay',P,P)(None);a=I();b=I();assert egl('Initialize',U,P,P,P)(d,C.byref(a),C.byref(b))
assert egl('BindAPI',U,U)(0x30A0)
attr=(I*15)(0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3033,1,0x3040,0x40,0x3038,0,0)
cfg=P();n=I();assert egl('ChooseConfig',U,P,P,P,I,P)(d,attr,C.byref(cfg),1,C.byref(n)) and n.value
surf=egl('CreatePbufferSurface',P,P,P,P)(d,cfg,(I*5)(0x3057,640,0x3056,480,0x3038))
ctx=egl('CreateContext',P,P,P,P,P)(d,cfg,None,(I*3)(0x3098,3,0x3038))
assert egl('MakeCurrent',U,P,P,P,P)(d,surf,surf,ctx)
print(gl('GetString',B,U)(0x1F02),gl('GetString',B,U)(0x1F01))
def shader(kind,s):
 sh=gl('CreateShader',U,U)(kind);c=B(s.encode());gl('ShaderSource',None,U,I,P,P)(sh,1,C.byref(c),None);gl('CompileShader',None,U)(sh)
 ok=I();gl('GetShaderiv',None,U,U,P)(sh,0x8B81,C.byref(ok))
 if not ok.value:
  log=C.create_string_buffer(20000);gl('GetShaderInfoLog',None,U,I,P,P)(sh,20000,None,log);raise RuntimeError(log.value)
 return sh
def program(vs,fs):
 p=gl('CreateProgram',U)()
 for k,s in [(0x8B31,vs),(0x8B30,fs)]:gl('AttachShader',None,U,U)(p,shader(k,s))
 gl('LinkProgram',None,U)(p);ok=I();gl('GetProgramiv',None,U,U,P)(p,0x8B82,C.byref(ok))
 if not ok.value:
  log=C.create_string_buffer(20000);gl('GetProgramInfoLog',None,U,I,P,P)(p,20000,None,log);raise RuntimeError(log.value)
 return p
programs={}
for name,(vs,fs) in json.load(open('shaders.json')).items():
 programs[name]=program(vs,fs);print('Linked',name)
p=programs['air0']
gl('UseProgram',None,U)(p)
def loc(n):return gl('GetUniformLocation',I,U,B)(p,n.encode())
def vec4(n,*a):gl('Uniform4f',None,I,F,F,F,F)(loc(n),*a)
mat=(F*16)(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1)
for name in ['vp','prevVP']:gl('UniformMatrix4fv',None,I,I,U,P)(loc(name),1,0,mat)
vec4('airCounts',1,0,0,1);vec4('viewportTime',640,480,1/60,0);vec4('rwWxLampPos',0,0,0,0)
vao=U();gl('GenVertexArrays',None,I,P)(1,C.byref(vao));gl('BindVertexArray',None,U)(vao)
buf=U();gl('GenBuffers',None,I,P)(1,C.byref(buf));gl('BindBuffer',None,U,U)(0x8892,buf)
drop=(F*8)(0,0,0,3.2,20,-30,-9,1);gl('BufferData',None,U,C.c_ssize_t,P,U)(0x8892,C.sizeof(drop),drop,0x88E4)
for j in range(2):
 gl('EnableVertexAttribArray',None,U)(j);gl('VertexAttribPointer',None,U,I,U,U,I,P)(j,4,0x1406,0,32,P(j*16));gl('VertexAttribDivisor',None,U,U)(j,1)
gl('Viewport',None,I,I,I,I)(0,0,640,480);gl('ClearColor',None,F,F,F,F)(0,0,0,0);gl('Clear',None,U)(0x4000)
gl('DrawArraysInstanced',None,U,I,I,I)(5,0,4,1)
pixels=(C.c_ubyte*(640*480*4))();gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,640,480,0x1908,0x1401,pixels)
xs=[];ys=[]
for y in range(480):
 for x in range(640):
  if pixels[(y*640+x)*4+3]>3:xs.append(x);ys.append(y)
assert xs and max(xs)-min(xs)<=6 and max(ys)-min(ys)<=6
print('Native round drop raster',len(xs),max(xs)-min(xs)+1,max(ys)-min(ys)+1,'GL error',gl('GetError',U)())
# Actual compiled WRC glass shader, synthetic exterior and water atlas.
# Verify a wet atlas now changes output and dry output is identical, with
# no need to run a browser; this is a shader test, not an in-game screenshot.
from PIL import Image
def texture(unit,w,h,bytes_):
 tex=U();gl('GenTextures',None,I,P)(1,C.byref(tex));gl('ActiveTexture',None,U)(0x84C0+unit);gl('BindTexture',None,U,U)(0x0DE1,tex)
 for pname,param in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:gl('TexParameteri',None,U,U,I)(0x0DE1,pname,param)
 img=(C.c_ubyte*len(bytes_)).from_buffer_copy(bytes_)
 gl('TexImage2D',None,U,I,I,I,I,I,U,U,P)(0x0DE1,0,0x1908,w,h,0,0x1908,0x1401,img)
img=bytearray()
for y in range(128):
 for x in range(128):
  br=(x*3+y*2)%170+25;img.extend((br,int(br*.88),int(br*.75),255))
texture(0,128,128,img);texture(1,1,1,bytes([128,128,128,255]))
# 24 synthetic point-bead shapes with integrated radial signed normals.
atlas=bytearray()
import math
for y in range(128):
 for x in range(384):
  # 4x6 local cells cover atlas; each cell has one round synthetic bead.
  qx=((x%64)-31.5)/13;qy=((y%32)-15.5)/11;rr=qx*qx+qy*qy
  if rr>=1:atlas.extend((128,128,0,0))
  else:
   a=.8*(.6+.4*min(1,(1-rr)/.266));atlas.extend((int(127.5+127.5*a*qx),int(127.5+127.5*a*qy),int(255*math.sqrt(1-rr)*a),int(255*a)))
texture(2,384,128,atlas);texture(3,1,1,bytes([0,0,0,0]));
def render(glassProgram,wet):
 global p
 p=glassProgram;gl('UseProgram',None,U)(p)
 # View rays: local origin at driver eye, normalized rays hit windshield
 # at positive Y; fake matrix is appropriate for controlled shader fixture.
 inv=(F*16)(1.04,0,0,0,0,0,.74,0,0,0,0,0,0,2.7,0,1)
 gl('UniformMatrix4fv',None,I,I,U,P)(loc('inv'),1,0,inv)
 gl('UniformMatrix4fv',None,I,I,U,P)(loc('vp'),1,0,mat)
 for i,n in enumerate(['outsideTex','grit','drops','wiperTex']):gl('Uniform1i',None,I,I)(loc(n),i)
 vec4('localEye',-.35,.40,.1,0);vec4('info',0,0,.5,0);vec4('lighting',.6,0,0,0);vec4('drive',.5,.5,0,0)
 vec4('rwGlassWetV120',0,wet,0,0);vec4('rwGlassCrack',0,0,0,0);vec4('eye',0,0,0,0)
 gl('DrawArrays',None,U,I,I)(5,0,4);data=(C.c_ubyte*(640*480*4))();gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,640,480,0x1908,0x1401,data);return bytes(data)
oldDry=render(programs['oldglass'],0);oldWet=render(programs['oldglass'],1);newDry=render(programs['glass'],0);newWet=render(programs['glass'],1)
assert oldDry==oldWet,'old shader failed to mask wetness'
assert oldDry==newDry,'dry regression'
affected=sum(old!=new for old,new in zip(newDry,newWet))//3
assert affected>100,'wet compositing missing'
print('WRC synthetic glass: old wet/dry identical, new dry baseline identical, wet RGB changed channels/3:',affected,'GL error',gl('GetError',U)())
im=Image.new('RGB',(1280,480));im.paste(Image.frombytes('RGBA',(640,480),oldWet).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,0));im.paste(Image.frombytes('RGBA',(640,480),newWet).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM),(640,0));im.save('glass-fixture-before-after.png')
