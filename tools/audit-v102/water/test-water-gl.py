"""Direct GLES3 A/B of the shipped Open World road-reflection function.
Production grit/asphalt inputs, artificial high-contrast probe chart. NOT gameplay
footage and NOT a GPU/FPS benchmark. Usage: test-water-gl.py BASE NEW ASSET_DIR OUTPUT_DIR
"""
import ctypes as C, ctypes.util, os, sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
baseline,new,textures,out=map(Path,sys.argv[1:5]); bo=baseline.read_text(); ca=new.read_text()
out.mkdir(exist_ok=True); W,H=460,330
os.environ.setdefault('EGL_PLATFORM','surfaceless')
egl=C.CDLL(ctypes.util.find_library('EGL')); gl=C.CDLL(ctypes.util.find_library('GLESv2'))
I,U,P,F,S,B=C.c_int,C.c_uint,C.c_void_p,C.c_float,C.c_char_p,C.c_ubyte
def fn(lib,name,ret,args):
 a=getattr(lib,name);a.restype=ret;a.argtypes=[dict(i=I,u=U,p=P,f=F,s=S,b=B)[i] for i in args];return a
def E(n,args,ret=I):return fn(egl,'egl'+n,ret,args)
def G(n,args='',ret=None):return fn(gl,'gl'+n,ret,args)
def ints(x):return (I*len(x))(*x)
d=E('GetPlatformDisplay','upp',P)(0x31DD,None,None);assert d and E('Initialize','ppp')(d,None,None);assert E('BindAPI','u')(0x30a0)
cfg=P(); count=I()
assert E('ChooseConfig','pppip')(d,ints([0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038]),C.byref(cfg),1,C.byref(count)) and count.value
sf=E('CreatePbufferSurface','ppp',P)(d,cfg,ints([0x3057,W,0x3056,H,0x3038]))
ctx=E('CreateContext','pppp',P)(d,cfg,None,ints([0x3098,3,0x3038]));assert sf and ctx and E('MakeCurrent','pppp')(d,sf,sf,ctx)
renderer=G('GetString','u',S)(0x1F01).decode()
def compile_stage(stage,src):
 a=G('CreateShader','u',U)(stage);s=S(src.encode());G('ShaderSource','uipp')(a,1,C.byref(s),None);G('CompileShader','u')(a);v=I(); G('GetShaderiv','uup')(a,0x8b81,C.byref(v))
 if not v.value:
  buf=C.create_string_buffer(8192);G('GetShaderInfoLog','uipp')(a,8192,None,buf);raise RuntimeError(buf.value)
 return a
def mk(vert,frag):
 p=G('CreateProgram','',U)()
 for k,s in [(35633,vert),(35632,frag)]:G('AttachShader','uu')(p,compile_stage(k,s))
 G('LinkProgram','u')(p);v=I();G('GetProgramiv','uup')(p,0x8b82,C.byref(v));
 if not v.value:
  buf=C.create_string_buffer(8192);G('GetProgramInfoLog','uipp')(p,8192,None,buf);raise RuntimeError(buf.value)
 return p
vertex='''#version 300 es
out vec3 P;out vec2 uv;
void main(){vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));gl_Position=vec4(2.*q-1.,0.,1.);
P=vec3((q.x-.5)*9.,q.y*10.,0.);uv=vec2(P.x/4.5,P.y);}
'''
def extract(s,begin,end):return s.split(begin,1)[1].split(end,1)[0]
def frag(s,new):
 probe='vec2 probeCoord('+extract(s,'vec2 probeCoord(','// Probe alpha')
 road='vec3 rainAsphalt('+extract(s,'vec3 rainAsphalt(','\n`+')
 water=extract(s,' const glsl=`\nuniform vec4 rwWakeBoxV102','\n`;') if new else ''
 if water:water='uniform vec4 rwWakeBoxV102'+water
 return '''#version 300 es
precision highp float;
in vec2 uv;in vec3 P;uniform sampler2D grit,baseTex,roadLive,roadOld;
uniform vec4 roadCapture,worldWeather,worldSky,worldSnow;
const vec3 sunlight=vec3(.4,.6,.69),keyLight=vec3(.72,.62,.49);
out vec4 col;
'''+probe+water+'\n'+road+'''
void main(){vec3 base=texture(baseTex,P.xy*.24).rgb*.42;vec3 ray=normalize(P-vec3(0.,-8.,2.4));
col=vec4(rainAsphalt(base,vec3(0.,0.,1.),ray,length(P-vec3(0.,-8.,2.4)),1.,4.5),1.);}
'''
old=mk(vertex,frag(bo,False)); candidate=mk(vertex,frag(ca,True))
vao=U();G('GenVertexArrays','ip')(1,C.byref(vao));G('BindVertexArray','u')(vao.value)
def texture(num,pixels):
 t=U();G('GenTextures','ip')(1,C.byref(t));G('ActiveTexture','u')(0x84c0+num);G('BindTexture','uu')(0x0de1,t.value)
 rgb=np.ascontiguousarray(pixels,dtype=np.uint8);G('TexImage2D','uiiiiiuup')(0x0de1,0,0x8051,rgb.shape[1],rgb.shape[0],0,0x1907,0x1401,rgb.ctypes.data)
 G('TexParameteri','uui')(0x0de1,0x2801,0x2703);G('TexParameteri','uui')(0x0de1,0x2800,0x2601);G('GenerateMipmap','u')(0x0de1)
for k,name in enumerate(['grit.jpg','asphalt.jpg']):
 with Image.open(textures/name) as im:texture(k,np.asarray(im.convert('RGB').resize((512,512),Image.Resampling.LANCZOS)))
h=128;yy,xx=np.mgrid[0:h,0:6*h]; y=yy/h;x=(xx%h)/h
line=.47+.17*np.sin(13*x)+.16*np.cos(31*x)+.012*np.sin(120*x)
tc=np.stack([.09+.13*x,.18+.15*y,.14+.06*x],axis=-1);sky=np.stack([.44+.36*y,.64+.20*y,.81+.15*y],axis=-1)
atlas=np.clip(np.where((y>line)[...,None],sky,tc)*255,0,255)
texture(2,atlas)
G('Viewport','iiii')(0,0,W,H)
def l(p,n):return G('GetUniformLocation','us',I)(p,n.encode())
def render(p,film,stored,moving):
 G('UseProgram','u')(p)
 for name,num in [('grit',0),('baseTex',1),('roadLive',2),('roadOld',2)]:G('Uniform1i','ii')(l(p,name),num)
 for name,t in [('worldWeather',[.8,0,0,0]),('worldSky',[.68,film,0,317]),('worldSnow',[0,stored,0,0]),('roadCapture',[1,128,0,0]),('rwWakeBoxV102',[-3.8,1,3.8,9] if moving else [1,1,-1,-1])]:G('Uniform4f','iffff')(l(p,name),*t)
 if moving:
  for ax in ['Left','Right','Age']:
   arr=np.zeros((6,4),np.float32)
   for j in range(6):
    c=-.85 if ax=='Left' else .85
    if ax=='Age':arr[j]=[.46-.085*j,.095,0,0]
    else:arr[j]=[c,1.5+j*1.08,c,1.5+(j+1)*1.08]
   G('Uniform4fv','iip')(l(p,'rwWake'+ax+'V102[0]'),6,arr.ctypes.data)
 G('DrawArrays','uii')(5,0,4);G('Finish')();data=np.empty((H,W,4),np.uint8);G('ReadPixels','iiiiuup')(0,0,W,H,0x1908,0x1401,data.ctypes.data);assert G('GetError','',U)()==0
 return data[::-1,:,:3].copy()
o=render(old,0,0,False); d=render(candidate,0,0,False); p=render(candidate,0,.86,False); w=render(candidate,0,.86,True)
wetOld=render(old,.88,0,False);wetNew=render(candidate,.88,0,False); dw=render(candidate,0,0,True)
def delta(a,b):
 d=np.max(np.abs(a.astype('i2')-b.astype('i2')),axis=2);return {'pixels':int(np.sum(d>0)),'pixelsAtLeast4':int(np.sum(d>=4)),'maxChannelDelta':int(d.max()),'percent':round(100*float(np.mean(d>0)),2)}
r={'renderer':renderer,'scene':'material fixture; current production asphalt/grit, synthetic test sky; no driving or FPS claim','dimensions':[W,H],'dryRegression':delta(o,d),'noPuddleNoWake':delta(d,dw),'wetNoStoreStationary':delta(wetOld,wetNew),'waterAfterRain':delta(o,p),'wheelOnly':delta(p,w)}
assert r['dryRegression']['pixels']==0 and r['noPuddleNoWake']['pixels']==0 and r['wetNoStoreStationary']['pixels']==0, r
assert r['waterAfterRain']['pixelsAtLeast4']>500 and r['wheelOnly']['pixels']>20 and r['wheelOnly']['maxChannelDelta']>=3,r
strip=Image.new('RGB',(W*3,H+30),'#162127'); draw=ImageDraw.Draw(strip)
for i,(name,a) in enumerate([('V101 | rain stopped, film drained',o),('V102 | retained standing water',p),('V102 | moving tyre wakes',w)]):
 strip.paste(Image.fromarray(a),(W*i,30));draw.text((W*i+10,8),name,fill='white')
strip.save(out/'road-water-fixture.png');(out/'road-water-gl.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
