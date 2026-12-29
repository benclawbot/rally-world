"""V105 photographic grade and contact pass, exact V104 immutable input.
No new runtime assets, rendering passes, changed geometry or metadata."""
from pathlib import Path
import hashlib,argparse,re
BASE='9a6a9a5baa7b529e31f4e06c7e9a50b593f55370e45c1e27f4bb2d42f730d270'
P=argparse.ArgumentParser()
P.add_argument('input',type=Path)
P.add_argument('output',type=Path)
a=P.parse_args()
raw=a.input.read_bytes()
assert hashlib.sha256(raw).hexdigest()==BASE
s=raw.decode()
def swap(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
swap(''' const y=.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
 for(let j=0;j<3;j++){
  const x=rgb[j],curve=x+x*(1-x)*(x-.47)*.39;
  const tone=([.021,.009,-.012][j]*y*y+[.001,.004,.014][j]*(1-y)**2);
  colors[i*4+j]=Math.round(255*Math.max(0,Math.min(1,curve+.036*(x-y)+tone)));
 }''',''' // RW105_PHOTOGRAPHIC_LUT: one display-referred creative grade, AFTER the
 // existing calibrated HDR/SDR shoulder. Shape luma, then preserve the hue
 // vector; bound chroma to the RGB gamut rather than clipping individual channels.
 // No extra runtime sampler or shader arithmetic: same existing 16^3 LUT.
 const y=.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
 const t=Math.max(0,Math.min(1,y/.12)),toe=t*t*(3-2*t);
 const q=Math.max(0,Math.min(1,(y-.68)/.32)),roll=q*q*(3-2*q);
 const upper=Math.max(...rgb)-y,lower=y-Math.min(...rgb);
 const band=Math.max(0,Math.min(1,((upper+lower)-.32)/.58));
 // Protect strongly saturated livery and signal colours from gamut compression.
 const protect=1-.94*band*band*(3-2*band);
 const l=Math.max(0,Math.min(1,y+protect*(1.06*y*(1-y)*(y-.51)*toe-.032*roll)));
 // Organic colour, restrained at the toe and near the highlight ceiling.
 const vivid=1.045+.04*toe*(1-roll);
 const sat=Math.min(vivid,upper>1e-7?(1-l)/upper:Infinity,lower>1e-7?l/lower:Infinity);
 for(let j=0;j<3;j++){
  const out=l+(rgb[j]-y)*Math.max(0,sat);
  colors[i*4+j]=Math.round(255*Math.max(0,Math.min(1,out)));
 }''')
swap('c+=(hash(gl_FragCoord.xy+fract(info.x)*173.)-.5)*.009;','c+=(hash(gl_FragCoord.xy)-.5)/255.; // stable sub-code-value dither, no animated film grain')
swap('c+=(hash(gl_FragCoord.xy+fract(info.x)*187.)-.5)*.01;','c+=(hash(gl_FragCoord.xy)-.5)/255.; // stable sub-code-value dither, no animated film grain')
# Contact shape: accurate rounded-body distance, tighter tyre patch.
swap(''' float hull=length(max(local-bodyExtent,vec2(0.)));
 float tyre=length((local-hubs)*vec2(1.24,.82));
 float outer=1.-smoothstep(.02,.83,hull);
 float under=1.-smoothstep(.02,.36,length(max(local-bodyExtent*.87,vec2(0.))));
 float contact=1.-smoothstep(.075,.42,tyre);''',''' // RW105_CONTACT: rounded-box SDF rather than an oversized rectangular blob.
 // Actual wheel-hub positions stay authoritative, and lift fade is unchanged.
 const float r=.30;
 vec2 bodyQ=local-bodyExtent+vec2(r);
 float hull=length(max(bodyQ,vec2(0.)))+min(max(bodyQ.x,bodyQ.y),0.)-r;
 float tyre=length((local-hubs)*vec2(1.38,.92));
 float outer=1.-smoothstep(.015,.68,hull);
 float under=1.-smoothstep(-.14,.18,hull);
 float contact=1.-smoothstep(.065,.33,tyre);''')
swap('float skyAO=clamp(.21*outer+.49*under+.55*contact,0.,.94);','float skyAO=clamp(.17*outer+.48*under+.58*contact,0.,.94);')
# The world full quality already has real PCSS; improve the cheaper lean
# path with a geometrically bounded penumbra estimate, same 3 shadow compares.
swap(''' float w=clamp(.86+.24*min(receiver,2.2)+cover*.80,.86,3.);
 vec2 a=inv*w*vec2(.65,.65);''',''' // RW105_LEAN_PENUMBRA: near-contact stays tight. On the same cast
 // shadow away from the body, roof/wing separation permits soft edges.
 // Distance-to-actual hub envelope plus cloud amount; no new depth reads.
 vec2 carD=position.xy-carOrigin.xy;
 vec2 carLocal=abs(vec2(dot(carD,carHeading.xy),dot(carD,carHeading.zw)));
 float gap=length(max(carLocal-carHub-vec2(.16,.94),vec2(0.)));
 float sep=1.45*smoothstep(.07,2.7,gap);
 float w=clamp(.86+.24*min(receiver,2.2)+cover*.80+dim.x/6.96*sep*mix(.0047,.012,cover),.86,4.75);
 vec2 a=inv*w*vec2(.65,.65);''')
# Existing WRC PCF only: use receiver pixel footprint to suppress jagged edges.
# The world PCSS transformer replaces this entire function, unchanged.
swap(''' p.z-=bias;
 vec2 t=1.13/vec2(textureSize(carDepth,0));''',''' p.z-=bias;
 vec2 rw105Dim=vec2(textureSize(carDepth,0));
 float rw105Foot=max(fwidth(p.x)*rw105Dim.x,fwidth(p.y)*rw105Dim.y);
 vec2 t=(1.13+.24*min(rw105Foot,2.5))/rw105Dim;''')
data=s.encode();a.output.write_bytes(data)
sha=hashlib.sha256(data).hexdigest()
print('rally-'+sha[:16]+'.js',sha)

