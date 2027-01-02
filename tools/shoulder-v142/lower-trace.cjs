// Fast candidate using the actual captured V141 geometry and the exact helper
// in the unchanged V141 worker, with the strict V142 lowering-only guard.
'use strict';const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist'),stageId=process.argv[2],pre=path.join(base,'rally-v142-shoulder/proof/'+stageId+'-before'),out=path.join(base,'rally-v142-shoulder/proof/'+stageId+'-preview');
const t=JSON.parse(fs.readFileSync(pre+'.json')),bytes=Buffer.from(fs.readFileSync(pre+'.bin'));A.equal(t.stage,stageId);
const source=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v141.js'),'utf8'),anchor=' // Terrain: one world-space tile grid, no intersecting corridor strip on a';
const m={exports:{}};new Function('module','globalThis',source.replace('G.RallyFullWRCBuilder={build,makeCourse,terrainModel,attachHeight};','G.RallyFullWRCBuilder={build,makeCourse,terrainModel,attachHeight,foldRepairV141};').replace(anchor,' {const ribbon=new Float32Array(floats);let out=0;for(const p of parts){ribbon.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":ribbon.buffer};}\n'+anchor))(m,{});
const B=m.exports,stage=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages.find(x=>x.id===stageId),p=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
const f=path.join(root,'assets/full-wrc-v136',stageId+'.json.gz');if(fs.existsSync(f))p.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));
const a=B.build(JSON.parse(JSON.stringify(stage)),p),course=a['course.json'],ribbon=new Float32Array(a['earth.raw']),terrain=B.terrainModel(course,p),repair=B.foldRepairV141(course.road,terrain,stage.palette[1],true);
const V=t.commands.find(q=>q[0]==='bufferData'&&q[1]===34962&&q[2]?.n>1000000)[2],I=t.commands.find(q=>q[0]==='bufferData'&&q[1]===34963&&q[2]?.n>1000000)[2];
A.equal(V.b,0);A.equal(V.n,I.b);const v=new Float32Array(bytes.buffer,bytes.byteOffset+V.b,V.n/4),before=new Float32Array(v);
A(ribbon.length<v.length);let changed=0,neg0=0,neg1=0,anch=0,maxDelta=0,dup=0,maxGap=0,oldError=0,newError=0,near=0;const map=new Map(),eye=t.eye;
for(let k=0;k<ribbon.length;k+=12){
 for(const j of [0,1,2,6,7,11])A.equal(v[k+j],ribbon[k+j],'production ribbon mismatch');
 if(v[k+11]!==2)continue;
 if(v[k+5]<0)neg0++;const z=v[k+2],o=v[k+6];
 if(repair.edit(v,k)){
  v[k+2]=Math.min(z,v[k+2]);changed++;if(o===0){anch++;A.equal(v[k+2],z);}
  A(v[k+2]<=z);maxDelta=Math.max(maxDelta,z-v[k+2]);
  const id=[before[k],before[k+1],before[k+2],before[k+6],before[k+7]].join(',');
  if(map.has(id)){dup++;maxGap=Math.max(maxGap,Math.abs(map.get(id)-v[k+2]));}else map.set(id,v[k+2]);
  if(Math.hypot(v[k]-eye[0],v[k+1]-eye[1])<25){const q=terrain.nearest(v[k],v[k+1],2),h=terrain.height(v[k],v[k+1],q,true);oldError+=Math.abs(z-h);newError+=Math.abs(v[k+2]-h);near++;}
 }
 if(v[k+5]<0)neg1++;
}
A(maxDelta<=.8501&&maxGap===0&&neg1<=neg0);
for(let k=0;k<v.length;k+=12)if(k>=ribbon.length||before[k+11]!==2)for(let j=0;j<12;j++)A.equal(v[k+j],before[k+j]);
const report={stageId,station:t.d,vertices:v.length/12,ribbonVertices:ribbon.length/12,changed,negBefore:neg0,negAfter:neg1,exactRoadEdgeAnchors:anch,duplicateChangedVertices:dup,maxGap,maxDeltaZ:maxDelta,allShoulderZNonIncreasing:true,oldPhysicalError:oldError/near,newPhysicalError:newError/near,near};
fs.writeFileSync(out+'.bin',bytes);fs.writeFileSync(out+'.json',JSON.stringify(t));fs.writeFileSync(out+'-mesh.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
