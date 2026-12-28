'use strict';
// Actual source, geography, worker threads and typed mesh uploads; NOT a GPU/FPS benchmark.
// Usage: node tools/audit-v97/profile.cjs <runtime> full|compact [geometry]
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {performance:p}=require('node:perf_hooks'),{Worker:NodeWorker}=require('node:worker_threads');
const file=path.resolve(process.argv[2]||'dist/rally.js'),dist=path.resolve(process.env.RALLY_PROFILE_DIST||path.dirname(file)),profile=process.argv[3]||'full',proof=process.argv[4]==='geometry';assert(['full','compact'].includes(profile));
let src=fs.readFileSync(file,'utf8');const sha=x=>crypto.createHash('sha256').update(x).digest('hex'),runtime=sha(src),worker=src.match(/const rallyGeometryWorkerFileV85=['"]([^'"]+)['"]/)[1];assert.equal(worker,'world-geometry-worker-'+sha(fs.readFileSync(path.join(dist,worker))).slice(0,16)+'.js');
const W=new Set(),orig=[],installed=[],readyAt=new Map(),wait=[],cpu=[];
let firstTile=0,firstPost=0,lastTile=0,t0=0,readyIdle=0,blockedCoreMs=0,sumDispatch=0,peakOutstanding=0,peakReady=0,workerJobs=0,mainFallbacks=0,yieldMs=0,nYields=0,stall=0,oldTime=0,oldIdle=0,oldBlocked=false,MAX=0;
function sample(){if(!t0)return;const now=p.now();if(oldTime&&oldBlocked){blockedCoreMs+=(now-oldTime)*oldIdle;if(oldIdle>0)stall+=now-oldTime}oldTime=now;oldIdle=[...W].filter(w=>w.isReady&&!w.inflight).length;oldBlocked=workerJobs<MAX&&workerJobs>0&&workerJobs-installed.length>=Math.max(2,W.size*2+1);peakOutstanding=Math.max(peakOutstanding,workerJobs-installed.length);peakReady=Math.max(peakReady,readyAt.size);}
const workerBridge="const {parentPort,workerData}=require('node:worker_threads'),fs=require('node:fs');globalThis.postMessage=(m,t)=>parentPort.postMessage(m,t);new Function('module',fs.readFileSync(workerData,'utf8'))(undefined);parentPort.on('message',data=>globalThis.onmessage({data}));";
class Adapter{
 constructor(){this.w=new NodeWorker(workerBridge,{eval:true,workerData:path.join(dist,worker)});W.add(this);this.w.on('message',m=>{if(m.type==='error')throw Error(m.message);if(m.type==='ready'){this.isReady=true;}if(m.type==='result'){const id=m.id,d=this.inflight;assert.equal(id,d.id);sumDispatch+=p.now()-d.t;this.inflight=null;readyAt.set(d.key,p.now());}sample();this.onmessage?.({data:m});sample();});this.w.on('error',e=>{this.onerror?.(e);throw e});}
 postMessage(m){if(m.type==='tile'){if(!firstPost)firstPost=p.now();const key=m.ix+':'+m.iz;this.inflight={id:m.id,t:p.now(),key};workerJobs++;}this.w.postMessage(m);sample();}
 terminate(){return this.w.terminate();}
}
const search='?mode=world&graphics='+(profile==='full'?'high':'low');
Object.assign(globalThis,{Worker:Adapter,location:{search,href:'http://localhost/'+search},document:{baseURI:'http://localhost/',createElement:()=>({getContext:()=>({})})},matchMedia:()=>({matches:false}),innerWidth:960,innerHeight:680,devicePixelRatio:1,addEventListener(){},scheduler:{yield:async()=>{const t=p.now();await new Promise(r=>setImmediate(r));yieldMs+=p.now()-t;nYields++;}}});Object.defineProperty(globalThis,'navigator',{value:{hardwareConcurrency:8,deviceMemory:8},configurable:true});
globalThis.trace={
 queue(a){if(!orig.length){for(const e of a)orig.push(e[1]+':'+e[2]);MAX=a.length;}},
 begin(a,b,g){const now=p.now(),k=a+':'+b;if(!firstTile)firstTile=now;if(!g)mainFallbacks++;if(lastTile)wait.push(now-lastTile);const ready=readyAt.get(k);if(ready!==undefined){readyIdle+=now-ready;readyAt.delete(k);}this.active=k;return now;},
 end(t){installed.push(this.active);cpu.push(p.now()-t);lastTile=p.now();this.active=null;sample();}
};
function one(a,b){assert.equal(src.split(a).length,2,a);src=src.replace(a,b);}
one('function load(ix,iz,detail,generated=null){const work=', 'function load(ix,iz,detail,generated=null){const tt=trace.begin(ix,iz,generated); const work=');
one('do{r=work.next();}while(!r.done);return r.value;}','do{r=work.next();}while(!r.done);trace.end(tt);return r.value;}');
one('if(bootSlice==="queue")return {done:', 'if(bootSlice==="queue")trace.queue(pending);if(bootSlice==="queue")return {done:');
one('return{abandonV95(){abandonedV95=true;', 'return{qaTiles:()=>tiles,qaBuckets:()=>drawBuckets,abandonV95(){abandonedV95=true;');
new Function('module',src.slice(0,src.indexOf('var Cn='))+';globalThis.qa={WorldGeography,WorldRender,RallyWorldAssets,RallyStage};})();')(undefined);
globalThis.GraphicsSettings.configure(false,profile==='compact',true,profile==='compact'?'Intel Iris Xe':'');
const {WorldGeography:G,WorldRender:R,RallyWorldAssets:A}=qa,meta=JSON.parse(fs.readFileSync(path.join(dist,'assets/openworld/world-assets.json'))),assets=A.parse(new Uint8Array(zlib.gunzipSync(fs.readFileSync(path.join(dist,'assets/openworld',meta.pack))))),world=G.create(61);
let gpuUploads=0,uploadBytes=0,serial=0;const buffers=new Map,bound=new Map;
function upload(kind,t,v,srcOffset=0,len){gpuUploads++;const byteCount=typeof v==='number'?v:(len===undefined?v.length-srcOffset:len)*v.BYTES_PER_ELEMENT;uploadBytes+=byteCount;
 if(proof){const key=bound.get(t);assert(key);if(kind==='d'){buffers.set(key,typeof v==='number'?Buffer.alloc(v):Buffer.from(new Uint8Array(v.buffer,v.byteOffset,v.byteLength)));}else{const b=buffers.get(key);assert(b&&kind+byteCount<=b.length);Buffer.from(v.buffer,v.byteOffset+srcOffset*v.BYTES_PER_ELEMENT,byteCount).copy(b,kind);}}}
const gl=new Proxy({ARRAY_BUFFER:34962,ELEMENT_ARRAY_BUFFER:34963,STATIC_DRAW:35044,DYNAMIC_DRAW:35048,FLOAT:5126,UNSIGNED_INT:5125,TRIANGLES:4,TRIANGLE_STRIP:5,bindBuffer(target,b){bound.set(target,b)},bufferData(t,v){upload('d',t,v)},bufferSubData(t,o,v,offset,n){upload(o,t,v,offset,n)}},{get(t,k){if(k in t)return t[k];return ()=>String(k).startsWith('create')?{id:++serial}:undefined}});
const renderer=R.create(gl,world,{'world.assets':assets},{small:false}),x=-11246,z=-2602,h=world.terrainHeight(x,z),frame={eye:[x,z,h+2,0],probeWorldOrigin:[x,z,h+1],vel:0,t:0,weather:{fog:0,rain:0}};
// px/pz use the exact Pinehaven URL spawn; native screenshot runner independently tests its genuine camera.
const rnd=x=>Math.round(x*100)/100,stats=a=>{a=a.slice().sort((x,y)=>x-y);return [0,.5,.95,1].map(q=>rnd(a[Math.min(a.length-1,Math.floor(q*a.length))]||0));};
(async()=>{t0=p.now();let last=0;await renderer.prewarm(frame,(_,m,actual)=>{if(actual?.kind==='tiles'){assert(actual.done>=last&&actual.done<=m);last=actual.done}});const elapsed=p.now()-t0;assert.equal(orig.length,installed.length);assert.equal(new Set(installed).size,orig.length);assert.deepEqual([...renderer.qaTiles().keys()],orig);
 const terrainBytes=renderer.stats.bytes;const keys=[...renderer.qaTiles().keys()];
 let geom,placements,collisions;if(proof){const mesh=crypto.createHash('sha256'),features=crypto.createHash('sha256'),coll=crypto.createHash('sha256');for(const [k,t] of renderer.qaTiles()){
  mesh.update(k+';');for(const m of [t.terrain,t.road,t.objects]){if(!m){mesh.update('empty');continue;}mesh.update(JSON.stringify([m.vertices,m.count,m.indexType,m.quads,m.bounds]));let v=buffers.get(m.vbo),i=buffers.get(m.ibo);if(m.page){const vs=(m.bytes-m.count*m.page.ibytes),is=m.count*m.page.ibytes;v=v.subarray(m.slot*vs,(m.slot+1)*vs);i=i.subarray(m.slot*is,(m.slot+1)*is);}
   mesh.update(v);mesh.update(i);if(m.lowFar)mesh.update(buffers.get(m.lowFar));if(m.horizonMinimum)mesh.update(Buffer.from(m.horizonMinimum.buffer,m.horizonMinimum.byteOffset,m.horizonMinimum.byteLength));}
  features.update(k+JSON.stringify(t.features));if(t.floraPatch)features.update(JSON.stringify(t.floraPatch));if(t.vergeCards)features.update(JSON.stringify(t.vergeCards));
 }
 for(const offs of [-700,-50,0,50,700])for(const side of [-200,0,200])coll.update(JSON.stringify(renderer.colliders(x+offs,z+side,40)));
 geom=mesh.digest('hex');placements=features.digest('hex');collisions=coll.digest('hex');}
 console.log(JSON.stringify({profile,runtime,worker,workers:W.size,peakProcessRssMiB:Math.round(process.resourceUsage().maxRSS/1024),adapter:'CPU worker threads + recording (not executing) WebGL uploads; not GPU frame time or FPS',elapsedMs:rnd(elapsed),firstDispatchMs:rnd(firstPost-t0),firstTileReadyMs:rnd(firstTile-t0),mainMeshCpuMs:rnd(cpu.reduce((a,b)=>a+b,0)),uploadCpuByTileMs:stats(cpu),uploadCalls:gpuUploads,uploadBytes,waitBeforeTilesMs:rnd(wait.reduce((a,b)=>a+b,0)),cooperativeYieldMs:rnd(yieldMs),yieldCount:nYields,readyQueueTotalMs:rnd(readyIdle),boundedWindowIdleWorkerMs:rnd(blockedCoreMs),boundedWindowBlockedWallMs:rnd(stall),peakOutstanding,peakReady,summedWorkerRoundTripMs:rnd(sumDispatch),tiles:orig.length,mainFallbacks,drawBucketSizes:renderer.qaBuckets().map(b=>b.length),residentBytes:terrainBytes,canonicalOrder:sha(JSON.stringify(keys)),outOfOrderInstalls:installed.reduce((n,k,i)=>n+(orig[i]!==k),0),geometryUploadsSha:geom,placementsSha:placements,collisionQueriesSha:collisions},null,2));
 renderer.abandonV95();for(const w of W)await w.terminate();
})().catch(err=>{console.error(err);for(const w of W)w.terminate();process.exitCode=1;});
