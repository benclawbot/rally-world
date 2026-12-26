'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),crypto=require('crypto');
function boot(file,flag){const s=fs.readFileSync(file,'utf8'),ctx={console,TextDecoder,URLSearchParams,location:{search:'?qa=1&mode=world'+(flag?'&extremeV81=1':'')},matchMedia:()=>({matches:false}),addEventListener(){}};vm.createContext(ctx);vm.runInContext(s.slice(0,s.indexOf('var Cn='))+';globalThis.qa={RallyWorld,RallyWorldWeather,RallyWorldExtreme,Sn,RallyStage};})();',ctx);const q=ctx.qa;return {...q,ctx,w:q.RallyWorld.get(),sha:crypto.createHash('sha256').update(s).digest('hex')};}
const a=boot(process.argv[2],false),b=boot(process.argv[3],true),off=boot(process.argv[3],false);
const plain=x=>JSON.parse(JSON.stringify(x)),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
let samples=0,clear=0,offCount=0,schedule=0,haboob=0,wind=0;const errors=[];
const times=[0,45,120,450,480,510,525,555,650,720,750,789,790,850,1000,1035,1080,1150,1230,1290,1370,1409,1410,1600,2200,4000,7600,10799];
const positions=a.w.regions.map(r=>[r.x,r.z]);positions.push([565.834,1995.662],[773.535,-777.95],[-7257,5188],[-7850,5371],[-8453,5577],[-9992,6027],[1187,-322.56],[1024,-399]);
for(const t of times)for(const [x,z] of positions){const p={x,z,world:a.w},q={x,z,world:b.w},r={x,z,world:off.w},A=plain(a.RallyWorldWeather.sample(t,p)),B=plain(b.RallyWorldWeather.sample(t,q)),C=plain(off.RallyWorldWeather.sample(t,r));samples++;
 if(!eq(A,C))errors.push({type:'preview-off weather changed',t,x,z});else offCount++;
 const ea=A.extreme,eb=B.extreme;
 for(const n of ['x','z','base','height','radius','strength','local'])if(ea.tornado[n]!==eb.tornado[n])errors.push({type:'tornado schedule changed',t,x,z,n,old:ea.tornado[n],new:eb.tornado[n]});else schedule++;
 for(const n of ['front','nx','nz','strength','local','base','height','wind'])if(!eq(ea.sandstorm[n],eb.sandstorm[n]))errors.push({type:'haboob schedule/physical wind changed',t,x,z,n,old:ea.sandstorm[n],new:eb.sandstorm[n]});else haboob++;
 if(!ea.active){const trim=v=>{delete v.extreme;return v};if(!eq(trim(A),trim(B))||!eq(ea.wind,eb.wind))errors.push({type:'clear weather changed',t,x,z});else clear++;}
 if(ea.tornado.local===0&&!eq(ea.wind,eb.wind))errors.push({type:'wind changed outside vortex',t,x,z});else wind++;
}
const out={baseline:a.sha,candidate:b.sha,samples,previewOffExact:offCount,clearExact:clear,scheduleChecks:schedule,haboobChecks:haboob,windChecks:wind,errors};console.log(JSON.stringify(out,null,2));if(errors.length)process.exitCode=1;
