'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const {context,entry}=require(process.cwd()+'/tools/test_stage_entry.cjs');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const which=process.argv[2],mode=process.argv[3];
const opts={mobile:false,search:mode==='world'?'?qa=1&mode=world&x=0&z=0&start=1&graphics=high':mode==='legacy'?'?qa=1&stage=fafe&start=1&procTrees=0&graphics=low':'?qa=1&stage=portugal-ss02&start=1&graphics=high'};
(async()=>{
 const s=context(mode==='legacy'?'fafe':'portugal-ss02',{},true,mode==='world'?{x:0,z:0}:null,opts);
 const until=Date.now()+180000;
 while(!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'))&&Date.now()<until)await new Promise(r=>setTimeout(r,20));
 assert(s.c.stageTest,s.log.filter(x=>x.startsWith('ERROR')).join(';'));
 assert.equal(s.c.stageTest.run.c.stage.id,mode==='world'?'open-world':mode==='legacy'?'fafe':'portugal-ss02');
 const paths=[...new Set(s.log.filter(x=>x.startsWith('assets/')))].sort();
 const missing=paths.filter(p=>!fs.existsSync('dist/'+p));
 console.log(JSON.stringify({entry,mode,paths:paths.map(p=>[p,fs.existsSync('dist/'+p)?hash(fs.readFileSync('dist/'+p)):null]),missing,offline:s.c.rallyOfflineVisitV85,draws:s.draws.n,stage:s.c.stageTest.run.c.stage.id}));
 process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});
