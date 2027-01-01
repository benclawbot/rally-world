const fs=require('fs'),assert=require('assert/strict'),path=require('path'),{performance}=require('perf_hooks');
const BASE=process.cwd(),candidate=path.resolve('dist/rally.js');
process.env.RALLY_TEST_SOURCE=process.env.SOURCE||candidate;
const {context}=require(path.join(BASE,'tools/audit-v119/entry-fixture.cjs'));
const pause=ms=>new Promise(r=>setTimeout(r,ms));
const slug='ouninpohja';
(async()=>{const sys=context(slug,{'firPass.car':'works'},true,null,{mobile:false});const init=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-init<120000)await pause(20);
assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));const g=sys.c.stageTest.run,api=sys.c.rallyInputTelemetryV124QA;
sys.connect();let controls=sys.c.stageTest.controls();sys.pad.axes=[.7,0,0,0];sys.pad.buttons[7].value=1;controls=sys.c.stageTest.controls();assert.equal(controls.gas,1);assert(controls.turn>.4);
if(api){
 const prof={id:sys.pad.id,axisCount:4,buttonCount:17,steer:{kind:'axes',index:0,rest:0,full:-1,right:1},gas:{kind:'axes',index:1,rest:0,full:1},brake:{kind:'axes',index:2,rest:0,full:1},up:{kind:'buttons',index:5,rest:0,full:1},down:{kind:'buttons',index:4,rest:0,full:1}};
 assert(api.setProfile(prof,0));sys.pad.axes=[0,0,0,0];sys.pad.buttons[7].value=0;sys.c.stageTest.controls();sys.pad.axes=[-.6,.8,.3,0];controls=sys.c.stageTest.controls();assert(controls.turn<-.5&&controls.gas>.7&&controls.brake>.2);
 api.setProfile(null);sys.pad.axes=[.7,0,0,0];sys.pad.buttons[7].value=1;controls=sys.c.stageTest.controls();assert.equal(controls.gas,1);
}
let samples=0,total=0;let last=performance.now()+30;
for(let frame=0;frame<180;frame++){last+=1000/60;const a=performance.now();sys.c.nextFrame(last);total+=performance.now()-a;samples++;}
assert(Number.isFinite(g.vel)&&g.vel>0&&g.running);
if(api){const q=api.telemetry.summary();assert(q.samples>10&&q.maximumSpeed>0&&q.averageThrottle>0);assert(api.telemetry.csv().includes('speed_kmh'));console.log({summary:q});}
console.log(JSON.stringify({source:process.env.RALLY_TEST_SOURCE,frames:samples,meanWallMs:total/samples,velocity:g.vel,clock:g.clock,draws:sys.draws.n,softwareFixtureOnly:true}));
})().catch(e=>{console.error(e);process.exit(1)});
