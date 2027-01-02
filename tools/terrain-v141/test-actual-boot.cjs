'use strict';
const {context}=require('./entry-fixture.cjs'),verifyOffline=require('./offline-world.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const side='assets/world/heightfield-white-ridge-v141.bin.gz',sha='9b251cdec8d05cb85f89e241ecf6654dd711632adee3d0bd73a7666bbba4c57c';
const spawn={x:5025,z:-8375};
async function run(mode,opts){
 const sys=context('',{},true,spawn,{mobile:false,...opts});let t=Date.now();
 while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<210000)await new Promise(r=>setTimeout(r,25));
 assert(sys.c.stageTest,mode+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
 const world=sys.c.stageTest.run.c.world,pack=sys.c.WorldGeography.reliefPackV141();
 const value={mode,sha:pack?.sha256||null,draws:sys.draws.n,bootMs:Date.now()-t,fetches:sys.log.filter(x=>x===side).length,world:!!world,exactHeight:world.terrainHeight(5200,-8000),roadCount:world.edges.length,workerStats:sys.c.stageTest.game.stats.world,visit:sys.c.rallyOfflineVisitV85};
 assert(value.world&&value.draws&&value.fetches===1);
 assert.equal(value.sha,mode==='online'||mode==='offline'?sha:null);
 assert.equal(value.visit.urls.some(x=>x.includes(side)),!!pack);
 assert.equal(sys.c.WorldGeography.installReliefV141(null),false,'immutable after world boot');
 console.log(JSON.stringify({...value,visit:{urls:value.visit.urls.length}}));
 return value;
}
(async()=>{
 const kind=process.argv[2]||'online';
 if(kind==='missing'){await run(kind,{fail:f=>f===side});return}
 if(kind==='corrupt'){await run(kind,{corrupt:f=>f===side});return}
 const online=await run('online',{});let off=await verifyOffline(online.visit);
 const offline=await run('offline',{fetcher:off.fetcher});
 assert.equal(offline.exactHeight,online.exactHeight);
 console.log('ACTUAL INSTRUMENTED SW+BOOT: online/offline exact sample, sidecar cached, '+off.checks+' SW checks');
})().catch(e=>{console.error(e);process.exitCode=1});
