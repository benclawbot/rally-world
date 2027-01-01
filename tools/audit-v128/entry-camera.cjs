const assert=require('assert/strict'),{performance}=require('perf_hooks');
const {context}=require('../audit-v119/entry-fixture.cjs');
(async()=>{
 const sys=context('fir-pass',{'firPass.car':'works','firPass.controls':JSON.stringify({camera:'chase',auto:true})},true,null,{mobile:false});
 const start=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<120000)await new Promise(r=>setTimeout(r,20));
 assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));
 const s=sys.c.stageTest,g=s.run,render=s.game,original=render.paint;let frames=[],time=performance.now()+25;
 render.paint=function(f){const drawn=original.call(this,f);if(drawn!==false)frames.push({transition:!!f.cameraTransitionV128,view:f.chase?f.roof?'roof':'chase':f.fp?'driver':'behind',eye:f.eye.slice(0,3)});return drawn;};
 const tick=n=>{while(n--){time+=1000/60;sys.c.nextFrame(time);}};
 sys.connect();sys.pad.buttons[7].value=.5;tick(12);
 let count=0;
 for(const view of ['driver','behind','roof','chase']){
  frames=[];sys.keyEvent('keydown','KeyC');sys.keyEvent('keyup','KeyC');tick(80);
  assert(frames.filter(f=>f.transition).length>10,view+' did not move continuously');
  assert.equal(frames.at(-1).view,view);assert.equal(frames.at(-1).transition,false);
  for(let i=1;i<frames.length;i++)assert(Math.hypot(...frames[i].eye.map((x,j)=>x-frames[i-1].eye[j]))<2.5);
  count+=frames.length;
 }
 assert(g.vel>0,'car stopped driving');assert.equal(sys.draws.maxTextureUnit<=31,true);
 console.log(JSON.stringify({count,velocity:g.vel,draws:sys.draws.n,maxTextureUnit:sys.draws.maxTextureUnit,fullScreenRequests:sys.full.requests,pass:true}));
 process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});
