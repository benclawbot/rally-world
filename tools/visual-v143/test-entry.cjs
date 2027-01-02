const {context}=require('./entry-fixture.cjs'),assert=require('node:assert/strict');
(async()=>{
const sys=context('monte-lerno',{},true);const start=performance.now();while(performance.now()-start<90000&&!sys.c.stageTest&&!sys.log.some(s=>s.startsWith('ERROR')))await new Promise(r=>setTimeout(r,15));
assert.ok(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
const g=sys.c.stageTest.run;assert.equal(g.c.stage.id,'monte-lerno');assert.equal(g.demo,false);assert.equal(sys.track.paused,true);assert(g.c.length>1000);
const before=g.d;
for(let i=0;i<60;i++)sys.c.nextFrame(sys.c.performance.now()+16.67);
assert(sys.draws.n>0);
console.log(JSON.stringify({stage:g.c.stage.id,loaded:true,directStart:!g.demo,draws:sys.draws.n,length:g.c.length,errors:sys.log.filter(x=>x.startsWith('ERROR')),startMetres:before,rendered:true,instrumentedEntry:true}));
})().catch(e=>{console.error(e);process.exitCode=1});
