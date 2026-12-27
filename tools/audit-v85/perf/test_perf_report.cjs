const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),s=fs.readFileSync(process.argv[2],'utf8');
const start=s.indexOf('const RallyFPSIndicator=(()=>{'),end=s.indexOf('/* WORLD_OPTICAL_BUDGET_V64 */',start);assert(start>0&&end>start);
for(const enabled of [true,false]){
 const document={hidden:false,body:{appendChild(x){document.box=x}},createElement(){return{style:{},setAttribute(){}}}};
 const c={URLSearchParams,performance,location:{search:enabled?'?perf=1':''},document};vm.createContext(c);
 vm.runInContext(s.slice(start,end)+';globalThis.f=RallyFPSIndicator;globalThis.p=RallyPerfV64;',c);
 const f=c.f;f.tick(0,true,{},true);for(let i=1;i<=120;i++){c.p.frame(1000/60);f.tick(i*1000/60,true,{},i%2===0);}
 if(enabled){let q=c.rallyPerformanceReport();assert(Math.abs(q.fps-30)<1e-7);assert.equal(q.heldFrames,60);assert.equal(q.presentedFrames,61);assert(Math.abs(q.onePercentLow-30)<1e-7);
 f.hide();f.tick(10000,true,{},true);q=c.rallyPerformanceReport();assert(q.p99Ms<40);
 c.document.hidden=true;f.tick(20000,true,{},true);c.document.hidden=false;f.tick(60000,true,{},true);assert(c.rallyPerformanceReport().p99Ms<40);
 }else assert(document.box.textContent.startsWith('30.0 FPS'));
}console.log('PASS: actual diagnostic and normal HUD report 30 FPS for 60 attempted/30 shown, one-percent low uses presents, pause/background excluded.');
