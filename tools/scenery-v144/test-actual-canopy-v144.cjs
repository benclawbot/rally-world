'use strict';
const {context}=require('./entry-fixture-v144.cjs'),verifyOffline=require('./offline.cjs'),A=require('node:assert/strict');
const id='finland-ss02',side='assets/full-wrc-v143-canopy/finland-ss02.json.gz',manifest='assets/full-wrc-v143-canopy/manifest.json',opts={mobile:false,useWorkers:true};
async function run(label,additional={},expect=true,stage=id){
 const sys=context(stage,{},true,null,{...opts,...additional});let t=Date.now();
 try{
  while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<180000)await new Promise(r=>setTimeout(r,20));
  A(sys.c.stageTest,label+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const c=sys.c.stageTest.run.c,st=c.fullWrcStats,visit=sys.c.rallyOfflineVisitV85;
  A.equal(c.stage.id,stage);A(sys.draws.n>0);A(sys.log.includes('WORKER:full-wrc-stage-worker-v144.js'));A(visit);
  const actual=!!st.canopyStatsV143;A.equal(actual,expect,label+' mapped selection');A.equal(sys.log.includes(manifest),stage===id,label+' scoped manifest');A.equal(sys.log.includes(side),stage===id,label+' scoped sidecar');
  if(expect){A(st.canopyStatsV143.matchedExistingRoots===2165);A(st.canopyRenderV143?.changed>2000,'actual GPU instance copy applied');for(const p of [manifest,side,'full-wrc-stage-worker-v144.js'])A(visit.urls.some(x=>new URL(x).pathname.endsWith(p)),label+' offline descriptor missing '+p);}
  else A.equal(st.canopyRenderV143,undefined,'fallback render');
  if(stage===id)A.equal(c.roadside.shapes.length,27533,'actual physical colliders unchanged');
  const info={label,stage,draws:sys.draws.n,actual,matched:st.canopyStatsV143?.matchedExistingRoots,scale:st.canopyRenderV143,colliders:c.roadside.shapes.length,bootMS:Date.now()-t,urls:visit.urls.length};console.log(JSON.stringify(info));return {visit,info};
 }finally{await sys.terminateWorkers();}
}
(async()=>{const a=await run('valid');const cached=await verifyOffline(a.visit,id);const b=await run('offline',{fetcher:cached.fetcher});A.equal(a.info.matched,b.info.matched);A.equal(JSON.stringify(a.info.scale),JSON.stringify(b.info.scale));await run('missing',{fail:f=>f===side},false);await run('corrupt',{corrupt:f=>f===side},false);await run('unrelated',{},false,'finland-ss03');console.log('PASS actual hashed entry and real Node worker, render-only scale, valid/offline exact, missing/corrupt fallback, unrelated isolation, CacheStorage SW '+cached.checks+' checks')})().catch(e=>{console.error(e);process.exitCode=1});
