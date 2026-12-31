'use strict';
const assert=require('node:assert/strict');
const {context,html}=require('../audit-v111/entry-32.cjs');
(async()=>{
 const sys=context('fafe',{},true,null,{mobile:false});
 const {node,c}=sys,wait=ms=>new Promise(r=>setTimeout(r,ms));
 for(let i=0;i<6000&&!c.stageTest;i++){assert(!sys.log.some(x=>x.startsWith('ERROR')),sys.log.join('\n'));await wait(10)}
 assert(c.stageTest);const g=c.stageTest.run;
 for(let i=0;i<120;i++){g.tick(1/120,{gas:.6,auto:true});if(i%8===0)c.nextFrame(c.performance.now()+20);}
 g.d=g.c.length-.005;g.vel=16;g.running=true;g.clock=85;c.nextFrame(c.performance.now()+40);
 assert(g.done&&c.stageTest.tape.playable);
 const result=[g.d,g.clock,g.gear,g.hits,g.recoveries,g.t];
 const click=id=>node('#'+id).click();click('replay');
 assert.equal(c.stageTest.replay.view,'cinematic');assert.equal(c.stageTest.replay.time,0);
 click('replay-play');assert(!c.stageTest.replay.playing);
 const time=c.stageTest.replay.duration*.3;node('#replay-timeline').oninput({target:{value:String(time)}});
 for(const view of ['television','dynamic','body','chase','driver','behind','roof','cinematic']){
  assert(html.includes('id="replay-view-'+view+'"'));
  click('replay-view-'+view);assert.equal(c.stageTest.replay.view,view);assert.equal(c.stageTest.replay.time,time);
  assert.equal(node('#replay-view-'+view).getAttribute('aria-pressed'),'true');
  c.nextFrame(c.performance.now()+20);
  assert.equal(c.stageTest.replay.time,time);
 }
 click('replay-restart');assert.equal(c.stageTest.replay.time,0);assert(c.stageTest.replay.playing);
 c.nextFrame(c.performance.now()+20);assert(c.stageTest.replay.time>0);
 click('replay-exit');assert.equal(c.stageTest.replay,null);assert.deepEqual([g.d,g.clock,g.gear,g.hits,g.recoveries,g.t],result);
 assert(sys.draws.maxTextureUnit<32);console.log(JSON.stringify({passed:true,views:8,pausedSeekPreserved:true,restart:true,finishedRunImmutable:true,maxTextureUnit:sys.draws.maxTextureUnit},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
