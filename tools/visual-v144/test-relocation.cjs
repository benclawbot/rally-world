'use strict';
const {context}=require('./entry-fixture.cjs'),assert=require('node:assert/strict'),fs=require('fs'),crypto=require('crypto');
const spawn={x:-4039,z:-773},goal={x:-3660,z:-723};
const flags={enabled:false};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const start=Date.now(),sys=context('',{},true,spawn,{mobile:false,useWorkers:true,streamTrace:flags,search:'?qa=1&start=1&mode=world&x='+spawn.x+'&z='+spawn.z+'&worldRange=2100&worldResident=2100'});
 try{
  let last=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<240000){await wait(25);if(Date.now()-last>10000){console.error('boot',sys.node('#boot-percent').textContent,Date.now()-start);last=Date.now()}}
  assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const game=sys.c.stageTest.game,run=sys.c.stageTest.run;
  const pack=sys.c.WorldGeography.reliefPackV141();assert.equal(pack?.sha256,'12410904a2a374f983877880564e36b804a23bfc0f63d3aedc37d2adb5386235');
  const boot=JSON.parse(JSON.stringify(game.stats.world));assert.equal(boot.bootScheduleV97.requested,boot.bootScheduleV97.fromWorkers);
  const f=run.frame(16/9,'chase'),height=run.c.world.terrainHeight(goal.x,goal.z);
  f.probeWorldOrigin=[goal.x,goal.z,height+1];f.eye=[goal.x,goal.z,height+3,0];
  flags.enabled=true;let t=performance.now(),progress=0;await game.prewarmWorld(f,(done,total)=>{assert(done>=0&&done<=total+.001);progress++},()=>{});const ms=performance.now()-t;flags.enabled=false;
  const world=JSON.parse(JSON.stringify(game.stats.world));assert.equal(world.bootScheduleV97.requested,world.bootScheduleV97.fromWorkers);assert.equal(world.bootScheduleV97.sync,0);
  const requests=sys.workerTrace.filter(x=>x.request),answers=sys.workerTrace.filter(x=>x.result);assert.equal(requests.length,answers.length);
  const bytes=answers.reduce((a,b)=>{for(const [k,v] of Object.entries(b.sizes))a[k]=(a[k]||0)+v;return a},{});
  const hash=crypto.createHash('sha256').update(JSON.stringify(sys.glTrace.map(x=>JSON.stringify(x)).sort())).digest('hex');
  const result={bootMs:Date.now()-start-ms,relocationMs:ms,progress,worker:world.bootScheduleV97,requested:requests.length,bytes,gl:{count:sys.glTrace.length,bytes:sys.glTrace.reduce((n,x)=>n+x.bytes,0),hash},final:{tiles:world.tiles,bytes:world.bytes,quads:world.quads,pending:world.pending,draws:world.draws,decor:world.pcDecor?.ready},requests,answers};
  console.log(JSON.stringify(result));assert(sys.draws.n>0);assert.equal(game.error(),0);
 }finally{await sys.terminateWorkers();}
})().catch(e=>{console.error(e);process.exitCode=1})
