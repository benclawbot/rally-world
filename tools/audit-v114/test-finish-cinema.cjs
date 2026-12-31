'use strict';
const assert=require('node:assert/strict');
const {context,html}=require('../audit-v111/entry-32.cjs');
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function road(c,d){const p=d+50,j=clamp(Math.floor(p),0,c.road.length-2),u=clamp(p-j,0,1);return c.road[j].map((x,i)=>x+(c.road[j+1][i]-x)*u)}
function pilot(g){const here=road(g.c,g.d),next=road(g.c,g.d+7+.5*Math.abs(g.vel)),hd=here[3]+g.yaw;
 const dx=next[0]-here[0]-g.lat*Math.cos(here[3]),dy=next[1]-here[1]+g.lat*Math.sin(here[3]);
 return clamp(Math.atan(4.9*(dx*Math.cos(hd)-dy*Math.sin(hd))/Math.max(8,dx*dx+dy*dy))/(.465/(1+.0047*g.vel*g.vel)),-1,1);}
const pose=g=>[g.d,g.clock,g.gear,g.hits,g.recoveries,g.t,g.vel,g.side,g.yaw];
(async()=>{
 const report=[];
 for(const method of ['auto','keyboard','controller','touch']){
  const sys=context('fafe',{},true,null,{mobile:method==='touch'}),{node,c,pad}=sys,wait=ms=>new Promise(r=>setTimeout(r,ms));
  for(let i=0;i<7000&&!c.stageTest;i++){assert(!sys.log.some(x=>x.startsWith('ERROR')),sys.log.join('\n'));await wait(10)}assert(c.stageTest);
  const g=c.stageTest.run;sys.connect();
  let now=c.performance.now()+4;const tick=(seconds=1/30)=>{now+=seconds*1000;c.nextFrame(now)};
  tick();g.d=g.c.length-124;g.vel=13;g.gear=3;g.lat=0;g.yaw=0;g.side=0;
  // Begin at real final sector and drive through its real road/finish normally.
  // All replay frames are captured by the production frame/tape loop.
  let n=0;for(;n<720&&!g.done;n++){
   const turn=pilot(g),x=(-.55+Math.sqrt(.3025+1.8*Math.abs(turn)))/.9;
   pad.axes[0]=Math.sign(turn)*(.105+.895*x);pad.buttons[7].value=clamp((13-g.vel)*.55,0,1);pad.buttons[6].value=clamp((g.vel-13)*.55,0,1);tick();
  }
  assert(g.done,'real finish did not happen '+g.d);assert(c.stageTest.tape.playable&&c.stageTest.tape.duration>5.8);
  const result=pose(g),saved=new Map(sys.store),priorFullscreen=sys.full.requests,priorExits=sys.full.exits,priorMuted=node('#sound').getAttribute('aria-pressed');
  assert.equal(c.stageTest.replay.view,'finish');assert(!node('#finish-cinema').hidden&&node('#finish').hidden&&node('#replay-panel').hidden);
  assert.equal(node('#finish-cinema-time').textContent,node('#result').textContent);assert(c.stageTest.replay.time>0&&c.stageTest.replay.time<c.stageTest.replay.duration);
  const clipStart=c.stageTest.replay.time,tape=c.stageTest.tape.duration,s0=c.stageTest.replay.s;
  pad.axes[0]=0;pad.buttons[6].value=0;pad.buttons[7].value=1; // held throttle deliberately cannot mutate results.
  for(let i=0;i<6;i++)tick();
  assert(c.stageTest.replay.s>=s0);assert.deepEqual(pose(g),result);
  if(method==='keyboard')sys.keyEvent('keydown','Escape');
  if(method==='controller'){pad.buttons[1].value=1;tick();pad.buttons[1].value=0;}
  if(method==='touch')node('#finish-cinema-skip').click();
  if(method==='auto'){let fadeSeen=false,blackSeen=false,prev=0;
   for(let i=0;i<220&&c.stageTest.replay;i++){tick();const o=Number(node('#finish-cinema-fade').style.opacity);if(c.stageTest.replay){assert(o>=prev-1e-6);prev=o;if(o>0&&o<1)fadeSeen=true;if(o===1)blackSeen=true;}}
   assert(fadeSeen&&blackSeen,'smooth fade and black endpoint not observed');}
  assert.equal(c.stageTest.replay,null,method+' did not exit');assert(node('#finish-cinema').hidden&&!node('#finish').hidden&&node('#replay-panel').hidden);
  assert.deepEqual(pose(g),result);assert.equal(sys.full.requests,priorFullscreen);assert.equal(sys.full.exits,priorExits);assert.equal(node('#sound').getAttribute('aria-pressed'),priorMuted);
  for(const [k,v] of saved)if(k.includes('clock-v85'))assert.equal(sys.store.get(k),v);
  assert.equal(c.stageTest.tape.duration,tape);assert(c.stageTest.tape.playable);
  node('#replay').click();assert.equal(c.stageTest.replay.view,'cinematic');assert.equal(c.stageTest.replay.time,0);
  node('#replay-exit').click();assert.deepEqual(pose(g),result);assert.equal(c.stageTest.replay,null);
  assert(sys.draws.maxTextureUnit<32);
  report.push({method,actualFinalSectorTicks:n,finishClock:g.clock,replayDuration:tape,clipStart,clipLength:tape-clipStart,maxTextureUnit:sys.draws.maxTextureUnit,finishImmutable:true,normalReplayFromStart:true,hits:g.hits});
 }
 console.log(JSON.stringify({passed:true,report},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
