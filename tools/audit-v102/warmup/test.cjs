/* Node >=18, no dependencies. Run with the V101 baseline and a patched candidate:
 * node test.cjs BASE.js CANDIDATE.js
 * Executes the actual bundled planning, live/boot scheduling, decode and hold-check
 * functions, with a deterministic tile/worker clock. This is not an FPS benchmark. */
'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const [basepath,candpath]=process.argv.slice(2);if(!basepath||!candpath)throw Error('BASE.js CANDIDATE.js');
const before=fs.readFileSync(basepath,'utf8'), after=fs.readFileSync(candpath,'utf8');
const cut=s=>s.slice(s.indexOf(' let pcActive=false,pcBootMode=false'),s.indexOf(' const streamPerf=stats.streamPerf='));
assert(cut(before).length>3500&&cut(before).length<14000);
assert(cut(after).includes('pcPlanSettledV102'));
const invariant=(s)=>{const where=s.match(/pcReady\.(delete|clear)\(/g)||[];assert.deepEqual(where,['pcReady.delete(']);assert(/function pcPlan\(\)[\s\S]*?pcReady.delete\(k\)/.test(cut(s)));assert(/if\(d<=pcWake\+32\)[\s\S]{0,240}pcTodo.push\([\s\S]{0,90}pcVisible.push/.test(cut(s)));};
invariant(before);invariant(after);
function rig(s,worker=true){
 const met={readyHas:0,hypot:0,plans:0},tc=Math,math=Object.create(Math);math.hypot=(...v)=>{met.hypot++;return tc.hypot(...v)};
 const blk=cut(s).replace('function pcPlan(){','function pcPlan(){\n met.plans++;');
 // Use the actual scheduler and fallback generators without WebGL or a wall clock.
 const script=`let cx=0,cz=0,now=0,leanWorld=false,small=false,TILE=256,SHOULDER=5;
 const stats={},tiles=new Map(),world={},waiting=[],installs=[];const tileKey=(x,z)=>x+','+z;
 const performance={now:()=>now+=.2};
 const tileWorker=worker?{failed:false,generate(ix,iz){const req={ix,iz};waiting.push(req);return {then(ok,no){req.ok=ok;req.no=no;}}}}:null;
 function* pcDecodeDecor(data){for(let i=0;i<7;i++)yield i;return data;}
 const item=(ix,iz)=>({patch:{bins:[{rows:[],pcN:1}],mark:tileKey(ix,iz)},verge:[ix,iz]});
 const globalThis={WorldUnderstory:{*buildSteps(w,x,z){for(let i=0;i<9;i++)yield i;return item(x,z).patch;}},WorldVerge:{cards(w,x,z){return [x,z];}}};
 function driveHeight(){} function lattice(){}
 `+blk+`
 const _has=pcReady.has.bind(pcReady);pcReady.has=k=>{met.readyHas++;return _has(k)};
 pcActive=true;
 for(let ix=-7;ix<=9;ix++)for(let iz=-7;iz<=7;iz++){const k=tileKey(ix,iz);tiles.set(k,{ix,iz,step:8});}
 return {
  move(x,z){cx=x;cz=z;},
  tick(boot=false){pcTickDecor(boot);return pcVisualReady();},
  activate(v){pcActive=v;}, boot(v){pcBootMode=v;}, plan:()=>pcPlan(),
  workerFail(v){if(tileWorker)tileWorker.failed=v;},
  resolve(n,kind=0,reverse=false){for(let i=0;i<n&&waiting.length;i++){const q=reverse?waiting.pop():waiting.shift();if(kind===2)q.no(Error('test'));else q.ok(kind===1?null:{decor:item(q.ix,q.iz)});}},
  fill(){pcPlan();for(const q of pcTodo)pcInstall(q.k,q.t.ix,q.t.iz,item(q.t.ix,q.t.iz));},
  clearJobs(){for(const j of pcJobs.values())j.it?.return?.();pcJobs.clear();pcDirty=true;},
  replaced(ix,iz){const k=tileKey(ix,iz),t={...tiles.get(k)};tiles.set(k,t);pcSameTile(t,pcGet(t));pcDirty=true;},
  state(){return {ready:[...pcReady].map(([k,e])=>[k,e.patch.mark]),jobs:[...pcJobs].map(([k,e])=>[k,!!e.it]),waiting:waiting.map(q=>[q.ix,q.iz]),todo:pcTodo.map(q=>q.k),visible:pcVisible.map(q=>q.k),stat:{...pcStat}};},
  empty(){return !pcJobs.size&&pcTodo.every(q=>pcReady.get(q.k));}};
 `;
 return {r:new Function('Math','met','worker',script)(math,met,worker),met};
}
let eq=0,rows=[];
const erase=m=>{m.readyHas=m.hypot=m.plans=0};
function scenario(label,worker,fn){
 const A=rig(before,worker),B=rig(after,worker);
 const both=(name,...args)=>{const x=A.r[name](...args),y=B.r[name](...args);assert.deepEqual(x,y,label+' '+name);return y;};
 const snap=()=>{assert.deepEqual(B.r.state(),A.r.state(),label+' scheduling/stats');eq++;};
 const tick=(boot=false,n=1)=>{for(let i=0;i<n;i++){both('tick',boot);snap();}};
 fn(both,tick,snap,A,B);
 rows.push({scenario:label,baseline:A.met,candidate:B.met});
}
scenario('300 resident frames',true,(b,t,s,A,B)=>{b('fill');b('boot',true);t(true,2);b('boot',false);t();erase(A.met);erase(B.met);t(false,300);assert(B.met.readyHas===0);assert(B.met.hypot===300);assert(A.met.readyHas>5000);});
scenario('worker results out of order / rejection / stale callbacks',true,(b,t,s)=>{b('plan');t(false,4);b('resolve',1,0,true);t(false,3);b('resolve',2,2);t(false,8);b('resolve',2,1);t(false,6);b('clearJobs');b('move',1000,-90);t();b('resolve',3,0,true);t(false,4);b('workerFail',true);b('resolve',6,1);for(let i=0;i<65;i++)t();b('move',0,0);t(false,20);b('workerFail',false);for(let i=0;i<150;i++){b('resolve',2,i%13===0?1:0,i%5===0);t();}s();});
scenario('no worker, cancellation and large reversal',false,(b,t,s)=>{b('plan');t(false,18);b('move',-1300,720);t(false,7);b('clearJobs');t(false,60);b('move',830,-260);t(false,180);b('move',0,-20);t(false,550);assert(b('empty'));s();});
scenario('teleport, full-ring replan, near crossing and renderer inactive',true,(b,t,s)=>{b('fill');t(false,50);b('move',15,12);t(false,10);b('move',28.7,0);t(false,6);b('move',40,18);t(false,3);b('replaced',1,0);t();b('replaced',8,-7);t();b('activate',false);b('move',1232,560);t(false,5);b('activate',true);for(let i=0;i<110;i++){b('resolve',2);t();}b('move',0,0);t();b('replaced',4,0);for(let i=0;i<125;i++){b('resolve',2);t();}s();});
scenario('no startup changes (cold no-worker)',false,(b,t,s,A,B)=>{b('boot',true);b('plan');for(let i=0;i<450&&!b('empty');i++)t(true);assert(b('empty'));assert.deepEqual(B.met,A.met,'boot operation parity');s();});
console.log(JSON.stringify({checkpointsCompared:eq,profiles:rows,verified:'Identical queue, priority, installs, pending jobs and missing-detail counters at every checked tick; no new startup, program compile or GPU work specified.'},null,2));
