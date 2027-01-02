'use strict';
const {context}=require('./entry-fixture-v144.cjs'),verifyOffline=require('./offline.cjs'),A=require('node:assert/strict');
const id='germany-ss17',side='assets/full-wrc-v143-osm/germany-ss17.json.gz',manifest='assets/full-wrc-v143-osm/manifest.json',opts={mobile:false,useWorkers:true};
async function run(label,additional={},expect=true,stage=id){
 const sys=context(stage,{},true,null,{...opts,...additional});let t=Date.now();
 try{
  while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<180000)await new Promise(r=>setTimeout(r,20));
  A(sys.c.stageTest,label+': '+sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const c=sys.c.stageTest.run.c,st=c.fullWrcStats,visit=sys.c.rallyOfflineVisitV85;
  A.equal(c.stage.id,stage);A(sys.draws.n>0);A(sys.log.includes('WORKER:full-wrc-stage-worker-v144.js'));A(visit);
  A(st.roadsideKitV143.eventKitV144?.pockets>0,'actual event pockets missing');if(stage===id){A(st.roadsideKitV143.serviceKitV144?.canopies===2,'service timing tents missing');}else A(!st.roadsideKitV143.serviceKitV144,'unrelated service guard');
  const actual=!!st.agricultureV138.mappedVineyardV143;A.equal(actual,expect,label+' mapped selection');
  A.equal(sys.log.includes(manifest),stage===id,label+' scoped manifest');
  A.equal(sys.log.includes(side),stage===id,label+' scoped sidecar');
  if(expect){A(st.agricultureV138.mappedPlantCount===2736);for(const p of [manifest,side,'full-wrc-stage-worker-v144.js'])A(visit.urls.some(x=>new URL(x).pathname.endsWith(p)),label+' offline descriptor missing '+p);}
  const info={label,stage,draws:sys.draws.n,actual,vinePlots:st.agricultureV138.vinePlots,vines:st.agricultureV138.vines,posts:st.roadsideKitV143.posts,eventPockets:st.roadsideKitV143.eventKitV144.pockets,serviceCanopies:st.roadsideKitV143.serviceKitV144?.canopies||0,colliders:c.roadside.shapes.length,bootMS:Date.now()-t,urls:visit.urls.length};
  console.log(JSON.stringify(info));
  // Actual source stage worker ran and draw initialized; return real descriptor.
  return {visit,info};
 }finally{await sys.terminateWorkers();}
}
(async()=>{
 const a=await run('valid');const cached=await verifyOffline(a.visit,id);
 const b=await run('offline',{fetcher:cached.fetcher});
 A.equal(a.info.vines,b.info.vines);A.equal(a.info.posts,b.info.posts);
 await run('missing',{fail:f=>f===side},false);
 await run('corrupt',{corrupt:f=>f===side},false);
 // Unrelated stage never requests OSM data.
 const other=await run('unrelated',{},false,'germany-ss02');
 console.log('PASS actual hashed entry + real Node stage worker, checked integrity, missing/corrupt graceful fallback, unrelated route isolation, CacheStorage SW offline '+cached.checks+' checks');
})().catch(e=>{console.error(e);process.exitCode=1});
