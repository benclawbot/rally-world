'use strict';
const fs=require('fs'),path=require('path'),zlib=require('zlib'),vm=require('vm'),assert=require('assert/strict'),{performance}=require('perf_hooks'),{webcrypto}=require('node:crypto'),{Worker:NodeWorker}=require('node:worker_threads');
// The browser-facing production fetchPack authenticates the legacy gzip packs
// and dispatches full-WRC routes, optional sidecars and the selected geometry
// worker. Keep this fixture strictly offline; resolve only the supplied asset
// root and its sibling versioned worker. No substitute or synthetic routes.
function boot(file,assets='dist/assets',{search='?mode=world&car=works'}={}){
 // Include exact renderer/visual option declarations (full route loader reads
 // RallyVisualV124.opts.horizon). Stop before browser UI initialization.
 const source=fs.readFileSync(file,'utf8'),cut=source.indexOf('var Cn=');assert(cut>0,'Runtime test boundary');
 const origin='https://rally-ci.invalid/',assetRoot=path.resolve(assets),distRoot=path.dirname(assetRoot),requests=[],workers=[],terminating=[];
 const resolveAsset=input=>{
  const u=new URL(typeof input==='string'?input:input?.url||String(input),origin);
  assert.equal(u.origin,new URL(origin).origin,'Unexpected external stage request');
  assert(u.pathname.startsWith('/assets/'),'Unexpected stage request '+u.pathname);
  const file=path.resolve(assetRoot,decodeURIComponent(u.pathname.slice('/assets/'.length)));
  assert(file.startsWith(assetRoot+path.sep),'Stage asset outside supplied root');
  return {file,key:u.pathname.slice(1)};
 };
 const offlineFetch=async(input,{signal}={})=>{
  if(signal?.aborted)throw Error('Aborted fixture request');
  const {file,key}=resolveAsset(input);requests.push(key);
  try{return new Response(await fs.promises.readFile(file,{signal}),{status:200});}
  catch(error){if(error.code==='ENOENT')return new Response(null,{status:404});throw error;}
 };
 // Execute the actual browser worker's onmessage path in a Node worker. The
 // only bridge adapts WorkerGlobalScope/postMessage/event delivery.
 const bridge=`const {parentPort,workerData}=require('node:worker_threads'),fs=require('node:fs');
 globalThis.WorkerGlobalScope=class {static [Symbol.hasInstance](value){return value===globalThis;}};
 globalThis.postMessage=(value,transfer)=>parentPort.postMessage(value,transfer);
 new Function('module',fs.readFileSync(workerData.file,'utf8'))(undefined);
 if(typeof globalThis.onmessage!=='function')throw Error('Production WRC worker handler missing');
 parentPort.on('message',data=>globalThis.onmessage({data}));`;
 class WorkerAdapter{
  constructor(input){
   const u=new URL(String(input),origin),name=path.basename(u.pathname);
   assert.equal(u.origin,new URL(origin).origin,'Unexpected external stage worker');
   assert.equal(u.pathname,'/'+name,'Unexpected worker path');assert(/^full-wrc-stage-worker-v\d+\.js$/.test(name),'Unexpected stage worker '+name);
   workers.push(name);this.worker=new NodeWorker(bridge,{eval:true,workerData:{file:path.join(distRoot,name)}});
   this.worker.on('message',data=>this.onmessage?.({data}));
   this.worker.on('error',error=>this.onerror?.(error));this.worker.on('messageerror',error=>this.onerror?.(error));
  }
  postMessage(data,transfer){this.worker.postMessage(data,transfer);}
  terminate(){const done=this.worker.terminate();terminating.push(done);return done;}
 }
 const c={console,TextDecoder,URLSearchParams,URL,atob,performance,location:{href:origin,search},matchMedia:()=>({matches:false}),innerWidth:1280,innerHeight:720,devicePixelRatio:1,addEventListener(){},document:{baseURI:origin,createElement:()=>({getContext:()=>({})})},fetch:offlineFetch,Response,Blob,DecompressionStream,AbortController,crypto:webcrypto,setTimeout,clearTimeout,Worker:WorkerAdapter};
 vm.runInNewContext(source.slice(0,cut)+';globalThis.qa={Sn,ie,RallyStage,Mt,RallyDamagePrototype,comp:typeof RallyCompetitionV124==="undefined"?null:RallyCompetitionV124,RallyRunTape:typeof RallyRunTape==="undefined"?null:RallyRunTape,RallyReplaySession:typeof RallyReplaySession==="undefined"?null:RallyReplaySession,rallyReplayMaxChunks:typeof rallyReplayMaxChunks==="undefined"?null:rallyReplayMaxChunks,rallyReplayChunk:typeof rallyReplayChunk==="undefined"?null:rallyReplayChunk};})();',c);
 return {...c.qa,requests,workers,waitForWorkers:async()=>{await Promise.all(terminating.splice(0));}};
}
async function loadStage(q,st,assets='dist/assets'){
 let pack;if(st.id==='fir-pass'){pack={};for(const n of ['course','grove','forest','plants','ranges'])pack[n+'.json']=JSON.parse(fs.readFileSync(assets+'/'+n+'.json'));for(const n of ['earth','grove']){const x=zlib.gunzipSync(fs.readFileSync(assets+'/'+n+'.raw.gz'));pack[n+'.raw']=x.buffer.slice(x.byteOffset,x.byteOffset+x.byteLength);}}
 else{
  const r0=q.requests.length,w0=q.workers.length;
  if(st.fullWrc){assert(st.fullPack&&st.fullSha,st.id+' full route descriptor');}
  else{assert(st.pack&&st.sha,st.id+' legacy pack descriptor');}
  pack=await q.RallyStage.fetchPack(st);
  await q.waitForWorkers();
  const requested=q.requests.slice(r0),launched=q.workers.slice(w0);
  if(st.fullWrc){
   assert(requested.includes(st.fullPack),st.id+' did not fetch selected full route');
   assert(!requested.some(x=>x.startsWith('assets/stage-tour/')),st.id+' used legacy pack');
   assert.equal(launched.length,1,st.id+' production geometry worker dispatch');
   assert(pack['course.json'].fullWrc&&pack.fullWrcStats,st.id+' full route build');
   assert.equal(typeof pack['course.json'].heightAt,'function',st.id+' attached full terrain');
  }else{
   assert.deepEqual(requested,['assets/stage-tour/'+st.pack],st.id+' legacy package request');
   assert.equal(launched.length,0,st.id+' legacy worker dispatch');
  }
 }
 if(st.id!=='fir-pass')assert.equal(pack['course.json'].stage.id,st.id,st.id+' loaded course identity'); // Original base course has no stage member.
 assert.equal(pack['course.json'].length,st.length,st.id+' loaded course length');
 return pack;
}
module.exports={boot,loadStage};
if(require.main===module)(async()=>{
const [oldFile,newFile,assets]=process.argv.slice(2),dt=1/120,ids=['works','a3','gr','i20','bmw','ferrari','supra'];
const base=JSON.parse(fs.readFileSync(assets+'/course.json'));
const a=boot(oldFile,assets),b=boot(newFile,assets);
function flat(kind='ger',grip=.99,z=0,wet=0){return {...base,stage:{id:'competition-test-'+kind,typ:kind,world:true,worldMaterial:{grip,rough:kind==='ger'?.06:.24,typ:kind,wet}},length:12000,road:Array.from({length:12500},(_,i)=>[0,i-50,z,0,0,100]),solid:[]}}
function start(q,id,advanced,kind='ger',grip=.99,speed=75,opts={},z=0,wet=0){q.RallyStage.activateVehicle(q.RallyStage.describeVehicle(id));if(q.comp)q.comp.configure({enabled:advanced,compound:'auto',order:1,differential:0,dampers:0,pressure:1.85,...opts},false);const g=new q.Sn(flat(kind,grip,z,wet));g.reset(false);g.d=130;g.vel=speed/3.6;g.gear=speed>65?3:1;g.rev=q.Mt(g.vel,g.gear);return g;}
function input(i){return {gas:i%480<240?.62:.15,brake:i%480>=240?.32:0,turn:.24*Math.sin(i/70),auto:true,brakeAssist:true}}
function drive(q,id,advanced,ticks=1200){const g=start(q,id,advanced);for(let i=0;i<ticks;i++){g.tick(dt,input(i));assert(Number.isFinite(g.vel+g.side+g.yaw+g.roll));}return g;}
const results={defaultExact:[],advanced:[],checks:0};
for(const id of ids){const x=drive(a,id,false),y=drive(b,id,false);for(const k of ['vel','side','yaw','roll','pitch','d','lat','clock','rev','gear','rearLock'])assert.equal(x[k],y[k],id+' '+k);results.defaultExact.push(id);
const g=drive(b,id,true,2400),k=b.comp.state(g);assert(k&&k.wear.every(v=>v>0)&&k.temp.every(Number.isFinite));assert(k.pressure.every(v=>v>=0&&v<5));assert(k.factors.every(v=>v>=.27&&v<=1.12));results.advanced.push({id,kmh:g.vel*3.6,temperature:[...k.temp],pressure:[...k.pressure],wear:[...k.wear],coolant:k.coolant,brakeTemp:k.brakeTemp});results.checks+=16}
function stepOnly(g,dmg={},params={}){return b.comp.step(g,params.dt??dt,params.pedal??0,params.gas??.7,params.turn??.4,params.hand??0,null,{engineTorque:1,rearGrip:1,...dmg},[0,g.d,params.z??0],g.c.stage.worldMaterial,params.pave??1);}
let g=start(b,'works',true,'fir',.85,155,{compound:'soft'},0,1),k=b.comp.state(g);stepOnly(g);assert(k.hydro>.1);let s=k.grip;
let g2=start(b,'works',true,'fir',.85,155,{compound:'wet'},0,1),k2=stepOnly(g2);assert(k2.grip>s);results.aquaplaning={soft:k.hydro,wet:k2.hydro,softGrip:s,wetGrip:k2.grip};
g=start(b,'works',true);k=b.comp.state(g);stepOnly(g,{punctureMask:1});assert.equal(k.fault[0],1);for(let i=0;i<1250;i++)stepOnly(g,{punctureMask:1});assert(k.air[0]<.7&&k.pressure[0]<1.85);for(let i=0;i<2500;i++)stepOnly(g,{punctureMask:1});assert.equal(k.fault[0],2);assert.equal(b.comp.replace(g).ok,false);g.vel=g.side=0;const prev=g.clock;assert.equal(b.comp.replace(g).ok,true);assert.equal(k.fault[0],0);assert.equal(k.spares,1);assert.equal(g.clock-prev,30);assert.equal(k.wear[0],0);results.spare={serviceSeconds:k.serviceSeconds,remaining:k.spares}; 
k.brakeTemp=800;k.handTemp=700;k.coolant=138;k.oil=156;stepOnly(g,{engineTorque:.5},{gas:1,pedal:1,hand:1});assert(k.brake<.75&&k.hand<.8&&k.engine<.6);results.heat={brake:k.brake,hand:k.hand,engine:k.engine};
g=start(b,'works',true);k=b.comp.state(g);stepOnly(g,{}, {z:0});const atSea=k.engine;stepOnly(g,{}, {z:2000});assert(k.engine<atSea);results.altitude={sea:atSea,mountain:k.engine};
g=start(b,'works',true,'ger',.99,75,{differential:1,dampers:1});k=stepOnly(g);assert(k.frontDrive>.54&&k.diffRamp>.35&&k.spring>1&&k.antiDive<1);
g=start(b,'ferrari',true,'ger',.99,75,{differential:1});k=stepOnly(g);assert.equal(k.frontDrive,0);
g=start(b,'works',true,'fin',.78,75,{order:20});g.side=7;k=stepOnly(g,{}, {pave:0,turn:.7});assert(k.surfaceWear>.6&&k.drag>.1);results.road={wear:k.surfaceWear,looseDrag:k.drag};
g=start(b,'works',false);b.comp.configure({enabled:true},false);g.tick(dt,{gas:1});assert.equal(b.comp.state(g),null);g.reset(false);assert(b.comp.state(g));b.comp.configure({enabled:false},false);g.tick(dt,{gas:1});assert(b.comp.state(g));results.latching=true;
results.checks+=29;
results.realStages=[];
b.RallyStage.activateVehicle(b.RallyStage.describeVehicle('works'));b.comp.configure({enabled:true,compound:'auto'},false);
for(const st of b.RallyStage.all){
 const pack=await loadStage(b,st,assets);
 b.RallyStage.prepareBackdrop(pack);g=new b.Sn(pack['course.json']);g.reset(false);g.d=100;g.vel=18;g.gear=3;g.rev=b.Mt(g.vel,g.gear);
 for(let i=0;i<240;i++){const here=b.ie(g.c,g.d),next=b.ie(g.c,g.d+10),alpha=here[3]+g.yaw,dx=next[0]-here[0]-Math.cos(here[3])*g.lat,dy=next[1]-here[1]+Math.sin(here[3])*g.lat,turn=Math.max(-1,Math.min(1,Math.atan(4.9*(dx*Math.cos(alpha)-dy*Math.sin(alpha))/Math.max(8,dx*dx+dy*dy))/(.465/(1+.0047*g.vel*g.vel))));g.tick(dt,{turn,gas:.22,auto:true});assert(Number.isFinite(g.vel+g.side+g.roll+g.pitch));}
 k=b.comp.state(g);assert(k&&k.temp.every(Number.isFinite));results.realStages.push({id:st.id,format:st.id==='fir-pass'?'base':st.fullWrc?'full-wrc':'legacy',compound:k.compound,distance:g.d,grip:k.grip,wear:[...k.wear]});
 console.error('Competition stage verified:',st.id,results.realStages.at(-1).format);
}
function bench(q,advanced){const g=start(q,'works',advanced);for(let i=0;i<1500;i++)g.tick(dt,input(i));const t=performance.now();for(let i=0;i<6000;i++){g.tick(dt,input(i));if(g.d>4100)g.d=500;}return (performance.now()-t)/6000;}
const median=v=>[...v].sort((a,b)=>a-b)[Math.floor(v.length/2)],samples={baseline:[],standard:[],advanced:[]};
for(let i=0;i<3;i++){samples.baseline.push(bench(a,false));samples.standard.push(bench(b,false));samples.advanced.push(bench(b,true));}
results.cpu={samples,medianMsPerTick:Object.fromEntries(Object.entries(samples).map(([k,v])=>[k,median(v)]))};console.log(JSON.stringify(results,null,2));

})().catch(error=>{console.error(error);process.exitCode=1;});
