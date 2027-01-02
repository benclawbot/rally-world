'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{context}=require('../test_stage_entry.cjs');
const manifest=JSON.parse(fs.readFileSync('dist/assets/full-wrc-v132/manifest.json'));
const groups=new Map();for(const s of manifest.stages){if(!groups.has(s.rallyId))groups.set(s.rallyId,[]);groups.get(s.rallyId).push(s.id)}
const calls=[],host={navigate:(u,k)=>{calls.push({u:new URL(u),k});return true},replaceURL:u=>{calls.push({u:new URL(u),k:'mirror'});return true},request:()=>Promise.resolve(true),toggle:()=>Promise.resolve(true)};
(async()=>{
 const s=context('fafe',{},false,null,{fullscreenHost:host,mobile:false});const end=Date.now()+60000;while(!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'))&&Date.now()<end)await new Promise(r=>setTimeout(r,10));assert(s.c.stageTest,s.log.filter(x=>x.startsWith('ERROR')).join(';'));
 let count=0;
 for(const [group,ids] of groups)for(const id of ids){
  s.node('#stage-open').click();
  const buttons=s.node('#rally-list').querySelectorAll('button'),btn=buttons.find(x=>x.dataset.rally===group);assert(btn,'missing '+group);btn.click();
  const items=s.node('#stage-list').querySelectorAll('button');assert.equal(items.length,ids.length);
  const item=items.find(x=>x.dataset.id===id);assert(item,id);
  s.node('#stage-list').onclick({target:item,detail:1});assert.equal(item.getAttribute('aria-pressed'),'true');
  s.node('#rally-drive').click();const nav=calls.at(-1);assert(nav.u.searchParams.get('stage')===id&&nav.u.searchParams.get('start')==='1',id+' launch');
  s.node('#stage-back').click();count++;
 }
 assert.equal(count,80);assert.equal(groups.size,9);assert.equal(s.full.requests,0);assert.equal(s.full.exits,0);
 console.log('PASS',count,'actual WRC country-stage select + Drive navigation contracts; no independent fullscreen exits');
})().catch(e=>{console.error(e);process.exitCode=1})
