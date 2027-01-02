'use strict';const {context,entry}=require('./entry-fixture.cjs'),fs=require('fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const type=process.argv[2]||'success',world=type==='world',opts={mobile:false,useWorkers:world,coverage:type==='success'||world,codecExtension:type==='unsupported'?undefined:'WEBGL_compressed_texture_etc',online:type!=='offline',scriptFailure:type==='scriptfail',moduleFailure:type==='scriptfail',driverError:type==='driverfail',corrupt:type==='corrupt'?f=>f.startsWith('assets/gpu-v143/')&&(f.endsWith('.ktx2')||f.endsWith('.meshopt.gz')):null};
const spawn={x:-4039,z:-773};
const flags=type==='defaults'?'':'&gpuCodec=1'+(opts.coverage?'&coverageMips=1':'');
opts.search='?qa=1'+(world?'&start=1&mode=world&x='+spawn.x+'&z='+spawn.z+'&worldRange=2100&worldResident=2100':'&stage=fir-pass')+flags;
const actual=fs.readFileSync('dist/'+entry);assert.equal(entry,'rally-'+crypto.createHash('sha256').update(actual).digest('hex').slice(0,16)+'.js');
const barkSHA=crypto.createHash('sha256').update(fs.readFileSync('dist/assets/bark-c8bed663ed7c398c.webp')).digest('hex');
(async()=>{
 const sys=context(world?'':'fir-pass',{},world,world?spawn:null,opts);const start=Date.now();
 try{
  let last=start;while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<(world?300000:100000)){await new Promise(r=>setTimeout(r,25));if(Date.now()-last>10000){console.error('BOOT',type,sys.node('#boot-percent').textContent,Date.now()-start);last=Date.now();}}
  assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join(';'));
  const trace=sys.codecTrace,c=sys.c,codec=c.rallyGPUCodecPilotV143,texture=c.rallyGPUTexturePilotV143;
  assert(codec&&texture&&sys.draws.n>0);assert.equal(c.stageTest.game.error(),0);
  assert.equal(sys.node('#sound').getAttribute('aria-pressed'),'true');
  // Actual options UI opened through game handler, current opt-in state checked.
  sys.node('#graphics-main').click();assert.equal(sys.node('#graphics-panel').hidden,false);
  assert.equal(sys.node('#gpu-v143-gpuCodec').checked,type!=='defaults');
  assert.equal(sys.node('#gpu-v143-coverageMips').checked,!!opts.coverage);
  assert.equal(sys.node('#graphics-apply').textContent,'Done');sys.node('#graphics-cancel').click();assert.equal(sys.node('#graphics-panel').hidden,true);
  // User's fullscreen/sound preferences preserved; only trusted pointer gesture allows fullscreen.
  const fullBefore=sys.full.requests;sys.gesture('pointerup');await Promise.resolve();assert.equal(sys.node('#sound').getAttribute('aria-pressed'),'true');
  if(type==='defaults'){
   // Real preview current-stage activation invokes its ordinary fullscreen and audio path.
   c.stageTest.action('KeyW');await Promise.resolve();assert.equal(c.stageTest.run.demo,false,'ordinary throttle starts the selected stage');assert.equal(sys.full.requests,1,'default start should request fullscreen on activated stage');assert(sys.doc.fullscreenElement);
   assert.equal(sys.node('#sound').getAttribute('aria-pressed'),'true');
   sys.node('#pause').click();sys.node('#graphics-pause').click();if(sys.node('#graphics-panel').hidden)sys.node('#graphics-main').click();
   assert.equal(sys.node('#graphics-panel').hidden,false);
   const gpu=sys.node('#gpu-v143-gpuCodec'),mip=sys.node('#gpu-v143-coverageMips');gpu.checked=true;gpu.onchange();mip.checked=true;mip.onchange();assert.notEqual(sys.node('#graphics-apply').textContent,'Done');sys.node('#graphics-cancel').click();
   assert.equal(sys.store.get('firPass.gpuCodecPilotV143'),undefined);sys.node('#graphics-main').click();assert.equal(gpu.checked,false);
   gpu.checked=true;gpu.onchange();mip.checked=true;mip.onchange();sys.node('#graphics-apply').click();
   const nav=new URL(sys.nav);assert.equal(nav.searchParams.get('gpuCodec'),'1');assert.equal(nav.searchParams.get('coverageMips'),'1');assert.equal(sys.store.get('firPass.gpuCodecPilotV143'),'1');assert.equal(sys.store.get('firPass.coverageMipsPilotV143'),'1');
  }
  const pilotFetch=sys.log.filter(f=>f.startsWith('assets/gpu-v143/'));
  if(type==='success'||world){assert.equal(codec.texture.length,1,JSON.stringify(codec));assert.equal(trace.compressed.length,11);assert.equal(trace.compressed.reduce((n,x)=>n+x.bytes,0),699064);assert.equal(trace.rgba.some(r=>r.sha===barkSHA),false);assert(texture.mips.length>=2);assert(trace.mips.length>10);}
  else {assert.equal(codec.texture.length,0);assert(trace.rgba.some(r=>r.sha===barkSHA),'original exact bark not used');}
  if(['defaults','offline'].includes(type)){assert.equal(pilotFetch.length,0);assert.equal(trace.script.length,0);assert.equal(trace.imports.length,0);assert.equal(trace.compressed.length,0);}
  if(type==='unsupported'){assert(codec.fallback.some(x=>x.reason==='No supported compressed texture format'));assert.equal(trace.compressed.length,0)}
  if(type==='corrupt'){assert(codec.fallback.some(x=>x.reason==='codec integrity'));assert.equal(trace.compressed.length,0)}
  if(type==='scriptfail'){assert(codec.fallback.some(x=>x.reason==='Basis script unavailable'));assert.equal(trace.compressed.length,0)}
  if(type==='driverfail'){assert(codec.fallback.some(x=>x.reason==='compressed upload rejected'));assert.equal(trace.compressed.length,1)}
  if(world){assert.equal(codec.mesh.length,5,JSON.stringify(codec));const originalPaths=codec.mesh.map(r=>'assets/'+r.file);assert(originalPaths.every(p=>c.rallyOfflineVisitV85.urls.some(u=>new URL(u).pathname==='/'+p)));assert(!c.rallyOfflineVisitV85.urls.some(u=>new URL(u).pathname.includes('gpu-v143/')));assert.equal(c.stageTest.game.stats.world.bootScheduleV97.fromWorkers,c.stageTest.game.stats.world.bootScheduleV97.requested);assert.equal(c.WorldGeography.reliefPackV141().sha256,'12410904a2a374f983877880564e36b804a23bfc0f63d3aedc37d2adb5386235');}
  console.log(JSON.stringify({type,entry,ms:Date.now()-start,draws:sys.draws.n,graphics:c.stageTest.game.stats.graphics,codec,texture:{mips:texture.mips.map(x=>({name:x.name,w:x.w,h:x.h,levels:x.rows.length,meanError:x.rows.filter(y=>Math.min(y.w,y.h)>=32).reduce((n,y)=>n+Math.abs(y.actual-y.target),0)})),fallbacks:texture.fallbacks},gl:trace,soundOn:true,fullscreenRequestsBefore:fullBefore,fullscreenRequestsAfter:sys.full.requests,menuTrackPlaying:!sys.track.paused,pilotFetch,offlineOriginal:world?c.rallyOfflineVisitV85.urls.filter(u=>u.includes('world-traffic')):null,worker:world?c.stageTest.game.stats.world.bootScheduleV97:null}));
 }finally{await sys.terminateWorkers();}
})().catch(e=>{console.error(e);process.exitCode=1});
