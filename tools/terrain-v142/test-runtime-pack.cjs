'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('node:crypto'),path=require('node:path'),{Worker}=require('node:worker_threads');
const sourcePath=path.resolve(process.argv[2]||path.join(__dirname,'candidate/dist/rally.js'));const source=fs.readFileSync(sourcePath,'utf8'),combined=fs.readFileSync(path.join(__dirname,'heightfield-white-ridge-redstone-v142.bin.gz')),old=fs.readFileSync(path.join(__dirname,'heightfield-white-ridge-v141.bin.gz'));
const mNew=JSON.parse(fs.readFileSync(path.join(__dirname,'manifest.json'))),mOld=JSON.parse(fs.readFileSync(path.join(__dirname,'prior-white-ridge-manifest.json')));
const cut=source.indexOf('var Cn=');
async function probe(mode){
 let fetches=[],t=Date.now();
 const c={console,performance,TextDecoder,URLSearchParams,URL,Uint8Array,Int16Array,Uint32Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:crypto.webcrypto,fetch:async url=>{
  fetches.push(String(url));const next=url===mNew.path;
  if(mode==='both-missing'||mode==='combined-missing'&&next)return new Response(null,{status:404});
  if(mode==='both-timeout')return new Promise(()=>{});
  const body=Buffer.from(next?combined:old);
  if(mode==='both-corrupt'||mode==='combined-corrupt'&&next)body[body.length>>1]^=1;
  return new Response(body);
 },atob,location:{href:'https://rally.example.test/?mode=world',search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
 vm.createContext(c);vm.runInContext(source.slice(0,cut)+';globalThis.qa={begin:()=>rallyBootV85.begin(),preload:whiteRidgePreloadV141,world:()=>RallyWorld.get(),far:()=>RallyWorldWeather.farDataV130()};})();',c);
 c.qa.begin();let existing=mode==='early'?c.qa.world():null;const pack=await c.qa.preload(),elapsed=Date.now()-t,w=c.qa.world(),f=c.qa.far();
 assert.equal(c.WorldGeography.installReliefV141(null),false);assert.equal(fetches[0],mNew.path);
 if(mode==='valid'){assert.equal(pack.sha256,mNew.rawSHA256);assert.equal(fetches.length,1)}
 else if(mode==='combined-missing'||mode==='combined-corrupt'){assert.equal(pack.sha256,mOld.rawSHA256);assert.deepEqual(fetches,[mNew.path,mOld.path]);}
 else {assert.equal(pack,null);if(existing)assert.equal(w,existing);if(mode==='both-timeout')assert(elapsed<7000,'absolute budget exceeded '+elapsed);}
 return {mode,sha:pack?.sha256||null,fetches,elapsed,white:w.terrainHeight(5200,-8000),redstone:w.terrainHeight(9568,5184),far:crypto.createHash('sha256').update(f).digest('hex'),pack};
}
(async()=>{
 const valid=await probe('valid'),missing=await probe('combined-missing'),corrupt=await probe('combined-corrupt'),both=await probe('both-missing'),results=[valid,missing,corrupt,both];
 for(const mode of ['both-corrupt','early','both-timeout'])results.push(await probe(mode));
 assert.equal(valid.white,missing.white);assert.equal(valid.white,corrupt.white);assert.equal(missing.redstone,both.redstone);assert.notEqual(valid.redstone,missing.redstone);assert.equal(missing.far,corrupt.far);assert.equal(missing.white,corrupt.white);
 for(const x of results.slice(4)){assert.equal(x.white,both.white);assert.equal(x.redstone,both.redstone);assert.equal(x.far,both.far);}
 const workerFile=path.join(path.dirname(sourcePath),source.match(/world-geometry-worker-[a-f0-9]{16}\.js/)[0]);
 const bridge=`const {parentPort,workerData}=require('node:worker_threads'),fs=require('fs');globalThis.postMessage=(v,t)=>parentPort.postMessage(v,t);new Function('module',fs.readFileSync(workerData,'utf8'))(undefined);parentPort.on('message',data=>globalThis.onmessage({data}));`;
 for(const item of [valid.pack,missing.pack,null,{...valid.pack,sha256:'wrong'}]){
  const w=new Worker(bridge,{eval:true,workerData:workerFile});
  const msg=await new Promise((res,rej)=>{w.once('message',res);w.once('error',rej);w.postMessage({type:'init',seed:61,assets:{},event:{},roadWireV98:2,reliefV141:item});});await w.terminate();
  if(item&&item.sha256==='wrong')assert.equal(msg.type,'error');else {assert.equal(msg.type,'ready');assert.equal(msg.reliefSHA141,item?.sha256||null);assert.equal(msg.roadWireV98,2)}
  console.log('ACTUAL GEOMETRY WORKER INIT',msg.type,msg.reliefSHA141||'null');
 }
 console.log(JSON.stringify(results.map(({pack,...x})=>x),null,2));
})().catch(e=>{console.error(e);process.exitCode=1})
