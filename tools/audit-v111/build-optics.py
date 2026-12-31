#!/usr/bin/env python3
"""Build an optics candidate from exact V110 runtime."""
from pathlib import Path
import argparse,hashlib
ap=argparse.ArgumentParser();ap.add_argument('base');ap.add_argument('out');ap.add_argument('--grade',choices=['aces','agx','agx-lut','none'],default='aces');ap.add_argument('--no-motion',action='store_true');ap.add_argument('--no-meter',action='store_true');ap.add_argument('--no-upscale',action='store_true');a=ap.parse_args()
s=Path(a.base).read_text()
def one(old,new):
 global s
 if s.count(old)!=1: raise RuntimeError(f'anchor count {s.count(old)} for {old[:120]}')
 s=s.replace(old,new,1)
aces="""vec3 rwFilmLinearV111(vec3 c){
 const mat3 A=mat3(vec3(.59719,.076,.0284),vec3(.35458,.90834,.13383),vec3(.04823,.01566,.83777));
 const mat3 B=mat3(vec3(1.60475,-.10208,-.00327),vec3(-.53108,1.10813,-.07276),vec3(-.07367,-.00605,1.07602));
 vec3 v=A*(c/0.60);
 vec3 outC=B*((v*(v+.0245786)-.000090537)/(v*(.983729*v+.432951)+.238081));
 float l=clamp(dot(outC,vec3(.2126,.7152,.0722)),0.,1.);
 vec3 d=outC-l;float hi=max(max(d.r,d.g),d.b),lo=min(min(d.r,d.g),d.b);
 float scale=min(1.,min((1.-l)/max(hi,.00001),l/max(-lo,.00001)));
 return clamp(l+d*scale,0.,1.);
}"""
agx="""vec3 rwFilmLinearV111(vec3 c){
 const mat3 toRec=mat3(vec3(.6274,.0691,.0164),vec3(.3293,.9195,.088),vec3(.0433,.0113,.8956));
 const mat3 toSrgb=mat3(vec3(1.6605,-.1246,-.0182),vec3(-.5876,1.1329,-.1006),vec3(-.0728,-.0083,1.1187));
 const mat3 inset=mat3(vec3(.856627153315983,.137318972929847,.11189821299995),vec3(.0951212405381588,.761241990602591,.0767994186031903),vec3(.0482516061458583,.101439036467562,.811302368396859));
 const mat3 outset=mat3(vec3(1.1271005818144368,-.1413297634984383,-.14132976349843826),vec3(-.11060664309660323,1.157823702216272,-.11060664309660294),vec3(-.016493938717834573,-.016493938717834257,1.2519364065950405));
 vec3 v=clamp((log2(max(inset*toRec*c,vec3(1e-10)))+12.47393)/16.5,0.,1.);
 vec3 v2=v*v,v4=v2*v2;
 v=15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232;
 return clamp(toSrgb*pow(max(outset*v,vec3(0.)),vec3(2.2)),0.,1.);
}"""
if not a.no_motion:
 one('if(worldMode)E=RallyWorldOptics.shade(x,E);','if(worldMode||x==="Chase lens"||x==="Windscreen")E=RallyWorldOptics.shade(x,E);')
 one('const worldLens=worldMode?RallyWorldOptics.camera(O):null;','const worldLens=RallyWorldOptics.camera(O);')
 one('sampleDepth=x==="frameTex"||(worldMode&&x==="outsideTex")','sampleDepth=x==="frameTex"||x==="outsideTex"')
 one('  motion+=(uv-vec2(.5,.56))*.013*worldShutter.w*smoothstep(.16,.55,length(uv-.5));','  /* Physical camera reprojection is the only motion source. */')
meter="""
 if(photoOptics.y<.5){
  vec2 dims=vec2(textureSize(frameTex,0));
  float level=floor(log2(max(dims.x,dims.y)));
  vec3 meter=textureLod(frameTex,vec2(.5),level).rgb;
 #ifndef RALLY_HDR
  meter=pow(max(meter,vec3(0.)),vec3(2.2));
 #endif
  float y=max(.08,dot(meter,vec3(.2126,.7152,.0722)));
  gain*=exp2(clamp(.12*log2(.23/y),-.10,.10)/2.2);
 }
"""
helper="""
uniform float rwUpscaleV111;
vec3 rwRestoreV111(vec3 center,vec3 avg,vec3 low,vec3 high,float limit){
 vec3 residual=center-avg;
 float detail=clamp(dot(abs(residual),vec3(.2126,.7152,.0722))*5.,0.,1.);
 float amount=rwUpscaleV111*mix(.52,.17,detail);
 return clamp(center+clamp(residual*amount,vec3(-limit),vec3(limit)),low,high);
}
"""
if not a.no_upscale:
 one('if(range<max(.035,hi*.105))return centre;','if(range<max(.035,hi*.105))return rwRestoreV111(centre,(nw+ne+sw+se)*.25,min(centre,min(min(nw,ne),min(sw,se))),max(centre,max(max(nw,ne),max(sw,se))),.017);')
 one('if(range<threshold)return centre.rgb;','if(range<threshold)return rwRestoreV111(centre.rgb,(nw.rgb+ne.rgb+sw.rgb+se.rgb)*.25,min(centre.rgb,min(min(nw.rgb,ne.rgb),min(sw.rgb,se.rgb))),max(centre.rgb,max(max(nw.rgb,ne.rgb),max(sw.rgb,se.rgb))),.017);')
 one('if(contrast<.055)return max(vec3(0.),centre.rgb+clamp((centre.rgb-.25*(n.rgb+q.rgb+w.rgb+e.rgb))*.42,vec3(-.014),vec3(.014)));','if(contrast<.055)return rwRestoreV111(centre.rgb,(n.rgb+q.rgb+w.rgb+e.rgb)*.25,min(centre.rgb,min(min(n.rgb,q.rgb),min(w.rgb,e.rgb))),max(centre.rgb,max(max(n.rgb,q.rgb),max(w.rgb,e.rgb))),.017);')
 one('if(contrast<.05)return centre;','if(contrast<.05)return rwRestoreV111(centre,(n+q+w+e)*.25,min(centre,min(min(n,q),min(w,e))),max(centre,max(max(n,q),max(w,e))),.017);')
 # Edge-adaptive reconstruction at reduced internal scale, confined within
 # the same neighbourhood's extrema. Native scale remains bit-for-bit.
 one('return mix(centre,edge,smoothstep(max(.026,hi*.084),max(.075,hi*.21),range));','vec3 resolved=mix(centre,edge,smoothstep(max(.026,hi*.084),max(.075,hi*.21),range)*(1.-.20*rwUpscaleV111));return rwRestoreV111(resolved,(nw+ne+sw+se)*.25,min(resolved,min(min(nw,ne),min(sw,se))),max(resolved,max(max(nw,ne),max(sw,se))),.019);')
 one('return mix(centre.rgb,edge,strength);','vec3 resolved=mix(centre.rgb,edge,strength*(1.-.16*rwUpscaleV111));return rwRestoreV111(resolved,ring,min(resolved,min(min(nw.rgb,ne.rgb),min(sw.rgb,se.rgb))),max(resolved,max(max(nw.rgb,ne.rgb),max(sw.rgb,se.rgb))),.019);')

 anchor="  E=E.replace('void main(){','uniform highp sampler3D filmLUT;\\nvoid main(){')"
 one(anchor,"  E=E.replace('out vec4 pixel;','out vec4 pixel;\\n"+helper.replace('\n','\\n')+"');\n"+anchor)
 one(' t.uniform4f(output.u.photoOptics,Math.pow(2,photoExposure.ev/2.2),night?1:0,focus,blur);',' if(output.u.rwUpscaleV111!=null)t.uniform1f(output.u.rwUpscaleV111,Math.min(1,Math.max(0,(1-Math.min(renderW/ot,renderH/lt))*3.4)));\n t.uniform4f(output.u.photoOptics,Math.pow(2,photoExposure.ev/2.2),night?1:0,focus,blur);')
# Final grade runs in the actual lens output, not unused bundled chunks.
if a.grade!='none' or not a.no_meter:
 q=chr(96)
 code="""
 {
  const start=E.indexOf('vec3 photoGrade('),end=E.indexOf('\\nfloat hash(',start);
  if(start<0||end<start)throw Error('V111 photoGrade anchor');
  const old=E.slice(start,end);
  const meter="""+(q+q if a.no_meter else "(!lowOptics?"+q+meter+q+":'')")+""";
"""
 if a.grade!='none':
  film=(aces if a.grade=='aces' else agx)
  grade="""vec3 photoGrade(vec3 rgb,float gain){
${meter}
#ifdef RALLY_HDR
 vec3 c=max(rgb,vec3(0.))*pow(gain,2.2);
#else
 vec3 c=pow(max(rgb,vec3(0.))*gain,vec3(2.2));
#endif
 return pow(rwFilmLinearV111(c),vec3(1./2.2));
}"""
  code+="  E=E.slice(0,start)+"+q+film+"\n"+grade+"\n"+q+"+E.slice(end);\n"
 else:
  code+="  E=E.slice(0,start)+old.replace('vec3 photoGrade(vec3 rgb,float gain){','vec3 photoGrade(vec3 rgb,float gain){'+meter)+E.slice(end);\n"
 code+=" }\n"
 one(" if(x==='Lens'||x==='Chase lens'){\n", " if(x==='Lens'||x==='Chase lens'){\n"+code)
if a.grade=='agx-lut':
 # Keep a single texture fetch at presentation (former 16^3 creative LUT),
 # adding only a log shaper and the conservative coherent-frame meter.
 begin=s.index('const lutSize=16,colors=new Uint8Array(lutSize**3*4);')
 end=s.index('$e("grit");',begin)
 data=Path(__file__).with_name('agx-look-lut.b64').read_text()
 s=s[:begin]+'// V111: linear AgX fit + original authored grade baked in one shaper LUT.\nconst lutSize=32,colors=decodeRallyBytes("'+data+'");\n'+s[end:]
 one('t.texImage3D(t.TEXTURE_3D,0,t.RGBA8,16,16,16,0,t.RGBA,t.UNSIGNED_BYTE,colors);','t.texImage3D(t.TEXTURE_3D,0,t.RGBA8,lutSize,lutSize,lutSize,0,t.RGBA,t.UNSIGNED_BYTE,colors);')
 # Swap the analytic film transform for the scene-linear log shaper.
 one('return pow(rwFilmLinearV111(c),vec3(1./2.2));','return clamp(log2(vec3(1.)+sqrt(max(c,vec3(0.)))*64.)/log2(257.),0.,1.);')
 # Remove pre-LUT dither and apply after the grade, at display precision.
 one(".replace('pixel=vec4(c,1.);','pixel=vec4(texture(filmLUT,(clamp(c,0.,1.)*15.+.5)/16.).rgb,1.);');",".replace('c+=(hash(gl_FragCoord.xy)-.5)/255.;','')\n     .replace('pixel=vec4(c,1.);','pixel=vec4(clamp(texture(filmLUT,(clamp(c,0.,1.)*31.+.5)/32.).rgb+(hash(gl_FragCoord.xy)-.5)/255.,0.,1.),1.);');")
Path(a.out).write_text(s)
print(a.out,hashlib.sha256(s.encode()).hexdigest())
