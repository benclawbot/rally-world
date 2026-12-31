const {context,catalog}=require('../test_stage_entry.cjs'),assert=require('node:assert/strict');
async function ready(sys){let start=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<30000)await new Promise(r=>setTimeout(r,20));assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));return sys.c.stageTest;}
(async()=>{
 const verified=[];
 for(const slug of ['',...catalog.map(d=>d.id)]){
  let sys=context(slug,{'firPass.car':'supra'},true,null,{mobile:false}),stage=await ready(sys);
  assert.equal(sys.node('#cars').children.length,4);assert(!sys.log.some(x=>x.includes('supra/dekztrax34')));
  assert.equal(stage.run.c.stage?.id||'',slug);let g=stage.run;g.reset(false);for(let i=0;i<300;i++)g.tick(1/120,{gas:1,auto:true});assert(g.vel>1);assert(Number.isFinite(g.vel));assert(sys.draws.n>0);verified.push({stage:slug||'fir-pass',speed:g.vel*3.6,drawCalls:sys.draws.n});
 }
 console.log(JSON.stringify({verified,passed:true},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
