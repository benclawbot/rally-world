#!/usr/bin/env python3
"""Use actual source normal XY, AO, roughness maps near camera only.
Half-resolution atlas (4 MiB RGBA plus mip chain), same packed rectangles."""
from pathlib import Path
import sys,json,hashlib,io
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;Q=P.parent/'assets-work'
pack=json.load(open(P/'proc-pack-v8.json'));O=P/'assets'
data=np.empty((1024,1024,4),dtype='uint8');data[:]=[128,128,255,210]
report=[]
for slot,m in enumerate(pack['models']):
 D=Q/m['sourceFolder'];q=next(x for x in json.load(open(D/'manifest.json'))['models'] if x['id']==m['sourceID'])
 for mat,tx in q['textures'].items():
  if not tx.get('normal') or not tx.get('orm'):continue
  idx=slot+(20 if mat=='wood' else 0);r=pack['rects'][idx]
  x,y,w,h=[round(v*1024) for v in r];g=4 if w>200 else 3
  assert w>0 and h>0 and x>=g and y>=g and x+w+g<=1024 and y+h+g<=1024
  n=np.asarray(Image.open(D/tx['normal']).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
  orm=np.asarray(Image.open(D/tx['orm']).convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
  a=np.empty((h,w,4),dtype='uint8');a[:,:,:2]=n[:,:,:2];a[:,:,2]=orm[:,:,0];a[:,:,3]=orm[:,:,1]
  data[y-g:y+h+g,x-g:x+w+g]=np.pad(a,((g,g),(g,g),(0,0)),mode='edge')
  report.append({'id':m['id'],'material':mat,'normalXYSHA256':hashlib.sha256(a[:,:,:2].tobytes()).hexdigest(),'roughnessMedian':float(np.median(a[:,:,3]))})
b=io.BytesIO();Image.fromarray(data).save(b,format='WEBP',lossless=True,method=4,exact=True);raw=b.getvalue()
name='proc-detail-v83-'+hashlib.sha256(raw).hexdigest()[:16]+'.webp';(O/name).write_bytes(raw)
s=Path(sys.argv[1]).read_text()
def rw(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:130])
 s=s.replace(a,b,1)
rw('procFlora:'+json.dumps(pack['atlas'])+'}', 'procFlora:'+json.dumps(pack['atlas'])+',procDetail:'+json.dumps(name)+'}')
anchor="const leaf='vec4 a=texture(trees,uv,-.10);'";assert s.count(anchor)==1
code='''const materialDetail=`
uniform sampler2D procDetail;
vec4 procSurface(vec2 q,int v){int idx=procWood(v)?(v>=160?v-160+20:v-100+20):procFrost(v)?v-120:v>=140?v-140:v-80;vec4 r=procRects[clamp(idx,0,39)];vec2 f=procWood(v)?fract(q):clamp(q,0.,1.);vec2 u=r.xy+f*r.zw;return procWood(v)?textureGrad(procDetail,u,dFdx(q)*r.zw,dFdy(q)*r.zw):texture(procDetail,u);}
vec3 procRelief(vec3 n,vec3 p,vec2 q,vec2 xy,float strength){
 vec3 dx=dFdx(p),dy=dFdy(p);vec2 du=dFdx(q),dv=dFdy(q);
 float det=du.x*dv.y-du.y*dv.x;if(abs(det)<1e-8)return n;
 vec3 t=(dx*dv.y-dy*du.y)*sign(det);t-=n*dot(n,t);
 float l=length(t);if(l<.0001)return n;
 t/=l;vec3 b=normalize(cross(n,t))*sign(det);
 vec2 a=(xy*2.-1.)*strength;
 return normalize(n+t*a.x+b*a.y);
}
`;
  E=E.replace(precision+functions,precision+functions+materialDetail);
  '''
rw(anchor,code+anchor)
# Only alpha-surviving close material in primary scene. Shadow/probe passes
# and distant card shaders remain unchanged.
anchor2="if(world){const from='if((float(4*j+k)+.5)/16.<1.-ecoCoverage)discard;'"
assert s.count(anchor2)==1
ins='''const normalAnchor='vec3 normal=';
 if(!E.includes(normalAnchor))throw Error('Proc close-material normal anchor changed');
 E=E.replace(normalAnchor,`
 float procDetailStrength=0.,procRoughness=.82;
 if((procLeaf(tag)||procWood(tag))&&d<24.&&passKind==0){
  procDetailStrength=(1.-smoothstep(13.,24.,d));
  vec4 surfaceDetail=procSurface(uv,tag);procRoughness=clamp(surfaceDetail.a,.38,.96);
  n=procRelief(normalize(n),P,uv,surfaceDetail.xy,procDetailStrength*(procWood(tag)?.58:.32));
  c*=mix(1.,.78+.22*surfaceDetail.z,procDetailStrength);
 }
 vec3 normal=`);
 const lightAnchor='c=sceneryDiffuse(c,flux);';
 if(E.includes(lightAnchor))E=E.replace(lightAnchor,lightAnchor+`
 if(procDetailStrength>.001){vec3 h=normalize(sunlight-normalize(ray)+vec3(.0001));float lh=max(0.,dot(normal,h));
 c+=sqrt(max(vec3(0.),keyLight))*(pow(lh,mix(38.,7.,procRoughness))*direct*procDetailStrength*(procWood(tag)?.012:.023));}
 `);
 '''
rw(anchor2,ins+anchor2)
out=Path(sys.argv[2]);out.write_text(s)
(P/'detail-pack-v8-final.json').write_text(json.dumps({'atlas':name,'bytes':len(raw),'assetCount':len(report),'sourceMaps':report,'candidateSHA':hashlib.sha256(s.encode()).hexdigest()},indent=2))
print(json.dumps({'asset':name,'bytes':len(raw),'entries':len(report),'candidateSHA':hashlib.sha256(s.encode()).hexdigest()},indent=2))
