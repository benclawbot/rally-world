const fs=require('fs'),vm=require('vm'),{performance}=require('perf_hooks');
const src=fs.readFileSync(process.argv[2],'utf8');const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,'base64').toString('binary'),location:{search:'?qa=1&mode=world&x=-11246&z=-2602'},matchMedia:()=>({matches:false}),addEventListener(){}};vm.createContext(ctx);vm.runInContext(src.slice(0,src.indexOf('var Cn='))+';globalThis.qa={RallyWorld,RallyWorldWeather,WorldRender};})();',ctx);
const w=ctx.qa.RallyWorld.createCourse().world,M=ctx.qa.RallyWorldWeather, T=ctx.RallyWorldTraffic;
let candidates=[];
for(const e of w.edges){
 if(e.length<300||!['snow','ice','gravel','dirt'].includes(e.surface))continue;
 for(let s=120;s<e.length-150;s+=150){
  const p=T.locate(e,s,1);
  if(Math.abs(p.pitch)>.09)continue;
  const goal=e.surface==='snow'||e.surface==='ice'?'snow':'wet-gravel';
  let best;
  for(let t=0;t<3600;t+=90){const q=M.sample(t,{x:p.x,z:p.z,world:w});
   const score=goal==='snow'?q.snowCover*q.daylight*(1-.72*q.fog):q.wetness*q.daylight*(1-q.snowCover)*(1-.74*q.fog);
   if(!best||score>best.score)best={score,t,weather:q};
  }
  candidates.push({goal,x:p.x,z:p.z,heading:p.heading,road:e.id,surface:e.surface,...best});
 }
}
for(let goal of ['snow','wet-gravel']){let c=candidates.filter(p=>p.goal===goal).sort((a,b)=>b.score-a.score);console.log(JSON.stringify(c.slice(0,2)))}
