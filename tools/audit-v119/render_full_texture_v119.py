"""Native GLES controlled close road material fixture (not a gameplay screenshot).
Same metric sampled area, same shader and scan data encoding. Exact real HQ maps.
"""
from pathlib import Path
import ctypes as C
import numpy as np
from PIL import Image,ImageDraw
import json,time
ROOT=Path(__file__).resolve().parents[2]
exec((ROOT/'tools/audit-v119/egl-fixture.py').read_text().split('programs=json.loads',1)[0])
bind(G,'glDrawArrays',None,[U,I,I])
vs='''#version 300 es
precision highp float;out vec2 uv;
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0,1);}
'''
fs='''#version 300 es
precision highp float;in vec2 uv;out vec4 pixel;uniform sampler2D roadScan;
void main(){
 // Same 2.27 m repeat (0.44 cycles/m), 1.5x0.84 m close material coupon.
 vec2 st=uv*vec2(1.50,.84375)*.44+vec2(.17,.20);
 vec3 scan=texture(roadScan,st).rgb;
 vec2 s=scan.rb*2.-1.;vec3 n=normalize(vec3(s*.55,1.));
 vec3 L=normalize(vec3(-.45,.35,.72));float diffuse=.4+.6*max(0.,dot(n,L));
 vec3 c=vec3(.29,.30,.305)*(.75+.76*scan.g)*diffuse;
 pixel=vec4(pow(c,vec3(.5)),1.);
}'''
p=program(vs,fs);G.glUseProgram(p);G.glViewport(0,0,W,H);vao=U();G.glGenVertexArrays(1,C.byref(vao));G.glBindVertexArray(vao);G.glUniform1i(attr(p,'roadScan'),0)
base=ROOT/'dist/assets/scenery';new=ROOT/'dist/assets/full-v119'
canvas=Image.new('RGB',(960,600),(18,23,28));d=ImageDraw.Draw(canvas);d.text((10,8),'Native GLES road material closeup | unchanged metric UV + lighting',fill='white');d.text((130,30),'V118 1024 JPEG packed',fill='white');d.text((610,30),'V119 native 2048 lossless pack',fill='white')
rows=[]
for i,(old,hq) in enumerate([('worn_asphalt-b3806a37d4c7cd.jpg','worn_asphalt-road-2k.webp'),('gravel_road-3876f62cee93e7.jpg','gravel_road-road-2k.webp')]):
 images=[];times=[]
 for f in [base/old,new/hq]:
  im=np.array(Image.open(f).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM),np.uint8);h,w=im.shape[:2]
  tex=U();G.glGenTextures(1,C.byref(tex));G.glActiveTexture(0x84C0);G.glBindTexture(0x0DE1,tex);start=time.perf_counter()
  G.glTexImage2D(0x0DE1,0,0x8058,w,h,0,0x1908,0x1401,im.ctypes.data);G.glGenerateMipmap(0x0DE1)
  for n,v in [(0x2801,0x2703),(0x2800,0x2601),(0x2802,0x2901),(0x2803,0x2901)]:G.glTexParameteri(0x0DE1,n,v)
  G.glFinish();upload=(time.perf_counter()-start)*1000
  G.glDrawArrays(4,0,3);G.glFinish();start=time.perf_counter()
  for j in range(20):G.glDrawArrays(4,0,3)
  G.glFinish();draw=(time.perf_counter()-start)*50
  raw=np.empty((H,W,4),np.uint8);G.glReadPixels(0,0,W,H,0x1908,0x1401,raw.ctypes.data);images.append(raw[::-1,:,:3].copy());times.append({'size':[w,h],'uploadMipMs':upload,'drawMs20Average':draw})
 delta=np.abs(images[0].astype(int)-images[1]);row={'material':hq,'changedPixelsPercent':float((delta.max(2)>1).mean()*100),'MAE':float(delta.mean()),'beforeAfter':times};rows.append(row);print(row)
 for j,a in enumerate(images):canvas.paste(Image.fromarray(a).resize((466,247)),(8+j*478,50+i*272))
 d.text((15,55+i*272),hq,fill='white')
assert G.glGetError()==0
canvas.save(ROOT/'full-texture-native-comparison.png')
(ROOT/'full-texture-native-metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
