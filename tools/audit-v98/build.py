"""Reproduce the exact-ready-road transport candidate; all sampling stays at V97 precision.
Only the final GPU vertex representation travels between the worker and renderer.
Never publishes. Input hashes are the immutable V97 release, not a mutable dist alias.
"""
from pathlib import Path
import hashlib,re
root=Path(__file__).resolve().parents[2];dist=root/'dist'
sha=lambda b:hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
rp='rally-579509b4ba501fdb.js';wp='world-geometry-worker-a030aaa26fbb87cd.js'
src=(dist/rp).read_text();wb=(dist/wp).read_text()
assert sha(src)=='579509b4ba501fdbff1dfb90d42ca8ddbb348fe95a09b442cfe638c2901886d8'
assert sha(wb)=='a030aaa26fbb87cdbc5af958bd471ab6ebccb30dd70bcaf382d7f1c95d99328b'
def one(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b,1)
a=src.index(' function roadMeshV69(gl,data){');r=src[a:src.index(' function farShoulderSafeV69',a)]
# Reuse the original compact road-topology proof, verbatim, over original doubles.
l=r.index('   const n=data.length/52,ids=[]');h=r.index('   if(reduced>0){')
cert='function certifyRoadShouldersV98(data){\n'+r[l:h]+'''   if(!reduced)return null;
   return {indices:data.length/13<65537?new Uint16Array(ids):new Uint32Array(ids),maxErr};
}
'''
pack='''// OPEN_WORLD_ROAD_WIRE_V98: same original doubles through bounds and shoulder
// certification; convert only the final 20 GPU attributes as makeMesh already did.
function packRoadWireV98(data,lean){
 const n=data.length/13;
 if(!Number.isInteger(n)||n%4||data.transition.length!==n*7)throw Error('Invalid source road');
 const verts=new Float32Array(n*20);
 if(!n)return {roadWireV98:1,verts,bounds:null,low:null};
 const bounds=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];
 for(let i=0;i<n;++i){const k=i*13,j=i*20,z=data[k+2],dz=Math.abs(data[k+12]);
  if(data[k]<bounds[0])bounds[0]=data[k];if(data[k]>bounds[3])bounds[3]=data[k];
  if(data[k+1]<bounds[1])bounds[1]=data[k+1];if(data[k+1]>bounds[4])bounds[4]=data[k+1];
  if(z-dz<bounds[2])bounds[2]=z-dz;if(z+dz>bounds[5])bounds[5]=z+dz;
  for(let a=0;a<13;++a)verts[j+a]=data[k+a];for(let a=0;a<7;++a)verts[j+13+a]=data.transition[i*7+a];
 }
 return {roadWireV98:1,verts,bounds,low:lean?certifyRoadShouldersV98(data):null};
}
'''
# Both the fallback and the ready road draw with the original VAO/IBO code.
def common(s):
 s=one(s,'function makeMesh(gl,data,skipAnalyticLake=false,pageTarget=null){\n if(!data.length)return null;const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity],',
     cert+pack+'''function makeMesh(gl,data,skipAnalyticLake=false,pageTarget=null){
 const wire=data.roadWireV98===1;
 if(!(wire?data.verts.length:data.length))return null;const lo=wire?data.bounds.slice(0,3):[Infinity,Infinity,Infinity],hi=wire?data.bounds.slice(3):[-Infinity,-Infinity,-Infinity],''')
 s=one(s,'weighted=data.transition?.length===data.length/13*7, stride=weighted?20:13,vertices=data.length/13,N=data.gridN||0,','weighted=wire||data.transition?.length===data.length/13*7, stride=weighted?20:13,vertices=wire?data.verts.length/20:data.length/13,N=data.gridN||0,')
 s=one(s,'const verts=new Float32Array(vertices*stride),short=vertices<65537,indices=', 'const verts=wire?data.verts:new Float32Array(vertices*stride),short=vertices<65537,indices=')
 s=one(s,' for(let i=0;i<data.length;i+=13){\n  const dz=Math.abs(data[i+12])',' if(!wire){for(let i=0;i<data.length;i+=13){\n  const dz=Math.abs(data[i+12])')
 s=one(s,' else verts.set(data);\n // 2.25', ' else verts.set(data);}\n // 2.25')
 newr=r[:l]+"   const wire=data.roadWireV98===1,low=wire?data.low:certifyRoadShouldersV98(data);\n"+r[h:]
 newr=one(newr,'if(reduced>0){const short=m.indexType===5123,d=short?new Uint16Array(ids):new Uint32Array(ids);','if(low){const d=low.indices;')
 newr=one(newr,'m.lowMaxError=maxErr','m.lowMaxError=low.maxErr')
 newr=one(newr,'const w=data.transition?.length===data.length/13*7','const w=wire||data.transition?.length===data.length/13*7')
 s=one(s,r,newr)
 return one(s,'worldFaciesSampleV65,packWorldFaciesV65,SHOULDER,','worldFaciesSampleV65,packWorldFaciesV65,packRoadWireV98,SHOULDER,')
src=common(src);wb=common(wb)
# Immutable identity alone isn't sufficient when an old worker is cached separately.
fp='5e50e9ac9554c8181e754b65ec0bcd6980069339add68f977e30f6b443dbe407'
newfp=sha('ready road v98:'+fp+':'+cert+pack)
src=one(src,fp,newfp);wb=one(wb,fp,newfp)
wb=one(wb,';let world=null,assets={};\nroot.onmessage=', ';let world=null,assets={},wire=0;\nroot.onmessage=')
wb=one(wb,"assets=msg.assets||{};root.__rallyEvent=msg.event;Greenvale=initEvent();root.postMessage({type:'ready',fingerprint});","assets=msg.assets||{};wire=msg.roadWireV98===1||msg.roadWireV98===2?msg.roadWireV98:0;root.__rallyEvent=msg.event;Greenvale=initEvent();root.postMessage({type:'ready',fingerprint,roadWireV98:wire});")
wb=one(wb,'b=Float64Array.from(road),c=Float64Array.from(road.transition||[]);\n root.postMessage', '''b=wire?null:Float64Array.from(road),c=wire?null:Float64Array.from(road.transition||[]),
       roadWire=wire&&opts.needRoad?r.packRoadWireV98(road,wire===2):null;
 if(wire){const transfers=[a.buffer,f.buffer,objectPack.verts.buffer,objectPack.indices.buffer];
  if(roadWire){transfers.push(roadWire.verts.buffer);if(roadWire.low)transfers.push(roadWire.low.indices.buffer);}
  if(decor)transfers.push(decor.rows.buffer,decor.verge.buffer);
  root.postMessage({type:'result',id:msg.id,terrain:a,gridN:terrain.gridN,facies:f,roadWire,features:opts.decorOnly?[]:features,objectPack,decor},transfers);return;}
 root.postMessage''')
src=one(src,'workerURL,assets={},event=false,decorRadius=0}={}){','workerURL,assets={},event=false,decorRadius=0,roadWireV98=0}={}){')
src=one(src,'decorRadius:pcActive?pcWake+32:0})||null;','decorRadius:pcActive?pcWake+32:0,roadWireV98:leanWorld?2:1})||null;')
src=one(src,'if(msg.fingerprint!==fingerprint){stop(true);return;}','if(msg.fingerprint!==fingerprint||(roadWireV98&&msg.roadWireV98!==roadWireV98)){stop(true);return;}')
src=one(src,"worker.postMessage({type:'init',seed,assets,event});","worker.postMessage({type:'init',seed,assets,event,roadWireV98});")
src=one(src," function received(state,msg){if(closed)return;",''' // Fail closed to the existing synchronous tile builder, without partially installing a bad job.
 function validRoadWireV98(p,requested){
  if(!requested)return p===null;
  if(!p||p.roadWireV98!==1||!(p.verts instanceof Float32Array)||p.verts.length%80)return false;
  const n=p.verts.length/20;
  if(!n)return p.bounds===null&&p.low===null;
  const b=p.bounds;
  if(!Array.isArray(b)||b.length!==6||!b.every(Number.isFinite)||b[0]>b[3]||b[1]>b[4]||b[2]>b[5])return false;
  if(!p.low)return p.low===null;
  const d=p.low.indices;
  if(!(roadWireV98===2&&Number.isFinite(p.low.maxErr)&&p.low.maxErr>=0&&p.low.maxErr<=.16&&
   (n<65537?d instanceof Uint16Array:d instanceof Uint32Array)&&d.length>0&&d.length%6===0&&d.length<n*1.5))return false;
  // Only compact shoulder replacements carry this small index patch. The full-detail
  // index buffer is generated locally and never needs a vertex-by-vertex validation.
  for(let i=0;i<d.length;i++)if(d[i]>=n)return false;
  return true;
 }
 function received(state,msg){if(closed)return;''')
src=one(src,'||!(msg.road instanceof Float64Array)||!(msg.transition instanceof Float64Array))','||(!roadWireV98&&(!(msg.road instanceof Float64Array)||!(msg.transition instanceof Float64Array))))')
src=one(src,'||msg.road.length%52!==0||msg.transition.length!==msg.road.length/13*7||','||(roadWireV98?!validRoadWireV98(msg.roadWire,opts.needRoad):msg.road.length%52!==0||msg.transition.length!==msg.road.length/13*7)||')
src=one(src,'msg.road.transition=msg.transition;', 'if(!roadWireV98)msg.road.transition=msg.transition;')
src=one(src,'road:opts.needRoad?msg.road:null,','road:opts.needRoad?(roadWireV98?msg.roadWire:msg.road):null,')
wnew='world-geometry-worker-'+sha(wb)[:16]+'.js';src=one(src,wp,wnew)
rnew='rally-'+sha(src)[:16]+'.js'
html=dist/'index.html';old=html.read_text();old=re.sub(r'<title>Rally World V98 ','<title>Rally World V97 ',old,count=1);old=re.sub(r'<script src="rally-[a-f0-9]{16}\.js">',f'<script src="{rp}">',old,count=1)
assert sha(old)=='b4df2de22d4a3073549fa052c102a2332731c0cf048ab7f9285eeeaf4b465f78'
(dist/wnew).write_text(wb);(dist/rnew).write_text(src);(dist/'rally.js').write_text(src)
html.write_text(old.replace('<title>Rally World V97 ','<title>Rally World V98 ',1).replace('src="'+rp+'"','src="'+rnew+'"',1))
print('V98 runtime',rnew,sha(src),'worker',wnew,sha(wb),'fingerprint',newfp)
