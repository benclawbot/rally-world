'use strict';
// Adversarial ordering against the actual pool, not a local reimplementation.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'../..'),dist=path.join(root,'dist'),src=fs.readFileSync(path.join(dist,'rally.js'),'utf8'),base=fs.readFileSync(path.join(dist,'rally-a685ceba9f3bcc34.js'),'utf8'),start='(function(root){',mark='/* WORLD_GEOMETRY_WORKERS_V64',end='/* END_WORLD_GEOMETRY_WORKERS_V64';
function pool(code=src,count=96,hw=8,mem=8,small=false){
 const all=[],timers=new Map;let token=0;class Worker{constructor(){this.closed=false;this.inflight=null;all.push(this);}postMessage(m){if(m.type==='tile'){assert(!this.closed&&!this.inflight,'more than one job per worker');this.inflight=m;}}terminate(){this.closed=true;}}
 const ctx=vm.createContext({ArrayBuffer,Float64Array,Float32Array,Uint16Array,Uint32Array,URL,Worker,document:{baseURI:'http://localhost/'},navigator:{hardwareConcurrency:hw,deviceMemory:mem},setTimeout(fn){timers.set(++token,fn);return token},clearTimeout(k){timers.delete(k)}});
 const file=code.match(/const rallyGeometryWorkerFileV85=['"]([^'"]+)['"]/)[1];vm.runInContext('const rallyGeometryWorkerFileV85='+JSON.stringify(file)+';'+code.slice(code.indexOf(start,code.indexOf(mark)),code.indexOf(end)),ctx);
 const req=Array.from({length:count},(_,i)=>[1900+i,i-48,6,i%5?32:8]),s=ctx.WorldGeometryWorkersV64.start(req,{small});
 function ready(){for(const w of all)w.onmessage({data:{type:'ready',fingerprint:ctx.WorldGeometryWorkersV64.fingerprint}})}
 function emit(id,wrong=false){const w=all.find(w=>w.inflight?.id===id);assert(w,'missing dispatched tile '+id);const m=w.inflight;w.inflight=null;const N=256/m.detail+1,n=m.opts.needTerrain?N*N:0;
 w.onmessage({data:{type:'result',id,gridN:N,terrain:new Float64Array(n*13),facies:new Float32Array(n*7),road:new Float64Array(0),transition:new Float64Array(0),features:[{x:m.ix,z:m.iz}],objectPack:{vertices:wrong?17:0,n:0,verts:new Float32Array(0),indices:new Uint16Array(0)}}});}
 return {s,all,req,ready,emit,timers,ctx};
}
(async()=>{
 // An exact old get stalls on 0 even when 1–6 have finished; packet 7 never starts.
 const before=pool(base);before.ready();let oldDone=false;const old=before.s.get(-48,6,8).then(v=>{oldDone=true;return v});
 for(let id=1;id<=6;id++)before.emit(id);await Promise.resolve();assert(!oldDone);assert.equal(before.s.queued,7);assert(!before.all.some(w=>w.inflight?.id===7));before.s.close();assert.equal(await old,null);
 // In V97 all other jobs, even those outside the old dispatch window, can complete
 // while 0 remains in flight. No packet is applied to a different address.
 const f=pool();f.ready();let seen=new Set(),peak=0;for(let i=1;i<f.req.length;i++){const waiting=f.s.takeBootTile();f.emit(i);const t=await waiting;assert.equal(t.id,i);assert.equal(t.ix,f.req[i][1]);assert.equal(t.iz,f.req[i][2]);assert.equal(t.detail,f.req[i][3]);assert.equal(t.value.features[0].x,t.ix);assert(!seen.has(t.id));seen.add(t.id);peak=Math.max(peak,f.s.queued);assert(f.all.find(w=>w.inflight?.id===0));}
 const first=f.s.takeBootTile();assert.equal(await f.s.takeBootTile(),null,'a second reader cannot overwrite the first');f.emit(0);assert.equal((await first).id,0);seen.add(0);assert.equal(seen.size,96);assert(peak<=7);assert.equal(f.s.queued,0);assert(f.s.retain());assert.equal(f.all.filter(x=>!x.closed).length,2);assert.equal(await f.s.takeBootTile(),null,'no bootstrap take after retention');
 const opts={small:false,full:true,fine:false,flora:true,needTerrain:false,needRoad:false},a=f.s.generate(-84,7,32,opts),b=f.s.generate(14,3,32,opts);f.emit(1);f.emit(0);assert.equal((await b).features[0].x,14);assert.equal((await a).features[0].x,-84);f.s.close();
 // Already completed values also drain, without extra work or unlimited buffering.
 const g=pool();g.ready();for(let i=1;i<7;i++)g.emit(i);assert.equal(g.s.queued,7);assert(!g.all.some(w=>w.inflight?.id===7));for(let i=1;i<7;i++)assert.equal((await g.s.takeBootTile()).id,i);g.s.close();
 for(const fail of ['mismatched-id','malformed-length','fingerprint','timeout','cancel']){const h=pool();if(fail!=='fingerprint')h.ready();const p=h.s.takeBootTile();
 if(fail==='cancel')h.s.close();else if(fail==='timeout')[...h.timers.values()][0]();else if(fail==='malformed-length')h.emit(1,true);else if(fail==='mismatched-id')h.all[0].onmessage({data:{type:'result',id:9000}});else h.all[0].onmessage({data:{type:'ready',fingerprint:'stale'}});
 assert.equal(await p,null);assert.equal(h.s.failed,fail!=='cancel');assert(h.all.every(w=>w.closed));assert.equal(await h.s.takeBootTile(),null);assert(!h.s.retain());}
 assert(!pool(src,2,2,8).s);assert(!pool(src,2,4,2,true).s);const cheap=pool(src,2,4,4,true);assert.equal(cheap.s.count,1);cheap.s.close();
 // The worker, hot-frame paths (including input/time/physics), and all drawing
 // and collision kernels are byte-identical to V96. This isn't a GPU/FPS test.
 const v97=fs.readFileSync(path.join(dist,'rally-579509b4ba501fdb.js'),'utf8');
 const beforePool=base.indexOf(mark),afterPool=base.indexOf(end);const a97=v97.indexOf(mark),b97=v97.indexOf(end);
 assert.equal(v97.slice(0,a97),base.slice(0,beforePool));const pre=' async function prewarm(f,progress)',post=' function bind(program,matrix,pass)';assert.equal(v97.slice(b97,v97.indexOf(pre,b97)),base.slice(afterPool,base.indexOf(pre,afterPool)));assert.equal(v97.slice(v97.indexOf(post,b97)),base.slice(base.indexOf(post,afterPool)));
 const w=src.match(/const rallyGeometryWorkerFileV85=['"]([^'"]+)['"]/)[1];assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(dist,w))).digest('hex').slice(0,16),w.slice(22,-3));
 console.log('PASS V96 HOL reproduction; 95 overtakes of held tile zero, exact identity/memory bound, buffered and already-completed packets, retained driving requests, mobile/low-core policies, timeout/fingerprint/length/ID faults and Cancel. No changed WRC, geometry or renderer kernels.');
})().catch(err=>{console.error(err);process.exitCode=1;});
