'use strict';
const {context}=require('./entry-fixture-v147.cjs'),verifyOffline=require('./offline.cjs'),A=require('node:assert/strict');
const id='finland-ss02',manifest='assets/full-wrc-v147-ftw/manifest.json',side='assets/full-wrc-v147-ftw/finland-ss02.json.gz',opts={mobile:false,useWorkers:true};
async function run(label,additional={},expect=true,stage=id){
 const sys=context(stage,{},true,null,{...opts,...additional});let t=Date.now();
 try{
  while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<180000)await new Promise(r=>setTimeout(r,20));
  A(sys.c.stageTest,label+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const c=sys.c.stageTest.run.c,st=c.fullWrcStats,visit=sys.c.rallyOfflineVisitV85;A.equal(c.stage.id,stage);A(sys.draws.n>0);A(sys.log.includes('WORKER:full-wrc-stage-worker-v146.js'));A(visit);
  const reg=st.ftwStatsV147,actual=!!reg;A.equal(actual,expect,label+' source selection');A.equal(sys.log.includes(manifest),stage===id,label+' scoped manifest');A.equal(sys.log.includes(side),stage===id,label+' scoped sidecar');
  if(stage===id){A.equal(c.roadside.shapes.length,27533,'original physical parity');A.equal(st.canopyRenderV143?.changed,2135,'prior canopy exact');}
  if(expect){A.equal(reg.changedVertices,14931);A.equal(reg.sourceRasterCells,33624);A.equal(reg.sourceParcelCount,41);A(reg.onlyColorChannel);for(const p of [manifest,side,'full-wrc-stage-worker-v146.js'])A(visit.urls.some(x=>new URL(x).pathname.endsWith(p)),label+' cache source '+p);}
  else if(stage==='finland-ss15')A.equal(st.roadsideKitV143.osmRegionalV145?.buildings,7,'existing V146 source unaffected');
  const info={label,stage,draws:sys.draws.n,actual,fieldVertices:reg?.changedVertices,sourceCells:reg?.sourceRasterCells,priorCanopy:st.canopyRenderV143?.changed,colliders:c.roadside.shapes.length,bootMS:Date.now()-t,urls:visit.urls.length};console.log(JSON.stringify(info));return {visit,info};
 }finally{await sys.terminateWorkers();}
}
(async()=>{const a=await run('valid');const cached=await verifyOffline(a.visit,id);const b=await run('offline',{fetcher:cached.fetcher});A.equal(a.info.fieldVertices,b.info.fieldVertices);await run('missing',{fail:f=>f===side},false);await run('corrupt',{corrupt:f=>f===side},false);await run('unrelated',{},false,'finland-ss15');console.log('PASS actual hashed entry/real Node stage worker, integrity, valid/offline exact, missing/corrupt fallback, prior canopy and V146 source preserved, unrelated stage scoped out, SW '+cached.checks+' checks')})().catch(e=>{console.error(e);process.exitCode=1});
