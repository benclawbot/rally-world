'use strict';
const assert=require('node:assert/strict'),{context}=require('../test_stage_entry.cjs');
const ready=async s=>{for(let i=0;i<1600&&!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'));i++)await new Promise(r=>setTimeout(r,10));assert(s.c.stageTest,s.log.join('\n'))};
(async()=>{
 for(const slug of ['', 'fafe']){
  const s=context(slug,{},false);await ready(s);
  const {node,c,pad}=s, el=id=>node('#'+id), click=id=>el(id).click(), nav=id=>assert.equal(el(id).getAttribute('data-pad-focus'),'true',id);
  assert(c.stageTest.run.demo);assert(el('home-settings').hidden);
  assert(!el('drive').hidden&&!el('stage-open').hidden);
  // Exercise the real menu handlers and the controller's ordered fallback.
  if(!slug){assert(!el('menu-music-enable').hidden);click('menu-music-enable');await Promise.resolve();}
  s.connect();c.stageTest.controls();
  const press=i=>{pad.buttons[i].value=1;c.stageTest.controls();pad.buttons[i].value=0;c.stageTest.controls()};
  nav('drive');press(15);nav('stage-open');press(15);nav('garage-open');press(15);nav('home-settings-toggle');press(0);
  assert(!el('home-settings').hidden);assert.equal(el('home-settings-toggle').getAttribute('aria-expanded'),'true');
  press(15);nav('graphics-main');press(0);assert(!el('graphics-panel').hidden);press(1);assert(el('graphics-panel').hidden);
  // Return to home without a gameplay action.
  c.stageTest.controls();press(1);assert(el('home-settings').hidden);assert.equal(el('home-settings-toggle').getAttribute('aria-expanded'),'false');
  click('home-settings-toggle');const old=c.stageTest.data.auto;click('mode');assert.notEqual(c.stageTest.data.auto,old);click('mode');assert.equal(c.stageTest.data.auto,old);click('home-settings-toggle');
  click('stage-open');assert(!el('stage-tour').hidden);
  const countries=el('rally-list').querySelectorAll('button'),practice=countries.find(b=>b.dataset.rally==='original-practice');
  assert.equal(countries.length,10,'nine country rallies and Practice');assert(practice);
  let fullCount=0;for(const country of countries.filter(b=>b!==practice)){country.click();const entries=el('stage-list').querySelectorAll('button');assert(entries.length>0);assert.equal(country.getAttribute('aria-pressed'),'true');fullCount+=entries.length;}
  assert.equal(fullCount,80,'complete country route catalogue');practice.click();assert.equal(el('stage-list').querySelectorAll('button').length,8,'original Practice stages');assert.equal(s.nav,'','browsing countries never launches a stage');
  click('stage-back');assert(el('stage-tour').hidden&&c.stageTest.run.demo);
  click('garage-open');assert(el('garage').open);click('close-car');assert(!el('garage').open);
  assert(c.stageTest.run.demo);assert.equal(s.nav,'');
  assert(!s.log.some(s=>s.startsWith('ERROR')),s.log.join('\n'));
  console.log('PASS home mode navigation, hidden settings, A/B disclosure, graphics, gear, country and Practice chooser, garage',slug||'fir-pass');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
