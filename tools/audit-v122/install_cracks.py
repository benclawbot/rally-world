#!/usr/bin/env python3
"""Only replace the existing Bs laminated glass crack helpers and mask."""
import sys,math,random
from pathlib import Path
p=Path(sys.argv[1]); s=p.read_text(); rng=random.Random(122)
groups=[]
o=(.621,.185)
def polar(r,a): return (o[0]+r*math.cos(a),o[1]+r*math.sin(a))
def path(points, widths, threshold, grow=.14):
    return [(a,b,widths[min(i,len(widths)-1)],threshold+i*grow/max(1,len(points)-2)) for i,(a,b) in enumerate(zip(points,points[1:]))]
# Long cracks, with independent stress directions and extensions. Branches
# choose existing junctions, so every fragment remains physically connected.
rays=[]
for j in range(12):
    ang=j*math.tau/12+rng.uniform(-.17,.17)
    end=rng.uniform(.08,.245)
    if math.cos(ang)<-.24: end=rng.uniform(.18,.29)
    pts=[o]+[polar(end*t,ang+rng.uniform(-.16,.16)*(1-t*.4)) for t in [.17,.39,.65,1.]]
    rays.append(pts)
    g=path(pts,[.00075,.00048,.00034,.00023],.05,.24)
    for k in [1,2,3]:
        a=pts[k]; length=end*rng.uniform(.22,.41)*(1-.17*k)
        d=ang+rng.choice([-1,1])*rng.uniform(.55,1.3)
        b=(a[0]+length*.48*math.cos(d),a[1]+length*.48*math.sin(d))
        d+=rng.uniform(-.5,.5)
        c=(b[0]+length*.52*math.cos(d),b[1]+length*.52*math.sin(d))
        g+=path([a,b,c],[.00026,.00015],.30+.11*k,.20)
    groups.append(g)
# Short, angular arrest lines between radiating cracks. Join actual spoke
# vertices; no mathematically circular rings or repeated spiderweb loops.
for j in range(12):
    a,b=rays[j],rays[(j+1)%12]
    for k in (1,2):
        if rng.random()>.75: continue
        start,end=a[k],b[k]
        mid=((start[0]+end[0])*.5+rng.uniform(-.009,.009),(start[1]+end[1])*.5+rng.uniform(-.009,.009))
        groups.append(path([start,mid,end],[.00038,.00028],.22+.24*k,.08))
def f(x): return f"{x:.6f}"
def v(x): return 'vec2('+','.join(map(f,x))+')'
helper='''// V122 laminated fracture network: bonded plies remain in the frame.
struct RWFracture122{float score;float sd;float width;vec2 normal;float gain;};
void rwFractureSegment122(inout RWFracture122 h,vec2 p,vec2 a,vec2 b,float width,float threshold,float strength,float aa){
 float grow=smoothstep(threshold,min(.99,threshold+.23),strength);
 if(grow<=.001)return;
 vec2 d=b-a;float invLen=inversesqrt(max(1.e-8,dot(d,d)));
 vec2 normal=vec2(-d.y,d.x)*invLen;
 vec2 u=p-a;float along=clamp(dot(u,d)*invLen*invLen,0.,grow);
 vec2 delta=u-d*along;
 float sd=length(delta)*sign(dot(delta,normal)+1.e-9);
 float w=width*(.8+.2*grow)*(1.-.28*along);
 float score=abs(sd)-w;
 if(score<h.score){h=RWFracture122(score,sd,w,normal,grow);}
}
RWFracture122 rwGlassNetwork122(vec2 p,float strength,float aa){
 RWFracture122 h=RWFracture122(1.,1.,0.,vec2(1.,0.),0.);
 // Bounding boxes avoid evaluating most segments on any given fragment.
'''
for g in groups:
    coords=[p for a,b,w,t in g for p in [a,b]]; bounds=[min(x[i] for x in coords)-.009 for i in [0,1]], [max(x[i] for x in coords)+.009 for i in [0,1]]
    helper+=f' if(all(greaterThanEqual(p,{v(bounds[0])}))&&all(lessThanEqual(p,{v(bounds[1])}))){{\n'
    for a,b,w,t in g: helper+=f'  rwFractureSegment122(h,p,{v(a)},{v(b)},{f(w)},{f(t)},strength,aa);\n'
    helper+=' }\n'
helper+=' return h;\n}\n\n'
i=s.index('// Laminated windshield stress cracks:');j=s.index('void main(){',i)
s=s[:i]+helper+s[j:]
i=s.index(' // Only the existing windshield pane can carry cracks.');j=s.index(' // Shutter integration of the moving 3D wiper',i)
s=s[:i]+''' // Crack facets only on the laminated windscreen. The driver view,
 // ceramic edge, original cabin and wiper geometry remain unchanged.
 if(rwGlassCrack.x+rwGlassCrack.y>0.){
  float glassAA=clamp(.47*max(length(dFdx(w)),length(dFdy(w))),.00028,.0045);
  float qx=abs(x),facing=dot(N,ray),distanceToPane=dot(N,O-localEye.xyz)/max(.012,facing);
  float strength=x<0.?rwGlassCrack.x:rwGlassCrack.y;
  if(!side&&facing>.12&&distanceToPane>.045&&strength>0.&&qx>.350&&qx<.734&&w.y>.025&&w.y<arch-.025){
   // Mirrored asymmetrically across the glass and fixed in local coordinates.
   vec2 cp=vec2(qx,x<0.?w.y:.435-w.y*.97);
   float border=smoothstep(.350,.421,qx)*(1.-smoothstep(.712,.734,qx))*
                smoothstep(.025,.065,w.y)*(1.-smoothstep(arch-.058,arch-.025,w.y));
   RWFracture122 h=rwGlassNetwork122(cp,strength,glassAA);
   vec2 rel=cp-vec2(.621,.185);
   float r=length(rel),theta=atan(rel.y,rel.x);
   float pith=.0035+.0017*sin(theta*7.+.9)+.0011*sin(theta*13.-.4);
   float chip=1.-smoothstep(pith*.5,pith+glassAA,r);
   float chipEdge=1.-smoothstep(.0006,.0012+glassAA,abs(r-pith*1.6));
   // Retained fine fracture dust within the tiny compression cone.
   float micro=hash(floor(cp*1850.));
   float frost=(1.-smoothstep(.006,.021,r))*(.20+.65*micro);
   float coverage=min(1.,h.width/max(.00028,glassAA));
   float core=coverage*(1.-smoothstep(h.width*.37,h.width+glassAA,abs(h.sd)))*h.gain;
   float facetWidth=h.width*1.65;
   float lip=coverage*(1.-smoothstep(facetWidth*.34,facetWidth+glassAA*.70,abs(h.sd-h.width*.88)))*h.gain;
   float whole=max(max(lip,core),max(chip,chipEdge)*.35);
   if(whole>.012||frost>.025){
    vec2 n=h.normal*vec2(x<0.?-1.:1.,x<0.?1.:-1.);
    vec2 jump=n*sign(h.sd)*min(.0028,.00065+.00135*strength);
    // A displaced transmitted sample follows the scene and its headlights,
    // rather than opaque white strokes painted onto the windscreen.
    vec3 transmitted=windRadiance(outsideTex,center+jump);
#ifdef RALLY_HDR
    transmitted=pow(max(transmitted,vec3(0.)),vec3(1./2.2));
#endif
    float incident=dot(transmitted,vec3(.213,.715,.072));
    float skyLit=clamp(.08+.65*lighting.x+.56*incident,.035,.92);
    float facet=.36+.64*abs(dot(h.normal,normalize(vec2(.34,.94))));
    float fade=strength*border;
    c=mix(c,transmitted,fade*lip*.29);
    c*=1.-fade*(.49*core+.18*chip);
    vec3 gleam=vec3(.82,.91,.99)*skyLit;
    c+=fade*gleam*(lip*(.37+.33*facet)+.23*chipEdge+.20*chip+.15*frost);
   }
  }
 }
'''+s[j:]
p.write_text(s)
print('installed',sum(map(len,groups)),'connected crack segments,',len(groups),'bounded clusters')
