'use strict';
const {context}=require('./entry-fixture.cjs'),verifyOffline=require('./offline-world.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const side='assets/world/heightfield-white-ridge-redstone-v142.bin.gz',sha='12410904a2a374f983877880564e36b804a23bfc0f63d3aedc37d2adb5386235';
const oldSide='assets/world/heightfield-white-ridge-v141.bin.gz',oldSHA='9b251cdec8d05cb85f89e241ecf6654dd711632adee3d0bd73a7666bbba4c57c';
const spawn={x:9718.114,z:4554.099};
async function run(mode,opts){
 const sys=context('',{},true,spawn,{mobile:false,useWorkers:true,...opts});let t=Date.now(),lastProgress=t;
 try{
 while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<300000){await new Promise(r=>setTimeout(r,25));if(Date.now()-lastProgress>20000){console.log('BOOT',mode,sys.node('#boot-percent').textContent,sys.node('#message').textContent);lastProgress=Date.now();}}
 assert(sys.c.stageTest,mode+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
 const world=sys.c.stageTest.run.c.world,pack=sys.c.WorldGeography.reliefPackV141();
 const value={mode,sha:pack?.sha256||null,draws:sys.draws.n,bootMs:Date.now()-t,fetches:sys.log.filter(x=>x===side).length,world:!!world,exactHeight:world.terrainHeight(9568,5184),roadCount:world.edges.length,workerStats:sys.c.stageTest.game.stats.world,visit:sys.c.rallyOfflineVisitV85};
 assert(value.world&&value.draws&&value.fetches===1);
 const expected=mode==='online'||mode==='offline'?sha:mode==='missing'||mode==='corrupt'?oldSHA:null;assert.equal(value.sha,expected);
 assert.equal(value.visit.urls.some(x=>x.includes(side)),expected===sha);assert.equal(value.visit.urls.some(x=>x.includes(oldSide)),expected===oldSHA);
 assert.equal(sys.c.WorldGeography.installReliefV141(null),false,'immutable after world boot');
 console.log(JSON.stringify({...value,visit:{urls:value.visit.urls.length}}));
 assert(value.workerStats.bootScheduleV97.fromWorkers===value.workerStats.bootScheduleV97.requested,"actual worker geometry missing");return value;}finally{await sys.terminateWorkers();}
}
(async()=>{
 const kind=process.argv[2]||'online';
 if(kind==='missing'){await run(kind,{fail:f=>f===side});return}
 if(kind==='corrupt'){await run(kind,{corrupt:f=>f===side});return}
 if(kind==='both-missing'){await run(kind,{fail:f=>f===side||f===oldSide});return}
 if(kind==='both-corrupt'){await run(kind,{corrupt:f=>f===side||f===oldSide});return}
 const online=await run('online',{});let off=await verifyOffline(online.visit);
 const offline=await run('offline',{fetcher:off.fetcher});
 assert.equal(offline.exactHeight,online.exactHeight);
 console.log('ACTUAL INSTRUMENTED SW+BOOT: online/offline exact sample, sidecar cached, '+off.checks+' SW checks');
})().catch(e=>{console.error(e);process.exitCode=1});
