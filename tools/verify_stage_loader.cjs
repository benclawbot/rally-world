/* Evergreen V85: execute the current index entry and the exact deployed loader on
   every stage. Historic string extraction hid dependencies such as lowTextureEntry. */
'use strict';
const {context,catalog,entry}=require('./test_stage_entry.cjs'),assert=require('node:assert/strict');
(async()=>{for(const row of [{id:'fir-pass'},...catalog]){const id=row.id,src=context(id==='fir-pass'?'':id,{},true);
 const t=Date.now();while(!src.c.stageTest&&!src.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<150000)await new Promise(r=>setTimeout(r,12));
 assert.ok(src.c.stageTest,src.log.find(s=>s.startsWith('ERROR'))||id+': startup timed out');const pack=src.log.filter(f=>f.startsWith('assets/stage-tour/'));
 assert.equal(pack.length,id==='fir-pass'?0:1);if(pack.length)assert.equal(pack[0],'assets/stage-tour/'+row.pack);
 assert.equal(src.log.filter(f=>/^assets\/cockpit-[a-f0-9]+\.bin\.gz$/.test(f)).length,1);assert.equal(src.log.includes('assets/earth.raw.gz'),id==='fir-pass');assert(!src.c.stageTest.run.demo);assert.equal(src.c.rallyOfflineVisitV85.stage,id);
 console.log(id,'ready:',src.log.filter(f=>f.startsWith('assets/')).length,'requests; verified stage package/cockpit/entry',entry);
}})().catch(e=>{console.error(e);process.exitCode=1})
