'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const s=fs.readFileSync('dist/rally.js','utf8');
const f=vm.runInNewContext(s.slice(s.indexOf('const RallyRootRangeV108='),s.indexOf('const rallyGeometryWorkerFileV85='))+';RallyRootRangeV108;');
let seed=243,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/2**32);
let rejected=0,roots=0;
for(let n=0;n<30000;n++){
 const x=(rand()-.5)*32000,z=(rand()-.5)*18000,r=rand()*2100,minX=x+(rand()-.5)*4200,minZ=z+(rand()-.5)*4200,maxX=minX+rand()*256,maxZ=minZ+rand()*256;
 if(f(x,z,minX,minZ,maxX,maxZ,r)){rejected++;for(let i=0;i<16;i++){const a=minX+(maxX-minX)*rand(),b=minZ+(maxZ-minZ)*rand();
 assert(Math.hypot(a-x,b-z)>r);roots++;}}
}
for(let i=0;i<1000;i++){const x=rand()*32000,z=rand()*18000,r=rand()*2000,a=rand()*Math.PI*2,bx=x+r*Math.cos(a),bz=z+r*Math.sin(a);
 assert(!f(x,z,bx,bz,bx,bz,r),'range boundary must fail open');}
assert(!f(0,0,1000,1000,1200,1200,Infinity));
assert(!f(0,0,NaN,1,2,3,50));
// Extract actual page batching code, not a duplicate implementation. Exhaust
// every 16-bit visibility mask for both extension and no-extension paths.
const code=s.slice(s.indexOf('function submitPagesV69(){'),s.indexOf('// WORLD_RANGE_DIAGNOSTIC_V66:'));
function fixture(multi){const ranges=[],calls={n:0},p={visible:0,live:65535,count:204,ibytes:2,type:5123,vao:{}};
 const gl={TRIANGLES:4,bindVertexArray(v){assert.equal(v,p.vao)},drawElements(m,n,t,o){ranges.push([n,o]);calls.n++}};
 const ext=multi?{multiDrawElementsWEBGL(mode,counts,co,type,offsets,oo,n){calls.n++;for(let i=0;i<n;i++)ranges.push([counts[co+i],offsets[oo+i]])}}:null;
 const ctx={gl,activePagesV69:[],pageCountsV108:new Int32Array(16),pageOffsetsV108:new Int32Array(16),pageMultiV108:ext,pageRangesV108:0};
 const submit=vm.runInNewContext(code+';submitPagesV69;',ctx);
 return {run(mask,live){p.visible=mask;p.live=live;ctx.activePagesV69.push(p);ranges.length=0;calls.n=0;const n=submit();assert.equal(n,calls.n);assert.equal(p.visible,0);assert.equal(ctx.activePagesV69.length,0);return {ranges:ranges.slice(),calls:n,rangeCount:ctx.pageRangesV108};}};
}
const a=fixture(false),b=fixture(true);let save=0,old=0;
for(let mask=0;mask<65536;mask++){
 const live=mask%3===0?0x5aa5:0xffff,A=a.run(mask,live),B=b.run(mask,live);
 assert.deepEqual(A.ranges,B.ranges);assert.equal(A.rangeCount,B.rangeCount);
 const slots=[];for(const [n,o] of A.ranges)for(let i=o/408;i<o/408+n/204;i++)slots.push(i);
 assert.deepEqual(slots,Array.from({length:16},(_,i)=>i).filter(i=>((mask&live)>>i)&1));
 save+=A.calls-B.calls;old+=A.calls;
}
console.log(JSON.stringify({rootTests:30000,binsRejected:rejected,individualRootsProvenOutside:roots,boundaryTests:1000,pageMasks:65536,unbatchedCalls:old,batchedCalls:old-save,savedCalls:save},null,2));
