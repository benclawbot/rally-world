const {context}=require('./entry-optin-fixture.cjs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),fs=require('node:fs');
(async()=>{
 const path='assets/full-wrc-horizon-v144/monte-ss09-horizon-mesh.bin.gz',id='monte-carlo-ss09';
 const settings={'rally.visual124':JSON.stringify({horizon:true})};
 async function load(opts={}){const sys=context(id,settings,true,null,{mobile:false,...opts}),start=performance.now();while(performance.now()-start<240000&&!sys.c.stageTest&&!sys.log.some(s=>s.startsWith('ERROR')))await new Promise(r=>setTimeout(r,15));
 assert.ok(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'));const g=sys.c.stageTest.run;assert.equal(g.c.stage.id,id);assert.equal(g.c.length,29997);assert(!g.demo);
 assert(sys.log.includes(path));assert(sys.log.includes('HORIZON_NATIVE_SOURCE_CREATED'));const visit=sys.c.rallyOfflineVisitV85;assert(visit&&visit.urls.some(x=>new URL(x).pathname.endsWith(path)));
 return {sys,visit};}
 const a=await load();console.log(JSON.stringify({actualV144ComposedCandidate:true,stage:id,direct:true,assetTracked:true,horizonProgramInstantiated:true,urlCount:a.visit.urls.length}));
 const offline=await require('../scenery-v143/offline.cjs')(a.visit,id).catch(e=>{throw e});
 const got=await offline.fetcher('http://localhost/'+path,path),b=Buffer.from(await got.arrayBuffer());assert(got.ok);
 const hash=crypto.createHash('sha256').update(b).digest('hex');assert.equal(hash,'430eed258fa1e0ec3b9bdf0920651f8921222e211868f2d5a66c42b490371463');
 console.log(JSON.stringify({actualServiceWorkerChecks:offline.checks,offlineHorizonSha:hash,matchingAuthenticatedAsset:true}));
 const o=await load({fetcher:offline.fetcher});
 console.log(JSON.stringify({actualInstrumentedOfflineReboot:true,stage:o.sys.c.stageTest.run.c.stage.id,loadedHorizon:true,draws:o.sys.draws.n,loaderErrors:o.sys.log.filter(x=>x.startsWith('ERROR'))}));
})().catch(e=>{console.error(e);process.exitCode=1});
