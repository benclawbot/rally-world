'use strict';
/* Run the actual worker's deterministic selected-stage road/shoulder
   builder on EVERY shipped affected mountain route. The only test
   instrumentation is returning the exact road pages at their end, before
   costly distant/scenery generation. Full SS14 runtime/native gate separately
   compared all uploaded geometry and indices; no claim all 20 full scenes rendered. */
const fs=require('fs'),path=require('path'),vm=require('vm'),zlib=require('zlib'),assert=require('assert/strict'),{performance}=require('perf_hooks'),crypto=require('crypto');
const base=path.resolve(__dirname,'../..'),root=path.join(base,'rally-v136-cloud/dist');
const baseSource=fs.readFileSync(path.join(root,'full-wrc-stage-worker-v140.js'),'utf8'),candidateSource=fs.readFileSync(path.join(base,'rally-v141-seam/worker.js'),'utf8'),embedded=fs.readFileSync(path.join(base,'rally-v141-seam/candidate.js'),'utf8');
function part(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert(i>=0&&j>i);return s.slice(i,j);}
const a=part(candidateSource,'function foldRepairV141(','function attachHeight('),e=part(embedded,'function foldRepairV141(','function attachHeight(');
assert.equal(a,e,'actual worker/runtime builder mismatch');
// Remove only the three intentional insertions. Everything else in worker,
// including route generation, physical terrain, full scenery, collisions,
// house/tree placement and mesh topology source, must be EXACT.
const inserted=fs.readFileSync(path.join(__dirname,'fold-repair.js'),'utf8')+'\n';
const stripped=candidateSource.replace(inserted,'').replace(' const foldRepair=foldRepairV141(rows,terrain,base,mountain&&kind!=="swe");\n','').replace('  if(foldRepair)for(let k=nr*12;k<geo.length;k+=12)foldRepair.edit(geo,k);\n','');
assert.equal(stripped,baseSource,'nonshoulder builder source changed');
function load(src,short=true){
 const anchor=' // Terrain: one world-space tile grid, no intersecting corridor strip on a';
 if(short){
  assert.equal(src.split(anchor).length,2);
  src=src.replace(anchor,' const earth=new Float32Array(floats);let out=0;for(const p of parts){earth.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":earth.buffer};\n'+anchor);
  // Actual full worker declares earth later in same scope: avoid duplicate lexical name.
  src=src.replace('const earth=new Float32Array(floats);let out=0;for(const p of parts){earth.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":earth.buffer};','{const ribbon=new Float32Array(floats);let out=0;for(const p of parts){ribbon.set(p,out);out+=p.length;}return {"course.json":c,"ranges.json":ranges,"earth.raw":ribbon.buffer};}');
 }
 const local={};const module={exports:{}};new Function('module','globalThis',src)(module,local);return module.exports;
}
const stages=JSON.parse(fs.readFileSync(path.join(root,'assets/full-wrc-v132/manifest.json'))).stages,select=stages.filter(s=>['monte-carlo','corsica'].includes(s.rallyId)||['portugal-ss02','germany-ss02','sweden-ss08'].includes(s.id));
assert.equal(select.length,20);const old=load(baseSource),now=load(candidateSource),hash=s=>crypto.createHash('sha256').update(s).digest('hex');
const report=[];
function data(stage){const p=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,stage.fullPack))));
 const land=path.join(root,'assets/full-wrc-v136',stage.id+'.json.gz');if(fs.existsSync(land))p.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(land)));
 // The physical support function used by the shoulder edit reads original
 // terrain in fullPack, NOT the separate visual DEM layers or houses.
 return p;
}
for(const source of select){
 const stage=JSON.parse(JSON.stringify(source));const p=data(stage),start=performance.now();
 const A=old.build(JSON.parse(JSON.stringify(stage)),p),msOld=performance.now()-start,mid=performance.now(),B=now.build(JSON.parse(JSON.stringify(stage)),p),msNow=performance.now()-mid;
 const c=A['course.json'],d=B['course.json'];assert.equal(JSON.stringify(c),JSON.stringify(d),stage.id+' course/route/solid changed');assert.equal(JSON.stringify(A['ranges.json']),JSON.stringify(B['ranges.json']),stage.id+' page ranges / index topology changed');
 const v0=new Float32Array(A['earth.raw']),v1=new Float32Array(B['earth.raw']);assert.equal(v0.length,v1.length);
 const enabled=['monte-carlo','corsica'].includes(stage.rallyId)&&stage.typ!=='swe';
 let changed=0,shoulder=0,anchors=0,neg0=0,neg1=0,maxDelta=0,dup=0,gap=0,downNew=0,maxNormals=0,invalid=0;
 const map=new Map;
 for(let i=0;i<v0.length;i+=12){
  const tag=v0[i+11];assert.equal(tag,v1[i+11]);assert.equal(v0[i],v1[i]);assert.equal(v0[i+1],v1[i+1]);
  let moved=false;for(let j=0;j<12;j++){if(!Number.isFinite(v1[i+j]))invalid++;if(v1[i+j]!==v0[i+j])moved=true;}
  if(moved)changed++;
  if(tag!==2||!enabled){assert(!moved,stage.id+' road/control/scenery changed');continue;}
  shoulder++;
  if(v0[i+6]===0){anchors++;assert.equal(v0[i+2],v1[i+2],stage.id+' road edge moved');}
  if(v0[i+5]<0)neg0++;if(v1[i+5]<0)neg1++;
  if(v1[i+5]<0&&v0[i+5]>=0)downNew++;
  maxDelta=Math.max(maxDelta,Math.abs(v0[i+2]-v1[i+2]));
  if(moved)maxNormals=Math.max(maxNormals,Math.abs(Math.hypot(v1[i+3],v1[i+4],v1[i+5])-1));
  const k=[v0[i],v0[i+1],v0[i+2],v0[i+6],v0[i+7]].join(',');
  if(map.has(k)){dup++;gap=Math.max(gap,Math.abs(v1[i+2]-map.get(k)));}else map.set(k,v1[i+2]);
 }
 assert.equal(invalid,0);assert.equal(downNew,0);assert(maxDelta<=.85015);assert(gap===0);assert(maxNormals<1e-6);
 // A residual older inverted face is allowed only if its geometry and normal
 // are unchanged; report explicitly rather than hide it.
 const status={id:stage.id,type:stage.typ,enabled,length:stage.length,vertices:v0.length/12,shoulder,changed,anchors,negativeBefore:neg0,negativeAfter:neg1,maxDeltaZ:maxDelta,duplicateAnchors:dup,maxSharedGap:gap,newDownNormals:downNew,nonfinite:invalid,normalizedChangedError:maxNormals,roadAndCourseExact:true,rangesExact:true,msOld:Math.round(msOld),msCandidate:Math.round(msNow)};
 report.push(status);console.log(JSON.stringify(status));if(global.gc)global.gc();
}
const total={routes:report.length,affected:report.filter(r=>r.enabled).length,controls:report.filter(r=>!r.enabled).length,vertices:report.reduce((s,r)=>s+r.vertices,0),changedVertices:report.reduce((s,r)=>s+r.changed,0),anchors:report.reduce((s,r)=>s+r.anchors,0),oldDownNormals:report.reduce((s,r)=>s+r.negativeBefore,0),remainingDownNormals:report.reduce((s,r)=>s+r.negativeAfter,0),duplicateAnchors:report.reduce((s,r)=>s+r.duplicateAnchors,0),maxDeltaZ:Math.max(...report.map(r=>r.maxDeltaZ)),maxSharedGap:Math.max(...report.map(r=>r.maxSharedGap)),noNewDownNormals:true,nonfinite:0,allRoadAndCourseExact:true,rangesExact:true,workerAndEmbeddedExact:true,allNonShoulderSourceExact:true,workerSha256:hash(candidateSource),runtimeSha256:hash(embedded),stages:report};
fs.writeFileSync(path.join(base,'rally-v141-seam/proof/all-mountain-geometry.json'),JSON.stringify(total,null,2));console.log('PASS',JSON.stringify({...total,stages:undefined}));
