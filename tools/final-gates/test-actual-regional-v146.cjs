'use strict';
const {context}=require('./entry-fixture-v147.cjs'),verifyOffline=require('./offline.cjs'),A=require('node:assert/strict');
const id='corsica-ss13',manifest='assets/full-wrc-v146-osm/manifest.json',priorManifest='assets/full-wrc-v145-osm/manifest.json',sideFor=id=>'assets/full-wrc-v146-osm/'+id+'.json.gz',opts={mobile:false,useWorkers:true};
const expected={'corsica-ss13':[10,43644],'estonia-ss03':[6,16930],'finland-ss15':[7,15162],'portugal-ss16':[0,8216]};
async function run(label,additional={},expect=true,stage=id){
 const sys=context(stage,{},true,null,{...opts,...additional});let t=Date.now();
 try{
  while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<180000)await new Promise(r=>setTimeout(r,20));
  A(sys.c.stageTest,label+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const c=sys.c.stageTest.run.c,st=c.fullWrcStats,visit=sys.c.rallyOfflineVisitV85;
  A.equal(c.stage.id,stage);A(sys.draws.n>0);A(sys.log.includes('WORKER:full-wrc-stage-worker-v146.js'));A(visit);
  const reg=st.roadsideKitV143.osmRegionalV145,actual=!!reg,prior=stage==='monte-carlo-ss10';A.equal(actual,expect,label+' mapped selection');
  const scoped=Object.hasOwn(expected,stage);A.equal(sys.log.includes(manifest),scoped,label+' scoped new manifest');A.equal(sys.log.includes(sideFor(stage)),scoped,label+' scoped sidecar');A.equal(sys.log.includes(priorManifest),prior,label+' original V145 manifest isolation');
  if(scoped)A.equal(c.roadside.shapes.length,expected[stage][1],label+' physical parity');
  if(expect&&scoped){A.equal(reg.buildings,expected[stage][0],'mapped building count');A(reg.fitVertexChecks>0||reg.wallM>0);for(const p of [manifest,sideFor(stage),'full-wrc-stage-worker-v146.js'])A(visit.urls.some(x=>new URL(x).pathname.endsWith(p)),label+' offline descriptor missing '+p);}
  if(prior){A.equal(reg.buildings,30);A.equal(c.roadside.shapes.length,21738);}
  const info={label,stage,draws:sys.draws.n,actual,buildings:reg?.buildings,sourceLineWays:reg?.sourceLineWays,wallM:reg?.wallM,fenceM:reg?.fenceM,wireM:reg?.wireM,fitVertexChecks:reg?.fitVertexChecks,colliders:c.roadside.shapes.length,bootMS:Date.now()-t,urls:visit.urls.length};console.log(JSON.stringify(info));return {visit,info};
 }finally{await sys.terminateWorkers();}
}
(async()=>{const a=await run('valid');const cached=await verifyOffline(a.visit,id);const b=await run('offline',{fetcher:cached.fetcher});A.equal(a.info.buildings,b.info.buildings);A.equal(a.info.fitVertexChecks,b.info.fitVertexChecks);await run('missing',{fail:f=>f===sideFor(id)},false);await run('corrupt',{corrupt:f=>f===sideFor(id)},false);for(const stage of ['estonia-ss03','finland-ss15','portugal-ss16'])await run('valid-other',{},true,stage);await run('prior-V145',{},true,'monte-carlo-ss10');await run('rejected',{},false,'finland-ss21');await run('unrelated',{},false,'sweden-ss09');console.log('PASS actual combined V146 hashed entry and V146 Node stage worker, online/offline geographic SHA integrity, missing/corrupt fallback, pre-V146 source preserved, rejected and unrelated scope isolation, CacheStorage SW '+cached.checks+' checks')})().catch(e=>{console.error(e);process.exitCode=1});
