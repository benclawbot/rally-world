#!/usr/bin/env python3
"""Measured Monte Carlo SS09 far horizon pilot. One optional authenticated
asset; exact actual original outer seam validated on renderer entry. Separate
far-depth pass, preserve existing 4096m projection + near geometry.
"""
from pathlib import Path
import sys,json,hashlib,re
P=Path(__file__).resolve().parent
meta=json.loads((P/'mesh-proof.json').read_text())
asset='assets/full-wrc-horizon-v144/monte-ss09-horizon-mesh.bin.gz'
def patch(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:80],s.count(a))
  s=s.replace(a,b,1)
 # V142/V144 loader sidecar list may grow. Preserve its exact fields and
 # append the optional authenticated horizon last, so existing indexes stay.
 ma=re.search(r'  const results=await Promise\.allSettled\(\[route,houses,visuals,cover,finer(?:,[a-zA-Z]+)*\]\);',s)
 if not ma:raise ValueError('full stage sidecar anchor')
 old=ma.group();idx=old.count(',')+1
 new=f"""  const horizon=stage.id==='monte-carlo-ss09'&&RallyVisualV124.opts.horizon&&globalThis.crypto?.subtle?bytes('{asset}','{meta["sha256"]}',6000).then(unpack).catch(error=>{{console.warn('Measured horizon unavailable:',error.message);return null;}}):null;
 {old[:-3]},horizon]);"""
 # construct explicitly to avoid trailing ]); duplication
 new=new.splitlines()[0]+'\n'+old.replace(']);',',horizon]);')
 rep(old,new)
 rep("  assets['course.json'].fullWrcStats=assets.fullWrcStats;",f"""  assets['course.json'].fullWrcStats=assets.fullWrcStats;
  if(results[{idx}]?.status==='fulfilled'&&results[{idx}].value)assets['horizon.mesh.v144']=results[{idx}].value;""")
 # Reuse existing advanced setting storage/UI and explicit URL override.
 m=re.search(r"const key='rally.visual124',defaults=\{[^}]+\};",s)
 if not m:raise ValueError('visual settings defaults anchor')
 rep(m.group(),m.group().replace('};',',horizon:false};'))
 rep("if(q.get('csm124')==='1')opts.csm=true;","if(q.get('csm124')==='1')opts.csm=true;if(q.get('horizon144')==='1'||q.get('horizon144')==='0')opts.horizon=q.get('horizon144')==='1';")
 for key in ['["ao","temporal","sharp","ssr","grain","csm","clouds","lens","dof","weatherGrade"]','["ao","temporal","sharp","ssr","grain","csm","clouds","lens","dof","weatherGrade","atmosphere"]']:
  if s.count(key)==1:
   rep(key,key[:-1]+',"horizon"]');break
 else:raise ValueError('gamepad advanced option order')
 rep('function Hs(r,e){let abandonedRendererV95=false;','''// RW_MEASURED_HORIZON_V144: immutable measured-data background, exact seam
 // certificate. No near physics, geometry, road, collision or camera changes.
const RallyMeasuredHorizonV144=(()=>{
 function decode(raw,course,earth){
  if(course?.stage?.id!=='monte-carlo-ss09'||!raw||!earth||raw.byteLength<32||raw.byteLength>300000)return null;
  try{
   const dv=new DataView(raw),magic=String.fromCharCode(...new Uint8Array(raw,0,8)),nv=dv.getUint32(8,true),ni=dv.getUint32(12,true),ns=dv.getUint32(16,true),base=dv.getFloat64(24,true);
   if(magic!=='RWHOR002'||nv!==7442||ni!==43116||ns!==596||raw.byteLength!==32+24*nv+2*ni+12*ns||Math.abs(base-course.baseElevation)>1e-6)return null;
   const verts=new Float32Array(raw,32,nv*6),idx=new Uint16Array(raw,32+24*nv,ni),cert=new Float32Array(raw,32+24*nv+2*ni,ns*3);
   if(!verts.every(Number.isFinite)||idx.some(i=>i>=nv)||!cert.every(Number.isFinite))return null;
   // Exact current stage seam, after existing terrain preparation.
   const wanted=new Map,found=new Set;let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity;
   for(let i=0;i<cert.length;i+=3){const a=cert[i],b=cert[i+1];wanted.set(a+','+b,cert[i+2]);minX=Math.min(minX,a);maxX=Math.max(maxX,a);minY=Math.min(minY,b);maxY=Math.max(maxY,b);}
   const v=new Float32Array(earth);for(let i=0;i<v.length;i+=12){if(v[i+11]!==2||v[i]<minX||v[i]>maxX||v[i+1]<minY||v[i+1]>maxY||v[i]%32||v[i+1]%32)continue;const k=v[i]+','+v[i+1];if(!wanted.has(k))continue;if(v[i+2]!==wanted.get(k))return null;found.add(k);}
   if(found.size!==ns||wanted.size!==ns)return null;
   return {verts,idx,base,seam:found.size};
  }catch{return null;}
 }
 function make(gl,compile,data,hdr){
  if(!data)return null;
  const p=compile("Measured stage horizon V144",`#version 300 es
precision highp float;
layout(location=0)in vec3 pos;
layout(location=1)in vec3 smoothN;
uniform mat4 vp;
out vec3 P,N;
void main(){
 P=pos;N=smoothN;
 gl_Position=vp*vec4(pos,1.);
 // Real stage camera perspective x/y/w unchanged. Only this background
 // pass maps 600–160000m depth to the buffer; depth clears before near draw.
 const float zNear=600.,zFar=160000.;
 gl_Position.z=(zFar+zNear)/(zFar-zNear)*gl_Position.w-2.*zFar*zNear/(zFar-zNear);
}`,`#version 300 es
precision highp float;
in vec3 P,N;
uniform vec4 eye,rwStageWx,rwStageClock;
uniform vec3 sunlight,air,ambientLight,keyLight;
uniform float baseElevation;
out vec4 pixel;
void main(){
 vec3 n=normalize(N);
 float absoluteHeight=P.z+baseElevation;
 float exposed=smoothstep(.06,.48,1.-n.z);
 float treeline=smoothstep(1850.,2450.,absoluteHeight);
 vec3 meadow=vec3(.23,.31,.16);
 vec3 rock=vec3(.37,.35,.31);
 vec3 land=mix(meadow,rock,max(exposed,.82*treeline));
 float snow=smoothstep(1900.,2720.,absoluteHeight)*(1.-.72*exposed);
 land=mix(land,vec3(.74,.77,.79),snow);
 vec3 flux=max(vec3(.003),ambientLight*.70+keyLight*.42*max(0.,dot(n,sunlight)));
 vec3 lit=land*sqrt(flux);
 float dist=length(P-eye.xyz);
 // Distant measured topography under same real stage sun and weather;
 // clear aerial scattering is modest blue, rain/fog remain opaque.
 float sigma=.000026+.000075*rwStageWx.x+.0018*rwStageWx.w+.0008*rwStageClock.x;
 float trans=exp(-dist*sigma);
 vec3 distantAir=air*mix(vec3(.76,.87,.99),vec3(1.),clamp(rwStageWx.w+rwStageWx.x,0.,1.));
 vec3 col=sqrt(max(vec3(0.),mix(distantAir*distantAir,lit*lit,trans)));
 pixel=vec4(${hdr?'col*col':'col'},1.);
}`);
  const vao=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();
  if(!vao||!vb||!ib)return null;
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,data.verts,gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,24,0);
  gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.FLOAT,false,24,12);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,data.idx,gl.STATIC_DRAW);gl.bindVertexArray(null);
  return {draw(frame,L){
   if(!frame.weather?.stageWeatherV124)return false;
   gl.useProgram(p.p);gl.uniformMatrix4fv(p.u.vp,false,L);gl.uniform4f(p.u.eye,...frame.eye);
   gl.uniform1f(p.u.baseElevation,data.base);
   RallyStageWeatherV124.uniforms(gl,p.u,frame.weather);
   gl.bindVertexArray(vao);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.depthFunc(gl.LESS);
   gl.drawElements(gl.TRIANGLES,data.idx.length,gl.UNSIGNED_SHORT,0);
   // Preserve colour for close-world occlusion, restore exact original depth
   // and camera projection. One separate far background mesh draw, no SSR.
   gl.clear(gl.DEPTH_BUFFER_BIT);gl.bindVertexArray(null);return true;
  }};
 }
 return {decode,make};
})();
globalThis.RallyMeasuredHorizonV144=RallyMeasuredHorizonV144;
function Hs(r,e){let abandonedRendererV95=false;''')
 rep('const farMeshV130=worldMode?RallyFarTerrainV130.make(t,h,RallyWorldWeather.farDataV130,l,hdr):null;','''const farMeshV130=worldMode?RallyFarTerrainV130.make(t,h,RallyWorldWeather.farDataV130,l,hdr):null;
 const stageHorizonV144=worldMode||!RallyVisualV124.opts.horizon?null:(()=>{try{return RallyMeasuredHorizonV144.make(t,h,RallyMeasuredHorizonV144.decode(e['horizon.mesh.v144'],e['course.json'],e['earth.raw']),hdr);}catch(error){console.warn('Measured horizon renderer unavailable:',error.message);return null;}})();''')
 rep(' const drawPlane=RallyStage.landscapePlanes(L,new Float64Array(24),E===0?(l?2.4:3.5):E===1?2.2:3.5);',''' let backgroundDoneV144=false;
 if(E===0&&stageHorizonV144&&RallyVisualV124.opts.horizon&&x.weather?.stageWeatherV124&&x.weather.fog<.42&&x.weather.rain<.75){
  t.useProgram(p.p);M(p.u.skyRay,R);if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);background(p);
  backgroundDoneV144=stageHorizonV144.draw(x,L);t.bindVertexArray(ce);
 }
 const drawPlane=RallyStage.landscapePlanes(L,new Float64Array(24),E===0?(l?2.4:3.5):E===1?2.2:3.5);''')
 # V144 inserts atmosphere cleanup finally immediately after sky. Locate
 # within stage kn branch, preserving its cleanup exactly.
 tail=' t.useProgram(p.p);M(p.u.skyRay,R);if(p.u.skyCapture)t.uniform1i(p.u.skyCapture,E);background(p);'
 z=s.index('const drawPlane=RallyStage.landscapePlanes(L')
 k=s.index(tail,z,s.index('function background(program)',z))
 s=s[:k]+' if(!backgroundDoneV144){'+tail.strip()+'}'+s[k+len(tail):]
 return s
if __name__=='__main__':
 a,b=map(Path,sys.argv[1:]);b.write_text(patch(a.read_text()),encoding='utf8',newline='\n');print(hashlib.sha256(b.read_bytes()).hexdigest())
