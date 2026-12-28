/* Fault injection into the shipped controller. This test is intentionally a
 * deterministic orchestration test, not a WebGL or hardware performance claim. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const path=require('node:path'),root=path.join(__dirname,'../..');
const src=fs.readFileSync(path.join(root,'dist/rally.js'),'utf8'),start=src.indexOf('/* ENG01:'),end=src.indexOf('/* END ENG01 */',start);
assert(start>=0&&end>start);const code=src.slice(start,end)+';globalThis.rec=rallyContextV95;';
const cases=[];const turn=()=>new Promise(r=>setImmediate(r));
function fixture(opt={}){
 const byid=new Map,ev={},requests=[],presentations=[],timers=[],calls={bt:0,write:0,paused:0,traffic:0},dom={activeElement:null};
 class El{
  constructor(id){this.id=id;this.style={};this.dataset={};this.hidden=false;this.open=false;this.events={};byid.set(id,this)}
  querySelector(q){return byid.get(q==='#rw95-note'?'rw95-note':q==='h2'?'rw95-title':q.slice(1))}
  querySelectorAll(){return ['rw95-resume','rw95-restart','rw95-retry','rw95-reload'].map(x=>byid.get(x))}
  setAttribute(){} addEventListener(a,b){this.events[a]=b} focus(){dom.activeElement=this}
  showModal(){this.open=true} close(){this.open=false} click(){if(!this.hidden)this.onclick?.()}
  set innerHTML(_){for(const id of ['rw95-title','rw95-note','rw95-resume','rw95-restart','rw95-retry','rw95-reload'])new El(id)}
 }
 const gl={lost:false,error:0,NO_ERROR:0,isContextLost(){return this.lost},getError(){const x=this.error;this.error=0;return x}};
 const canvas={addEventListener(n,f){(ev[n]??=[]).push(f)},getContext(){return gl}};
 dom.createElement=()=>new El('dialog');dom.body={appendChild(){}};
 const course=opt.world?{world:{id:61},weatherElapsed:460.22,pose:{x:141.32,y:-200.93,heading:.26},weather:{phase:'Sunset',rain:.6168}}:{stage:{id:'fafe'}};
 const T={c:course,d:155.1,vel:23.1,t:90.8,clock:21.9,done:!!opt.done,demo:!!opt.demo,_propRun:{dent:.43},frame(a,v){return {s:this.d,v}}};
 const regional={active:!!opt.trial,valid:true,phase:'running',next:4,gate:200,rival:{progress:222,difficulty:'expert'}};
 const tape={length:23450,duration:170,frames:['kept']};
 const replay=opt.replay?{time:80.25,tape,playing:opt.playing??true,view:'cinematic',frame(){return {s:985}}}:null;
 const render=()=>({abandoned:0,abandonV95(){this.abandoned++},paint(f){presentations.push(f);return !opt.rejectFrame},prewarmWorld:opt.world?async(f,progress)=>progress(21,21):null});
 const ctx={document:dom,navigator:{getGamepads:()=>[]},location:{reload(){calls.reload=(calls.reload||0)+1}},
  performance:{now:()=>12345},innerWidth:1920,innerHeight:1080,ze:'chase',cameraTunings:{chase:{}},T,Et:render(),rallyReplay:replay,
  Se:!!opt.paused,fe:new Set(['KeyW']),Wt:[true],Cn:[{old:true}],stopRoad(){},RallyPerfV64:{resetPresented(){}},RallyFPSIndicator:{hide(){}},
  ee:{pace:{reset(){}},update(){},wake(){}},Ce(){},menuMusic:{sync(){}},replayPause(p){replay.playing=!p},
  RegionalTrialsUI:{active:()=>regional.active,loading:()=>false,graphicsInterrupted(){regional.valid=false},resultOpen:()=>!!opt.result,restart(){regional.valid=true;regional.next=0;calls.traffic++}},
  Greenvale:{active:!!opt.green,state:{finished:false},graphicsInterrupted(){calls.green=true}},
  bt(){T.contextPracticeV95=false;calls.bt++},V:()=>canvas,Vs(progress,car){progress(1,2,2);assert.equal(car,T.c);
   if(opt.failNext){opt.failNext=false;return Promise.reject(Error("intentional asset fault"))}
   if(opt.defer){opt.defer--;return new Promise(r=>requests.push(r))}return Promise.resolve({})},
  Hs:()=>render(),setTimeout(f,ms){timers.push([f,ms]);if(ms<15000)setImmediate(f)},console};
 Object.defineProperties(ctx,{sessionStorage:{get(){throw Error('Storage disabled')}},localStorage:{get(){throw Error('Storage disabled')}}});
 vm.createContext(ctx);vm.runInContext(code,ctx);ctx.rec.install(canvas);ctx.rec.install(canvas);assert.equal(ev.webglcontextlost.length,1);if(!opt.boot)ctx.rec.bootComplete();
 const fire=(n,o)=>{for(const f of ev[n])f(o)};
 function lose(){let prevented=false;gl.lost=true;fire('webglcontextlost',{preventDefault(){prevented=true}});assert(prevented);assert.equal(ctx.rec.state.phase,'lost')}
 function restore(){gl.lost=false;fire('webglcontextrestored',{})}
 async function wait(phase){for(let i=0;i<200&&ctx.rec.state.phase!==phase;i++)await turn();assert.equal(ctx.rec.state.phase,phase,ctx.rec.state.detail)}
 return {ctx,T,course,regional,tape,replay,gl,lose,restore,wait,byid,calls,presentations,timers,requests};
}
async function run(){
 const w=fixture({world:true}),state=JSON.stringify(w.course),old=w.ctx.Et;w.lose();assert.equal(w.ctx.Se,true);assert.equal(old.abandoned,1);assert.equal(w.ctx.fe.size,0);
 w.timers.find(t=>t[1]===15000)[0]();assert.equal(w.byid.get('rw95-reload').hidden,false);assert.equal(w.calls.reload,undefined);
 w.restore();await w.wait('ready');assert(w.presentations.length);assert.equal(JSON.stringify(w.course),state);assert.notEqual(w.ctx.Et,old);w.byid.get('rw95-resume').click();assert.equal(w.ctx.rec.state.phase,'idle');assert.equal(w.ctx.Se,false);assert.equal(w.T.vel,23.1);cases.push('Free roam: state and velocity freeze, no storage, no automatic navigation; explicit resume after presentation');
 const s=fixture({});s.lose();assert(s.T.contextPracticeV95);s.restore();await s.wait('ready');assert.match(s.byid.get('rw95-note').textContent,/personal best/);s.byid.get('rw95-resume').click();assert(s.T.contextPracticeV95);s.lose();s.restore();await s.wait('ready');s.byid.get('rw95-restart').click();assert.equal(s.calls.bt,1);assert.equal(s.T.contextPracticeV95,false);assert.equal(s.ctx.rec.state.losses,2);cases.push('WRC: interrupted practice cannot requalify; explicit fresh restart and second loss');
 const t=fixture({world:true,trial:true});t.lose();t.restore();await t.wait('ready');assert.equal(t.regional.next,4);assert.equal(t.regional.valid,false);assert.equal(t.regional.rival.progress,222);t.byid.get('rw95-restart').click();assert.equal(t.regional.valid,true);assert.equal(t.calls.traffic,1);cases.push('Regional duel: gate and rival retained, practice invalid, explicit fresh event');
 const g=fixture({world:true,green:true});g.lose();assert.equal(g.calls.green,true);g.restore();await g.wait('ready');assert.equal(g.ctx.rec.state.kind,'greenvale');g.byid.get('rw95-restart').click();assert.equal(g.calls.bt,1);cases.push('Standalone Greenvale: one-shot graphics disqualification and restart available');
 for(const playing of [false,true]){const r=fixture({done:true,replay:true,playing});r.lose();assert.equal(r.replay.playing,false);r.restore();await r.wait('ready');assert.equal(r.replay.time,80.25);assert.equal(r.replay.tape,r.tape);assert.equal(r.replay.view,'cinematic');r.byid.get('rw95-resume').click();assert.equal(r.replay.playing,playing)}cases.push('Replay: selected frame, tape, camera, paused/playing intent survive');
 for(const opt of [{paused:true},{done:true},{world:true,result:true}]){const x=fixture(opt);x.lose();x.restore();await x.wait('ready');x.byid.get('rw95-resume').click();assert.equal(x.ctx.Se,!!opt.paused)}cases.push('Existing pause and finished results stay paused');
 const a=fixture({world:true,defer:1});a.lose();a.restore();await turn();assert.equal(a.requests.length,1);a.lose();a.restore();a.requests[0]({});await a.wait('ready');assert.equal(a.presentations.length,1);assert.equal(a.ctx.rec.state.losses,2);cases.push('Double loss during decode: stale generation cannot present or supersede');
 const f=fixture({failNext:true});f.lose();f.restore();await f.wait('failed');assert.equal(f.byid.get('rw95-resume').hidden,true);assert.equal(f.ctx.Se,true);f.byid.get('rw95-retry').click();await f.wait('ready');assert.equal(f.calls.reload,undefined);cases.push('Asset failure: blocked practice and retained drive, explicit successful retry');
 const bad=fixture({});bad.lose();bad.gl.error=1282;bad.restore();await bad.wait('failed');bad.byid.get('rw95-retry').click();await bad.wait('ready');cases.push('GL failure cannot claim a recovered frame; explicit successful retry');
 const b=fixture({boot:true});b.lose();b.restore();await b.wait('failed');assert.equal(b.byid.get('rw95-reload').hidden,false);assert.equal(b.byid.get('rw95-retry').hidden,true);assert.equal(b.calls.reload,undefined);cases.push('First boot interrupted: explicit reload offered only, no false recovered run');
 assert(src.includes('if(T.contextPracticeV95&&!T.c.world)'));assert(src.includes('const valid=!T.contextPracticeV95&&T.done'));assert(src.includes('record=!graphicsInvalidV95&&!timingLimitedV85'));
 console.log(JSON.stringify({passed:cases.length,cases,renderer:'controlled fault-injection doubles, not hardware'},null,2));
}
run().catch(e=>{console.error(e);process.exitCode=1});
