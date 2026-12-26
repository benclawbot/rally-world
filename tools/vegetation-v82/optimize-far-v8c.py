#!/usr/bin/env python3
"""Bound vegetation mesh work by projected size; one blended 2-view distant crown quad."""
from pathlib import Path
import hashlib,sys
P=Path(__file__).resolve().parent
src=Path(sys.argv[1]).read_text()
s=src
def rw(a,b,n=1):
 global s
 assert s.count(a)==n,(s.count(a),a[:150])
 s=s.replace(a,b)
rw('function coverWeight(d,lean){const lo=lean?14:19,hi=lean?24:32,q=Math.min(1,Math.max(0,(hi-d)/(hi-lo)));return q*q*(3-2*q);}',
"""function coverWeight(d,lean,h=.45,w=.45){
 // Projected angular size, not a broad radius full of tiny high-poly plants.
 // Same plant silhouette exists in medium and baked card. Large roadside
 // leaves get actual mesh up close; tiny grass stays cheap beyond a few m.
 const a=Math.max(h*.87,w*.59)/Math.max(.35,d),lo=lean?.068:.052,hi=lean?.085:.075;
 const q=Math.min(1,Math.max(0,(a-lo)/(hi-lo)));return q*q*(3-2*q);
}""")
rw('RallyProcTrees.coverWeight(Math.sqrt(Gn),lowOptics)', 'RallyProcTrees.coverWeight(Math.sqrt(Gn),lowOptics,W[K+6],Math.hypot(W[K+4],W[K+5]))')
rw('RallyProcTrees.coverWeight(d,leanWorld):0;', 'RallyProcTrees.coverWeight(d,leanWorld,ar[j+6],Math.hypot(ar[j+8],ar[j+9])):0;',n=3) if False else None
# Three world branches, each has own original authored row format.
rw('RallyProcTrees.groundGroup(ar[j+4]-19,ar[j+6],ar[j+13]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;', 'RallyProcTrees.groundGroup(ar[j+4]-19,ar[j+6],ar[j+13]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld,ar[j+6],Math.hypot(ar[j+8],ar[j+9])):0;')
rw('RallyProcTrees.groundGroup(o.g-19,o.h,o.phase),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;', 'RallyProcTrees.groundGroup(o.g-19,o.h,o.phase),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld,o.h,Math.hypot(o.cs,o.sn)):0;')
rw('RallyProcTrees.groundGroup(source[i+11],source[i+6],source[i+7]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld):0;', 'RallyProcTrees.groundGroup(source[i+11],source[i+6],source[i+7]),pc=pg>=0&&pass===0?RallyProcTrees.coverWeight(d,leanWorld,source[i+6],Math.hypot(source[i+4],source[i+5])):0;')
rw('if(crownCards)t.drawArraysInstanced(t.TRIANGLES,0,E===0?(lowOptics?24:l?36:48):lowOptics?12:24,crownCards);','if(crownCards)t.drawArraysInstanced(t.TRIANGLES,0,RallyProcTrees.enabled?6:E===0?(lowOptics?24:l?36:48):lowOptics?12:24,crownCards);')
rw('i===0?(leanWorld?12:pass===0?(small?36:48):24):i===1?10:4', 'i===0?(RallyProcTrees.enabled?6:leanWorld?12:pass===0?(small?36:48):24):i===1?10:4')
rw('if(treeCards>crownCards){bindCard(crownCards*64);t.drawArraysInstanced(t.TRIANGLE_STRIP,0,10,treeCards-crownCards);}','if(treeCards>crownCards){bindCard(crownCards*64);t.drawArraysInstanced(RallyProcTrees.enabled?t.TRIANGLES:t.TRIANGLE_STRIP,0,RallyProcTrees.enabled?6:10,treeCards-crownCards);}')
rw('gl.drawArraysInstanced(i===0?gl.TRIANGLES:gl.TRIANGLE_STRIP,0,','gl.drawArraysInstanced(i===0||i===1&&RallyProcTrees.enabled?gl.TRIANGLES:gl.TRIANGLE_STRIP,0,')
rw('):i===1?10:4,a.length/16);','):i===1?(RallyProcTrees.enabled?6:10):4,a.length/16);')
# Actual shader injected after all stage/region/weather material modifiers.
# Only one existing texture atlas, one card and (near the view boundary) 2 samples.
hook="if(name==='Forest edge'){\n    const anchor="
rewrite="""if(name==='Forest edge'){
    const anchorV='tuft=index==19?1:0;';
    if(!L.includes(anchorV)||!L.includes('out vec2 uv;')||!E.includes('in vec2 uv;'))throw Error('Proc single-impostor vertex anchor changed');
    L=L.replace('out vec2 uv;','out vec2 uv,procFarUV;\\nflat out float procFarMix;').replace('void main(){','void main(){procFarUV=vec2(0.);procFarMix=0.;');
    L=L.replace('if(index<10){\\n   panel=id/6;','if(index<19){\\n   panel=id/6;');
    L=L.replace(anchorV,anchorV+`
    if(index<19){
     // One rooted tree or shrub profile faces the observer. Two orthogonal renders
     // of the same source mesh are smoothly blended only on view boundaries;
     // unlike 2-cross/8-panel cards, the screen is shaded at most once.
     vec3 dir=eye.xyz-(placement.xyz+vec3(0.,0.,bounds.z*scaleRot.z));
     vec2 hd=dir.xy/max(.001,length(dir.xy)),axis=vec2(-hd.y,hd.x);
     vec2 local=vec2(dot(hd,rootAxis),dot(hd,vec2(-rootAxis.y,rootAxis.x)));
     int region=int(tint.w+.5),cell=(region>=21&&region<=27?region-1:index)*2;
     vec2 a=v,b=v;
     if(local.y<0.)a.x=1.-a.x;
     if(local.x<0.)b.x=1.-b.x;
     float u=abs(local.x)/max(.001,abs(local.x)+abs(local.y)),w=length(dir)>180.?step(.5,u):smoothstep(.445,.555,u);
     vec2 u0=(vec2(float(cell%8),float(cell/8))+mix(vec2(.012),vec2(.988),a))/vec2(8.,7.);
     cell++;vec2 u1=(vec2(float(cell%8),float(cell/8))+mix(vec2(.012),vec2(.988),b))/vec2(8.,7.);
     uv=w>.98?u1:u0;procFarUV=u1;procFarMix=w>.98?0.:w;
     float radial=v.x*2.-1.,z=(bounds.z+(v.y-.5)*bounds.y)*scaleRot.z;
     P=placement.xyz+vec3(axis*radial*bounds.x*scale,z);
     P.xy+=vec2(1.,.34)*.012*sin(P.x*.7+info.x*1.96)*scaleRot.w*clamp(z,0.,7.);
     leafNormal=normalize(vec3(axis*radial*.85,.34+.86*v.y));
     float seed=fract(dot(fract(placement.xy*.071),vec2(.82317,.67423))*19.873);
     C=tint.rgb*(vec3(1.)+(seed-.5)*vec3(.166,.041,-.174));
     gl_Position=vp*vec4(P,1.);return;
    }`);
    E=E.replace('in vec2 uv;','in vec2 uv,procFarUV;\\nflat in float procFarMix;');
    const sample='m=tuft==1?texture(vergeMap,uv,-.48):texture(forestMap,uv,-.43);';
    if(!E.includes(sample))throw Error('Proc single-impostor material anchor changed');
    E=E.replace(sample,sample+`if(tuft==0&&procFarMix>.001){vec4 n=texture(forestMap,procFarUV,-.43);float a=mix(m.a,n.a,procFarMix);m=vec4(mix(m.rgb*m.a,n.rgb*n.a,procFarMix)/max(.001,a),a);}`);
    const anchor="""
# Python generated JS backtick not escaped on output.
rewrite=rewrite.replace('\\\u0060','\u0060')
rw(hook,rewrite)
Path(sys.argv[2]).write_text(s)
print(hashlib.sha256(s.encode()).hexdigest())
