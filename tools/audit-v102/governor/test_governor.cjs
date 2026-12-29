#!/usr/bin/env node
'use strict';
// Usage: node test_governor.cjs V101_RUNTIME CANDIDATE_RUNTIME [RESULTS.json]
// Tests the exact closure and presented-frame integration, not a duplicate model.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const [baselinePath,candidatePath,outputPath]=process.argv.slice(2);
if(!candidatePath)throw Error('usage: node test_governor.cjs V101_RUNTIME CANDIDATE_RUNTIME [RESULTS.json]');
const source=[baselinePath,candidatePath].map(p=>fs.readFileSync(p,'utf8'));
const rows=[], results={type:'Synthetic presented-frame cadence, not hardware FPS or CPU/GPU attribution',rows};
let cases=0;
function scope(s,a,b,end=''){const i=s.indexOf(a);assert(i!==-1,'missing '+a);const j=s.indexOf(b,i);assert(j!==-1,'missing '+b);return s.slice(i,j)+end;}
function getG(s,{world=true,level='auto',fixed=false,touch=false,software=false}={}){
 const js=scope(s,'globalThis.GraphicsSettings=(()=>{','\n})();','\n})();');
 const c={URLSearchParams,innerWidth:2560,innerHeight:1600,devicePixelRatio:1,matchMedia:()=>({matches:touch}),navigator:{userAgent:touch?'Android':'Desktop'},location:{search:'?'+(world?'mode=world':'stage=fafe')+'&graphics='+level+(fixed?'&perfFixed=1':'')}};
 vm.createContext(c);vm.runInContext(js,c);const g=c.GraphicsSettings;
 g.configure(touch,software,world,'AMD Radeon 780M Graphics');return g;
}
function play(g,frames,dt,start){
 let s=start||g.initial(),elapsed=0,events=[];
 for(let i=0;i<frames;i++){
  const ms=typeof dt==='function'?dt(s,i,elapsed):dt,old=s.scale;
  s=g.step(s,ms);elapsed+=ms;
  if(s.scale!==old)events.push({frame:i+1,atMs:+elapsed.toFixed(1),from:old,to:s.scale});
 }
 return {s,events,elapsed};
}
const near=(a,b,eps=.0001)=>assert(Math.abs(a-b)<=eps,`${a} != ${b}`);
const arreq=(actual,expected)=>assert.deepEqual(actual,expected);
const stepS=(g,ms,s)=>g.step(s,ms);
const gs=source.map(s=>getG(s)), [old,now]=gs;
function row(name,a,b,input='cadence identical at every scale'){
 rows.push({name,input,v101:a.s.scale,candidate:b.s.scale,v101Changes:a.events.length,candidateChanges:b.events.length,candidateEvents:b.events.slice(0,12)});
}
function pair(name,dt,n){const a=play(old,n,dt),b=play(now,n,dt);row(name,a,b);return [a,b];}
for(const world of [true,false]){
 const [g0,g1]=source.map(s=>getG(s,{world}));
 for(const ms of [23,29,39,42]){
  const a=play(g0,420,ms),b=play(g1,420,ms);
  assert(a.s.scale<.88);assert.equal(b.s.scale,.88);assert.equal(b.s.scaleTrial.phase,0);
  assert.deepEqual(b.events.map(x=>x.to),[.8,.88]);row((world?'World':'WRC')+' / unchanged '+ms+' ms',a,b);cases++;
 }
}
{
 const [a,b]=pair('Every third refresh missed (same after cut)',(_,i)=>i%3===2?33.34:16.67,400);
 assert(a.s.scale<.88);assert.equal(b.s.scale,.88);assert.equal(b.s.scaleTrial.phase,0);cases++;
}
{
 const [a,b]=pair('Every third refresh missed only at upper scale',(s,i)=>s.scale>.8&&i%3===2?33.34:16.67,350);
 assert.equal(b.s.scale,.8);assert.equal(b.s.scaleTrial,undefined);cases++;
}
{
 const dt=s=>7+18*(s.scale/.88)**2;
 const [a,b]=gs.map(g=>play(g,500,dt));row('Pixel-bound modeled workload',a,b,'illustrative model 7 + 18 * (scale / 0.88)^2 ms');
 assert(b.s.scale<=.66&&dt(b.s)<17);assert(b.events.every(x=>x.to<x.from));assert.equal(b.s.scaleTrial,undefined);cases++;
}
{
 const dt=s=>s.scale>.75?33.34:16.67;
 const [a,b]=gs.map(g=>play(g,340,dt));row('Vsync threshold takes two cuts',a,b,'33.34 ms above 0.75 scale, otherwise 16.67 ms');
 assert.deepEqual(b.events.map(x=>x.to),[.8,.72]);assert.equal(b.s.scaleTrial,undefined);cases++;
}
{
 const [a,b]=pair('Hard 30 Hz cap, no gain',33.34,450);
 assert(a.s.scale<.88);assert.deepEqual(b.events.map(x=>x.to),[.8,.72,.88]);assert.equal(b.s.scaleTrial.phase,0);cases++;
}
{
 const a=play(now,420,24);const b=play(now,1200,s=>35*(s.scale/.88)**2,a.s);
 assert(a.s.scaleTrial.until-a.s.scaleClock>50000);assert(b.events.length);assert(b.events[0].atMs<1500,'materially different workload unlocks before 60s');
 assert(b.s.scale<.88);rows.push({name:'Material change during 60s no-gain lock',firstReprobeMs:b.events[0].atMs,endingScale:b.s.scale});cases++;
}
{
 const b=play(now,65000,24),restore=b.events.filter(x=>x.to===.88),drops=b.events.filter(x=>x.from===.88);
 assert(drops.length>=5&&restore.length>=5);
 const holds=drops.slice(1,5).map((x,i)=>+(x.atMs-restore[i].atMs).toFixed(1));
 [60000,120000,240000,480000].forEach((n,i)=>assert(holds[i]>=n&&holds[i]<n+2000,`${holds[i]} != ${n}`));
 rows.push({name:'No-gain retry intervals on unchanged 24ms',holdsMs:holds});cases++;
}
{
 let s=now.initial();const img=play(now,480,16.67,s);assert.equal(img.s.scale,.92,'legacy stable raise');
 for(const ms of [NaN,0,-1,Infinity])assert.equal(now.step(img.s,ms),img.s);
 assert.equal(now.step(img.s,180000,false),img.s);cases++;
 const h=play(now,450,(_,i)=>i%75===74?180:16.67);assert.equal(h.events.length,0);cases++;
 const opening=play(now,22,26);assert.equal(opening.s.scale,.8);const before=JSON.stringify(opening.s);
 const next1=now.step(opening.s,23),next2=now.step(opening.s,23);assert.equal(JSON.stringify(opening.s),before);assert.equal(JSON.stringify(next1),JSON.stringify(next2));
 assert.equal(now.step(opening.s,150000,false),opening.s);cases++;
 const independent=now.initial();assert(!independent.scaleTrial&&!independent.scaleClock);cases++;
}
{
 const g=getG(source[1],{world:false});let a=play(g,32,26);assert.equal(a.s.scale,.8);assert(a.s.scaleTrial?.phase);
 let changed={...a.s,scale:.62};let b=play(g,250,16.67,changed);
 assert.equal(b.s.scale,.62,'external scale correction cannot be undone by a stale pending trial');cases++;
}
{
 const g=getG(source[1]);let st={...g.initial(),scale:1.5};
 const b=play(g,100,s=>s.scale===1.5?23:21.8,st);
 assert(b.events[0].to<1.5);
 assert(b.s.scale<1.5&&!b.s.scaleTrial,'small stable benefit at high original resolution is retained');
 cases++;
}
{
 for(const world of [true,false]){
  const [g0,g1]=source.map(s=>getG(s,{world}));
  for(const ms of [60,105,260,1000]){let a=g0.initial(),b=g1.initial();for(let i=0;i<40;i++){a=g0.step(a,ms);b=g1.step(b,ms);assert.equal(a.scale,b.scale,'cold emergency parity');assert.equal(a.msaa,b.msaa);}cases++;}
 }
 for(const s0 of [play(now,25,24).s,play(now,420,24).s,play(now,380,33.34).s]){
  let a=s0,b=s0;for(let i=0;i<30;i++){a=old.step(a,120);b=now.step(b,120);assert.equal(a.scale,b.scale,'emergency reduction never obstructed by a pending trial or lock');}
  assert.equal(b.scale,.65);cases++;
 }
}
const pattern=Array.from({length:960},(_,i)=>i<100?16.67:i<370?(i%7===0?110:24):i<600?9:i<650?290:33.34);
{
 const profiles=[];
 for(const world of [true,false]){
  for(const level of ['low','medium','high','ultra'])profiles.push({world,level});
  profiles.push({world,software:true},{world,touch:true},{world,software:true,touch:true},{world,fixed:true});
  for(const level of ['low','medium','high','ultra'])profiles.push({world,fixed:true,level});
 }
 for(const profile of profiles){
  const [a,b]=source.map(s=>getG(s,profile));let x=a.initial(),y=b.initial();
  for(let i=0;i<pattern.length;i++){const visible=i%85!==17;x=a.step(x,pattern[i],visible);y=b.step(y,pattern[i],visible);assert.equal(JSON.stringify(x),JSON.stringify(y),'non-target profile changed '+JSON.stringify(profile));}
  for(const [w,h] of [[1920,1080],[2560,1600],[3840,2160]]){
   assert.equal(JSON.stringify(a.budget(w,h,1,16384,x.scale)),JSON.stringify(b.budget(w,h,1,16384,y.scale)));
  }cases++;
 }rows.push({name:'Manual, mobile, software and fixed profiles unchanged',profiles:profiles.length,comparisons:profiles.length*pattern.length});
}
{
 const corp=source.map(s=>scope(s,'observe(ms){trafficRender?.observe(ms);if(perfFixedWorld)return;', '},error:()=>t.getError()','}'));
 assert.equal(corp[0],corp[1],'outer allocation rollback, hidden, presented and fixed wiring unchanged');
 const c={...{},GraphicsSettings:now,document:{hidden:false},perfFixedWorld:false,trafficRender:null,resolution:now.initial(),On:.88,renderW:1408,ot:1600,fail:false,allocations:[],warnings:[],console:{warn(){}}};
 c.$t=()=>{c.allocations.push(c.On);if(c.fail&&c.On>.8)throw Error('mock GPU allocation failure');};
 vm.createContext(c);vm.runInContext('globalThis.probeHost={'+corp[1]+'}',c);
 c.probeHost.lastPresented=true;
 for(let i=0;i<34;i++)c.probeHost.observe(24);assert.equal(c.On,.8);
 const f=c.resolution,nowClock=f.scaleClock;c.document.hidden=true;for(let i=0;i<20;i++)c.probeHost.observe(500);assert.equal(c.resolution,f);
 c.document.hidden=false;c.probeHost.lastPresented=false;for(let i=0;i<5;i++)c.probeHost.observe(200);assert.equal(c.resolution.scaleClock,nowClock);
 c.probeHost.lastPresented=true;c.perfFixedWorld=true;const timers=c.resolution;for(let i=0;i<20;i++)c.probeHost.observe(20);assert.equal(timers,c.resolution);c.perfFixedWorld=false;
 c.fail=true;for(let i=0;i<500;i++)c.probeHost.observe(24);
 assert.equal(c.probeHost.failedBoost,true);assert.equal(c.On,.8);assert.equal(c.allocations.filter(x=>x===.88).length,1,'never retry an allocation that failed');assert.equal(c.resolution.scaleTrial?.phase,0);cases+=4;
 rows.push({name:'Real outer renderer observer, synthetic rejected framebuffer allocation',attemptScales:c.allocations,finalScale:c.On,upscaleDisabled:c.probeHost.failedBoost});
}
results.cases=cases;results.result='PASS';const json=JSON.stringify(results,null,2);if(outputPath)fs.writeFileSync(outputPath,json+'\n');console.log(`PASS: ${cases} regression cases. All timings synthetic; not a GPU benchmark.`);for(const row of rows)console.log(JSON.stringify(row));
