const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const s=fs.readFileSync('dist/rally.js','utf8');
const a=s.indexOf('const RallyFPSIndicator=(()=>{'),b=s.indexOf('\n})();',a)+6;
assert(a>=0&&b>a);
function fixture(search){
 let created=0,attached=0,present=0,bench=0,box=null;
 const document={hidden:false,body:{appendChild(o){attached++;box=o}},createElement(){created++;return {style:{},setAttribute(){}}}};
 const context={URLSearchParams,location:{search},document,performance:{now:()=>0},RallyPCBenchmarkV89:{active:true,present(){bench++},pause(){}},RallyPerfV64:{enabled:true,present(){present++},resetPresented(){}}};
 vm.createContext(context);vm.runInContext(s.slice(a,b)+';globalThis.f=RallyFPSIndicator;',context);
 for(let i=0;i<=120;i++)context.f.tick(i*1000/60,true,{stats:{graphics:'auto',graphicsLevel:'low',renderWidth:960,renderHeight:341}},true);
 return {created,attached,present,bench,box};
}
for(const url of ['', '?v=106','?benchmark=1','?perf=0','?perf=1','?fps=0','?fps=1&perf=1','?fps=1&perf=0']){
 const r=fixture(url);assert.equal(r.created,0,url);assert.equal(r.attached,0,url);assert.equal(r.bench,121,url);assert.equal(r.present,121,url);
}
const d=fixture('?fps=1');assert.equal(d.created,1);assert.equal(d.attached,1);assert.match(d.box.textContent,/60\.0 FPS/);assert.match(d.box.textContent,/AUTO \/ LOW/);
console.log('PASS: zero test HUD elements during normal playback; explicit opt-in only; benchmark and performance recording still receive every frame.');
