/* WORLD_BOOT_V64 */
 const worldBoot=RallyWorld.enabled(),spec=RallyStage.sedan,bar=Ui('#load i'),track=V('load'),message=V('message'),detail=V('boot-detail'),status=V('boot-percent'),cancel=V('boot-cancel'),outer=V('boot');
 const names={works:'Subaru Impreza 22B STi',i20:'Hyundai i20 WRC',a3:'Audi A3 Sportback',gr:'Toyota GR Yaris Rally1',bmw:'BMW M4 F82',ferrari:'LaFerrari concept'};
 const labels={assets:'Reading and decoding race assets',engine:'Preparing the graphics engine',near:'Preparing the starting area',lakes:'Preparing waterways',shaders:'Preparing vehicle surfaces and reflections',cameras:'Warming the cockpit and mirrors',frame:'Drawing the first frame',ready:'Ready'};
 const trace=s=>{if(location.search.includes('qa=1'))globalThis.performance?.mark?.('rally-v96:'+s)};
 const yieldPaint=()=>new Promise(r=>{let done=false;const finish=()=>{if(done)return;done=true;r()};const timer=setTimeout(finish,32);if(typeof requestAnimationFrame==='function')requestAnimationFrame(()=>{clearTimeout(timer);setTimeout(finish,0)});});
 let labelWas='',filesMiB=0,files=0,fullDetail='',lastValue=-1;const update=(value,phase,line)=>{
  if(rallyBootFailedV89)return;const percent=value===100?100:Math.floor(value);
  if(percent!==lastValue){lastValue=percent;bar.style.width=percent+'%';track.setAttribute('aria-valuenow',percent);status.textContent=percent+'%';}
  if(phase!==labelWas){labelWas=phase;message.textContent=labels[phase]||phase;}
  fullDetail=line;detail.textContent=line+(phase==='assets'&&files?' · '+filesMiB.toFixed(1)+' MiB reported across '+files+' finished requests':'');
 };
 const job=rallyLoadJobV96=RallyLoadingV96.make({world:worldBoot,model:names[spec.id]||'Vehicle',expected:rallyCarPackBytesV96[spec.file]||0,variant:!!cockpitVariants[spec.id]&&!globalThis.BUNDLE,paint:!!spec.paint,emit:update,trace});
 const card=V('boot-metrics');card.hidden=false;cancel.hidden=false;outer.setAttribute('aria-busy','true');V('boot-actions').hidden=true;
 job.onClose(()=>{if(job.state==='ready')return;fe.clear();Wt=[];Cn=[];stopRoad();if(T){Se=true;ee.update(T,true);ee.pace?.reset?.();}menuMusic?.sync(false);});
 const cancelBoot=(quiet=false)=>{if(!job.stop(true))return;rallyBootV85.cancel();Et?.abandonV95?.();cancel.hidden=true;outer.setAttribute('aria-busy','false');if(quiet)return;message.textContent='Loading cancelled';detail.textContent='Your saved times were not changed.';rallyBootV85.errorUI(new Error('cancelled'));V('boot-retry').focus?.();};
 cancel.onclick=()=>cancelBoot();const leaving=e=>cancelBoot(!e?.persisted);globalThis.addEventListener?.('pagehide',leaving,{once:true});job.onClose(()=>{globalThis.removeEventListener?.('pagehide',leaving);});
 // Resource Timing reports completed encoded bodies, including readable cache hits.
 // It is distinct from wire bytes; no cloned or tee'd request just to monitor UI.
 if(typeof PerformanceObserver==='function'){try{const start=performance.now(),p=new PerformanceObserver(entries=>{if(!job.active||labelWas!=='assets')return;for(const e of entries.getEntries()){if(e.startTime<start||!(e.encodedBodySize>0)||!rallyBootV85.url(e.name))continue;filesMiB+=e.encodedBodySize/1048576;files++;}if(files)detail.textContent=fullDetail+' · '+filesMiB.toFixed(1)+' MiB reported across '+files+' finished requests';});p.observe({type:'resource',buffered:true});job.onClose(()=>p.disconnect());}catch{}}
 const whenVisible=()=>{if(!document.hidden)return null;return new Promise((ok,no)=>{const change=()=>{if(!document.hidden){document.removeEventListener('visibilitychange',change);ok();}};document.addEventListener('visibilitychange',change);job.onClose(()=>{document.removeEventListener('visibilitychange',change);if(!job.active)no(Error('Loading interrupted.'));});change();});};
 const ensure=()=>{job.check();if(rallyContextV95.active||Et?.contextLostV95?.())throw Error('Graphics interrupted during startup.');};
 job.stage('assets','');let r=await Vs((fraction,done,total)=>job.decoded(done,total),null,job);ensure();
 job.stage('engine',worldBoot?'Creating the Open World renderer and controls.':'Creating the stage renderer and controls.');await yieldPaint();ensure();
 RallyDamagePrototype.setMode(loadDamagePreference());T=new Sn(r['course.json']);Et=Hs(V('road'),r);Hl();stageUI();garageUI();WorldMenu.install();Ce();
 job.work('engine',1);await yieldPaint();ensure();
 if(worldBoot&&Et.prewarmWorld){
  T.chaseSettings=cameraTunings.chase;T.interiorSettings=cameraTunings;
  const bootFrame=T.frame(innerWidth/innerHeight,ze);job.stage('near','Building roads and nearby scenery for your starting position.');await yieldPaint();ensure();let lakes=false;
  await Et.prewarmWorld(bootFrame,(done,total,actual)=>{ensure();const n=actual?.done??Math.floor(done),m=actual?.total??total;job.work('near',done/Math.max(1,total),actual?.kind==='decor'?'Nearby scenery · '+n+' / '+m+' cells':'Terrain and roads · '+n+' / '+m+' tiles');},(done,total)=>{ensure();if(!lakes){lakes=true;job.stage('lakes','Preparing lake geometry.');}job.work('lakes',done/Math.max(1,total),done+' / '+total+' lake meshes ready');},total=>{ensure();lakes=true;job.stage('lakes',total?'Preparing '+total+' shoreline and water meshes.':'No lake preparation is required for this graphics setting.');});
  ensure();job.work('near',1);job.work('lakes',1); // Returning means done; compact graphics legitimately has no baked lake warmup.
 }
 job.stage('shaders','Priming intact and damaged vehicle materials.');await yieldPaint();ensure();Et.prewarmDamage(T.frame(innerWidth/innerHeight,'chase'),true);job.work('shaders',1);
 job.stage('cameras','Preparing dashboard, mirrors and the selected camera.');await yieldPaint();ensure();Et.prewarmCameraV85(T.frame(innerWidth/innerHeight,true),T.frame(innerWidth/innerHeight,ze),T.frame(innerWidth/innerHeight,false),true);job.work('cameras',1);
 job.stage('frame','Waiting for a complete frame at your selected start.');await yieldPaint();ensure();
 if(document.hidden){await whenVisible();ensure();}
 const enteredDirectV96=directStageStart;
 if(enteredDirectV96){directStageStart=false;bt();} // Choose the correct first pose; keep its URL intact for Cancel/Retry or GPU loss.
 if(T.c.world)RegionalTrialsUI.deepLink();
 let submitted=false;for(let i=0;i<120&&!submitted;i++){if(document.hidden)await whenVisible();ensure();const f=T.frame(innerWidth/innerHeight,ze);f.replayReset=true;submitted=Et.paint(f)!==false;if(!submitted)await yieldPaint();}
 ensure();if(!submitted)throw Error('The renderer did not produce a complete starting frame. Retry the load.');trace('frame-submitted');
 // Wait for this exact frame on the GPU, not an earlier warm-up frame. Never
 // spin or read pixels. A hidden tab pauses; a cancelled frame wait unsubscribes.
 const nextVisibleTick=async()=>{
  if(document.hidden){await whenVisible();ensure();return false;}
  return new Promise((ok,no)=>{let id=null,ended=false,off=()=>{},timer=false;
   const clear=()=>{off();document.removeEventListener('visibilitychange',hidden);if(id!==null){if(timer)clearTimeout(id);else globalThis.cancelAnimationFrame?.(id);}};
   const done=(visible)=>{if(ended)return;ended=true;clear();ok(visible);};
   const abort=()=>{if(ended)return;ended=true;clear();no(Error('Starting frame interrupted.'));};
   const hidden=()=>{if(document.hidden)done(false);};
   off=job.onClose(abort);document.addEventListener('visibilitychange',hidden);
   if(document.hidden){done(false);return;}
   if(typeof requestAnimationFrame==='function')id=requestAnimationFrame(()=>done(!document.hidden));else{timer=true;id=setTimeout(()=>done(!document.hidden),16);}
  });
 };
 const verified=await RallyLoadingV96.confirmFrame({fence:Et.startupFenceV96?.(),next:nextVisibleTick,check:ensure});trace(verified?'gpu-frame-ready':'visible-frame-fallback');trace('first-frame');
 job.ready(submitted,()=>{rallyBootV85.commit(RallyStage.sedan.id);rallyContextV95.bootComplete();se('boot',false);outer.setAttribute('aria-busy','false');card.hidden=cancel.hidden=true;if(enteredDirectV96){try{const u=new URL(location.href);u.searchParams.delete('start');history.replaceState(history.state,'',u.href);}catch{}}});
 // bt() prepared the pose, not the sound. Unlock it once (normal user input
 // retries if browser autoplay is blocked), only after READY has really committed.
 if(enteredDirectV96&&!T.demo&&!T.done&&!Se)ee.wake();
