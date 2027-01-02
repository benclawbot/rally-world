'use strict';
// Full builder parity, one stage at a time, retaining only digest/road ribbon
// across versions (no doubling giant far terrain arrays).
const fs=require('fs'),path=require('path'),zlib=require('zlib'),A=require('assert/strict'),crypto=require('crypto'),{performance}=require('perf_hooks');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist');
const old=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v140.js'),'utf8'),now=fs.readFileSync(path.join(base,'rally-v141-seam/worker.js'),'utf8');
function load(src){const m={exports:{}};new Function('module','globalThis',src)(m,{});return m.exports;}
const before=load(old),after=load(now),manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages;
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),json=s=>sha(JSON.stringify(s)),u8=x=>Buffer.from(x.buffer,x.byteOffset,x.byteLength);
function payload(stage){const d=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
 for(const [dir,name] of [['full-wrc-v135','visualTerrain'],['full-wrc-v136','landCover'],['full-wrc-v139','visualTerrainHighRes']]){
  const f=path.join(root,'assets',dir,stage.id+'.json.gz');if(fs.existsSync(f))d[name]=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));
 }
 const raw=zlib.gunzipSync(fs.readFileSync(path.join(root,stage.houseFile)));
 d.house=new Float32Array(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));return d;
}
function fingerprint(B,s){
 let t=performance.now(),stage=JSON.parse(JSON.stringify(s)),d=payload(stage),a=B.build(stage,d),r=a['ranges.json'],v=new Float32Array(a['earth.raw']),course=a['course.json'];
 // Number of original road ribbon pages; first nroad marker in each page.
 let pageCount=Math.ceil((course.road.length-53-10)/64);A(pageCount>0&&r.length>pageCount);
 for(let i=0;i<pageCount;i++)A(r[i][2]>0);
 const end=(r[pageCount-1][1]+r[pageCount-1][3])*12;
 const full=new Float32Array(v.subarray(0,end)),nonShoulder=crypto.createHash('sha256');
 for(let i=0;i<pageCount;i++){const row=r[i],a=row[1]*12,b=(row[1]+row[2])*12;nonShoulder.update(u8(v.subarray(a,b)));}
 nonShoulder.update(u8(v.subarray(end)));
 const meta={course:json(course),ranges:json(r),groves:json(a['grove.json']),groveArray:sha(new Uint8Array(a['grove.raw'])),stats:json(a.fullWrcStats),nonShoulder:nonShoulder.digest('hex'),allVertices:v.length/12};
 const result={meta,ribbon:full,elapsedMs:Math.round(performance.now()-t),end:end/12,heapMB:Math.round(process.memoryUsage().heapUsed/1048576)};
 // a, v and d become unreachable when this function returns
 return result;
}
const ids=process.argv.slice(2);const chosen=ids.length?manifest.filter(s=>ids.includes(s.id)):manifest.filter(s=>s.rallyId==='corsica'||s.rallyId==='monte-carlo'||['portugal-ss02','germany-ss02','sweden-ss08'].includes(s.id));
const results=[];
for(const stage of chosen){
 const old=fingerprint(before,stage);if(global.gc)global.gc();
 const next=fingerprint(after,stage);if(global.gc)global.gc();
 A.deepEqual(old.meta,next.meta,stage.id+' non-shoulder/physical/ground objects changed');A.equal(old.end,next.end);
 const u=old.ribbon,v=next.ribbon;A.equal(u.length,v.length);
 let changed=0,negBefore=0,negAfter=0,noFinite=0,maxZ=0,anchors=0,dup=0,maxGap=0;const map=new Map();
 for(let i=0;i<u.length;i+=12){
  const tag=u[i+11];A.equal(v[i+11],tag);A.equal(u[i],v[i]);A.equal(u[i+1],v[i+1]);
  let change=false;for(let j=0;j<12;j++){if(u[i+j]!==v[i+j])change=true;if(!Number.isFinite(v[i+j]))noFinite++;}
  if(tag===1)A(!change);if(change)changed++;
  if(tag===2){
   if(u[i+6]===0){anchors++;A.equal(u[i+2],v[i+2]);}
   if(u[i+5]<0)negBefore++;if(v[i+5]<0){negAfter++;A(u[i+5]<0);}
   maxZ=Math.max(maxZ,Math.abs(u[i+2]-v[i+2]));
   const k=[u[i],u[i+1],u[i+2],u[i+6],u[i+7]].join(',');if(map.has(k)){dup++;maxGap=Math.max(maxGap,Math.abs(map.get(k)-v[i+2]));}else map.set(k,v[i+2]);
  }
 }
 A(noFinite===0&&maxGap===0&&maxZ<=.85015);
 const row={id:stage.id,...old.meta,allNonShoulderDataExact:true,roadVertexXYAndTagExact:true,ribbonVertices:old.end,changed,negBefore,negAfter,anchors,duplicates:dup,maxSharedGap:maxGap,maxDeltaZ:maxZ,oldMs:old.elapsedMs,newMs:next.elapsedMs,heapMB:[old.heapMB,next.heapMB]};
 results.push(row);console.log(JSON.stringify(row));if(global.gc)global.gc();
 fs.writeFileSync(path.join(base,'rally-v141-seam/proof/full-worker-geometry.json'),JSON.stringify(results,null,2));
}
console.log('PASS',results.length,'complete original/final worker builds incl all downstream terrain, grove/colliders/stats');
