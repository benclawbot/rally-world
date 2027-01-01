'use strict';
const assert=require('node:assert/strict'),{context}=require('../audit-v119/entry-fixture.cjs');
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
  click('stage-open');assert(!el('stage-tour').hidden);assert.equal(el('stage-list').querySelectorAll('button').length,8);click('stage-back');assert(el('stage-tour').hidden&&c.stageTest.run.demo);
  click('garage-open');assert(el('garage').open);click('close-car');assert(!el('garage').open);
  assert(c.stageTest.run.demo);assert.equal(s.nav,'');
  assert(!s.log.some(s=>s.startsWith('ERROR')),s.log.join('\n'));
  console.log('PASS home mode navigation, hidden settings, A/B disclosure, graphics, gear, 8-stage chooser, garage',slug||'fir-pass');
 }
})().catch(e=>{console.error(e);process.exitCode=1});
