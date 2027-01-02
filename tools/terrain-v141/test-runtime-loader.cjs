'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),crypto=require('node:crypto'),path=require('node:path'),{Worker}=require('node:worker_threads');
const source=fs.readFileSync(path.join(__dirname,'candidate/dist/rally.js'),'utf8'),blob=fs.readFileSync(path.join(__dirname,'heightfield-white-ridge-v141.bin.gz'));
const cut=source.indexOf('var Cn=');
async function probe(mode){
 let fetched=0;
 const c={console,TextDecoder,URLSearchParams,URL,Uint8Array,Int16Array,Uint32Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:crypto.webcrypto,fetch:async()=>{fetched++;if(mode==='missing')return new Response(null,{status:404});if(mode==='timeout')return new Promise(()=>{});const body=Buffer.from(blob);if(mode==='corrupt')body[body.length>>1]^=1;return new Response(body)},atob,location:{href:'https://rally.example.test/?mode=world',search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){}};
 vm.createContext(c);vm.runInContext(source.slice(0,cut)+';globalThis.qa={begin:()=>rallyBootV85.begin(),preload:whiteRidgePreloadV141,world:()=>RallyWorld.get(),far:()=>RallyWorldWeather.farDataV130()};})();',c);
 c.qa.begin();let existing=mode==='early'?c.qa.world():null;const pack=await c.qa.preload();const w=c.qa.world(),f=c.qa.far(),h=w.terrainHeight(5200,-8000);
 assert.equal(fetched,1);assert.equal(c.WorldGeography.installReliefV141(null),false);
 if(mode==='valid'){assert(pack&&pack.sha256);return {mode,sha:pack.sha256,height:h,pack,far:crypto.createHash('sha256').update(f).digest('hex')}}
 assert.equal(pack,null);if(existing)assert.equal(w,existing);
 return {mode,height:h,far:crypto.createHash('sha256').update(f).digest('hex')};
}
(async()=>{
 const valid=await probe('valid'),results=[valid];
 for(const kind of ['missing','corrupt','early','timeout'])results.push(await probe(kind));
 for(const x of results.slice(1)){assert.equal(x.height,results[1].height);assert.equal(x.far,results[1].far);}
 assert.notEqual(valid.far,results[1].far);
 const workerFile=path.join(__dirname,'candidate/dist',source.match(/world-geometry-worker-[a-f0-9]{16}\.js/)[0]);
 const bridge=`const {parentPort,workerData}=require('node:worker_threads'),fs=require('fs');globalThis.postMessage=(v,t)=>parentPort.postMessage(v,t);new Function('module',fs.readFileSync(workerData,'utf8'))(undefined);parentPort.on('message',data=>globalThis.onmessage({data}));`;
 for(const item of [valid.pack,null,{...valid.pack,sha256:'wrong'}]){
  const w=new Worker(bridge,{eval:true,workerData:workerFile});
  const msg=await new Promise((res,rej)=>{w.once('message',res);w.once('error',rej);w.postMessage({type:'init',seed:61,assets:{},event:{},roadWireV98:2,reliefV141:item});});await w.terminate();
  if(item&&item.sha256==='wrong')assert.equal(msg.type,'error');else {assert.equal(msg.type,'ready');assert.equal(msg.reliefSHA141,item?.sha256||null);assert.equal(msg.roadWireV98,2)}
  console.log('ACTUAL GEOMETRY WORKER INIT',msg.type,msg.reliefSHA141||'null');
 }
 console.log(JSON.stringify(results.map(({pack,...x})=>x),null,2));
})().catch(e=>{console.error(e);process.exitCode=1})
