'use strict';const {context,entry}=require('./entry-fixture.cjs'),assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
(async()=>{
 const sys=context('fir-pass',{},false,null,{mobile:false,search:'?qa=1&stage=fir-pass'});const t=Date.now();
 try{
  while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<90000)await new Promise(r=>setTimeout(r,25));
  assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'));assert.equal(sys.c.stageTest.game.error(),0);
  assert.equal(entry,'rally-'+crypto.createHash('sha256').update(fs.readFileSync('dist/'+entry)).digest('hex').slice(0,16)+'.js');
  const node=sys.node,c=sys.c,pad=sys.pad,press=i=>{pad.buttons[i].value=1;pad.buttons[i].pressed=true;c.stageTest.controls();pad.buttons[i].value=0;pad.buttons[i].pressed=false;c.stageTest.controls();};
  sys.node('#graphics-main').click();sys.connect();c.stageTest.controls();
  const items=['graphics-auto','graphics-low','graphics-medium','graphics-high','graphics-ultra','benchmark-start','benchmark-download','visual124-summary','visual124-ao','visual124-temporal','visual124-sharp','visual124-ssr','visual124-grain','visual124-csm','visual124-clouds','visual124-lens','visual124-dof','visual124-weatherGrade','visual124-horizon','visual124-atmosphere','gpu-v143-gpuCodec','gpu-v143-coverageMips','graphics-apply','graphics-cancel'];
  const focus=()=>items.find(id=>node('#'+id).getAttribute('data-pad-focus')==='true'),expect=id=>assert.equal(focus(),id,'unexpected actual gamepad focus');
  const seen=[];expect('graphics-auto');seen.push(focus());
  const top=items.slice(1,8).filter(id=>!node('#'+id).hidden);
  for(const id of top){press(13);expect(id);seen.push(focus());}expect('visual124-summary');press(0);assert.equal(node('#visual124-options').open,true);
  for(const id of items.slice(8,21)){press(13);expect(id);seen.push(focus());}
  expect('gpu-v143-gpuCodec');press(0);assert.equal(node('#gpu-v143-gpuCodec').checked,true);
  press(12);expect('visual124-atmosphere');press(0);assert.equal(node('#visual124-atmosphere').checked,true);assert.equal(JSON.parse(sys.store.get('rally.visual124')).atmosphere,true);
  press(12);expect('visual124-horizon');press(0);assert.equal(node('#visual124-horizon').checked,true);assert.equal(JSON.parse(sys.store.get('rally.visual124')).horizon,true);press(13);expect('visual124-atmosphere');press(13);expect('gpu-v143-gpuCodec');press(13);expect('gpu-v143-coverageMips');seen.push(focus());press(0);assert.equal(node('#gpu-v143-coverageMips').checked,true);
  press(12);expect('gpu-v143-gpuCodec');press(13);expect('gpu-v143-coverageMips');press(13);expect('graphics-apply');seen.push(focus());press(13);expect('graphics-cancel');seen.push(focus());
  // B cancels pilot pending choices without overwriting already-persisted existing atmosphere controls.
  press(1);assert.equal(node('#graphics-panel').hidden,true);assert.equal(sys.store.get('firPass.gpuCodecPilotV143'),undefined);assert.equal(sys.store.get('firPass.coverageMipsPilotV143'),undefined);assert.equal(JSON.parse(sys.store.get('rally.visual124')).atmosphere,true);
  // Reopen and navigate to the same controls; A applies through actual existing graphics handler.
  node('#graphics-main').click();c.stageTest.controls();
  for(let n=0;n<30&&focus()!=='gpu-v143-gpuCodec';n++)press(13);expect('gpu-v143-gpuCodec');assert.equal(node('#gpu-v143-gpuCodec').checked,false);press(0);press(13);expect('gpu-v143-coverageMips');assert.equal(node('#gpu-v143-coverageMips').checked,false);press(0);press(13);expect('graphics-apply');press(0);
  const nav=new URL(sys.nav);assert.equal(nav.searchParams.get('gpuCodec'),'1');assert.equal(nav.searchParams.get('coverageMips'),'1');assert.equal(sys.store.get('firPass.gpuCodecPilotV143'),'1');assert.equal(sys.store.get('firPass.coverageMipsPilotV143'),'1');assert.equal(JSON.parse(sys.store.get('rally.visual124')).atmosphere,true);assert.equal(node('#sound').getAttribute('aria-pressed'),'true');
  console.log(JSON.stringify({entry,gamepad:'actual stageTest.controls() gamepad mapping, mock DOM native summary/checkbox behavior',focusOrder:seen,atmosphereReachable:true,gpuCodecReachable:true,coverageReachable:true,bCancelPersistsOriginalAtmosphere:true,aApplyReload:true,otherSettingOrderPreserved:true,url:nav.search,draws:sys.draws.n,soundOn:true}));
 }finally{await sys.terminateWorkers();}
})().catch(e=>{console.error(e);process.exitCode=1});
