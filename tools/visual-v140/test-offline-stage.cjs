'use strict';
const {context}=require('../test_stage_entry.cjs'),assert=require('node:assert/strict');
(async()=>{
 const id='portugal-ss02',s=context(id,{},true,null,{mobile:false});
 const until=Date.now()+150000;
 while(!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'))&&Date.now()<until)await new Promise(r=>setTimeout(r,20));
 assert(s.c.stageTest,s.log.filter(x=>x.startsWith('ERROR')).join(';'));
 assert(s.c.stageTest.run.c.stage.id===id);
 const d=s.c.rallyOfflineVisitV85;assert(d&&d.stage===id);
 for(const path of ['assets/full-wrc-v140/manifest.json','assets/full-wrc-v140/'+id+'.json.gz','full-wrc-stage-worker-v140.js'])assert(d.urls.some(x=>new URL(x).pathname.endsWith(path)),path+' missing from service-worker bundle');
 console.log('PASS actual selected full stage real sidecar manifest and payload tracked in offline descriptor');
 await require('../fullscreen-v117/offline.cjs')(d,id);
 process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});
