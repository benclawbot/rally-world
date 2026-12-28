/* ENG01: WebGL resources have a different lifetime from an ongoing drive.
   On interruption keep the authoritative CPU sim, traffic, weather, event and
   replay tape in this document. Never serialize a PB or tick through downtime. */
const rallyContextV95=(()=>{
 let phase="idle",epoch=0,losses=0,kind=null,resumeInfo=null,pendingRenderer=null,dialog,armed=false,navHeld=false,installed=false,booted=false,rebuildQueue=Promise.resolve();
 let status,proceed,restart,retry,reload,lastDetail="";
 function note(s){lastDetail=s;if(status)status.textContent=s}
 function setPhase(p){phase=p;if(dialog)dialog.dataset.phase=p}
 function panel(){
  if(dialog)return;
  dialog=document.createElement("dialog");dialog.id="rw95-recovery";dialog.setAttribute("aria-labelledby","rw95-title");dialog.setAttribute("aria-describedby","rw95-note");
  dialog.style.cssText="max-width:min(31rem,92vw);box-sizing:border-box;padding:1.55rem;color:#eff4ed;background:#112128;border:1px solid #75919a;border-top:4px solid #ffc854;border-radius:8px;box-shadow:0 12px 70px #000b;text-align:left";
  dialog.innerHTML='<small style="letter-spacing:.13em">RALLY WORLD / GRAPHICS</small><h2 id="rw95-title" tabindex="-1" style="margin:.5rem 0">Drive paused</h2><p id="rw95-note" role="status" aria-live="polite"></p><div style="display:flex;flex-wrap:wrap;gap:.45rem"><button id="rw95-resume" type="button" hidden>Continue</button><button id="rw95-restart" type="button" hidden>Restart ranked run</button><button id="rw95-retry" type="button" hidden>Retry graphics</button><button id="rw95-reload" type="button" hidden>Leave drive and reload</button></div>';
  document.body.appendChild(dialog);status=dialog.querySelector("#rw95-note");
  [proceed,restart,retry,reload]=Array.from(dialog.querySelectorAll("button"));
  proceed.onclick=()=>accept(false);restart.onclick=()=>accept(true);retry.onclick=()=>{if(phase==="failed")schedule()};reload.onclick=()=>location.reload();
  dialog.addEventListener("cancel",e=>e.preventDefault());
  // Native Tab/Enter/Space activate only controls in the modal; the game's
  // window-level hotkeys must not start a car or a replay behind it.
  dialog.addEventListener("keydown",e=>e.stopPropagation());dialog.addEventListener("keyup",e=>e.stopPropagation());
 }
 function show(s){
  panel();if(!dialog.open){dialog.showModal();dialog.querySelector("h2").focus()}
  setPhase(phase);note(s);proceed.hidden=phase!=="ready";restart.hidden=phase!=="ready"||!(kind==="stage"||kind==="trial"||kind==="greenvale");
  retry.hidden=phase!=="failed"||!booted;reload.hidden=phase!=="failed";if(phase==="ready")proceed.focus();if(phase==="failed")(retry.hidden?reload:retry).focus();
 }
 function getKind(){return !booted||!T?"boot":rallyReplay?"replay":RegionalTrialsUI.active()?"trial":T.done||RegionalTrialsUI.resultOpen()?"result":T.demo?"preview":!T.c.world?"stage":Greenvale.active&&!Greenvale.state.finished?"greenvale":"world"}
 function safeStop(){
  fe.clear();Wt=[];Cn=[];stopRoad();RallyPerfV64.resetPresented();RallyFPSIndicator.hide();
  if(rallyReplay)replayPause(true);else if(T){Se=true;ee.update(T,true);ee.pace?.reset?.();Ce();}
  menuMusic.sync(false);
 }
 function lost(e){
  e.preventDefault();++losses;const token=++epoch;
  if(!resumeInfo){kind=getKind();resumeInfo={paused:!!Se&&!RegionalTrialsUI.loading(),playing:!!rallyReplay?.playing};}
  setPhase("lost");armed=navHeld=false;
  if(booted&&T){
   if(kind==="stage")T.contextPracticeV95=true;
   if(kind==="trial")RegionalTrialsUI.graphicsInterrupted();
   if(kind==="greenvale")Greenvale.graphicsInterrupted();
   safeStop();
  }
  pendingRenderer?.abandonV95?.();if(Et!==pendingRenderer)Et?.abandonV95?.();pendingRenderer=null;
  show(kind==="boot"?"Graphics were interrupted before a drive started. Waiting for the browser…":"Waiting for the graphics device. Your drive is frozen in this tab.");
  // Some devices do not emit restoration. Offer an explicit, clearly destructive
  // fallback without silently discarding the drive or preventing late restoration.
  setTimeout(()=>{if(epoch===token&&phase==="lost"){reload.hidden=false;note("The graphics device has not returned yet. Keep waiting to preserve your drive, or leave it and reload.");}},15000);
 }
 function closeDecoded(a){if(!a)return;for(const v of Object.values(a))if(typeof ImageBitmap!=="undefined"&&v instanceof ImageBitmap)v.close();a.worldTraffic?.atlas?.close?.();}
 function frame(){return rallyReplay?rallyReplay.frame(innerWidth/innerHeight,cameraTunings.chase,cameraTunings):T.frame(innerWidth/innerHeight,ze)}
 function schedule(){
  if(!["lost","failed"].includes(phase))return;
  if(kind==="boot"||!booted){setPhase("failed");show("Graphics returned before the initial load finished. Reload to start; no drive was in progress.");return}
  const token=++epoch;setPhase("rebuilding");show("Rebuilding the graphics for this drive…");
  const alive=()=>token===epoch&&phase==="rebuilding";
  // Rapid losses serialize decoding and GPU allocation. Superseded tasks cannot
  // present a frame or dismiss a newer interruption.
  rebuildQueue=rebuildQueue.catch(()=>{}).then(async()=>{
   if(!alive())return;let assets,renderer,owned=false;
   try{
    const gl=V("road").getContext("webgl2");if(!gl||gl.isContextLost())throw Error("Graphics device is still unavailable");
    assets=await Vs((v,n,m)=>{if(alive())note("Restoring vehicle, materials and scenery · "+n+" / "+m);},T.c);
    if(!alive()){closeDecoded(assets);return;}
    // Fresh packed WRC geometry receives its own preprocessing as at boot. Its
    // course is for rendering only; T.c, its barriers and all physical state stay.
    renderer=Hs(V("road"),assets);owned=true;pendingRenderer=renderer;assets=null;
    const f=frame();
    if(renderer.prewarmWorld){
     note("Restoring nearby roads and scenery…");
     await renderer.prewarmWorld(f,(n,m)=>{if(alive())note("Restoring nearby roads · "+Math.floor(n)+" / "+m)},(n,m)=>{if(alive())note("Restoring lakes · "+n+" / "+m)});
    }
    if(!alive())return;
    if(rallyReplay)rallyReplay.visualReset=true;
    const first=frame();first.replayReset=true;
    // A real frame from the new context is required. Never report recovered on
    // a GL event alone or leave a stale framebuffer visible.
    let drawn=false;for(let i=0;i<16&&!drawn;i++){
     if(!alive())return;drawn=renderer.paint(first)!==false;
     if(!drawn)await new Promise(r=>setTimeout(r,16));
    }
    if(!alive())return;
    if(!drawn||gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw Error("The new renderer could not present a clean frame");
    Et=renderer;pendingRenderer=null;owned=false;Xt=true;
    setPhase("ready");proceed.textContent=kind==="stage"||kind==="trial"||kind==="greenvale"?"Continue in practice":kind==="replay"?"Continue replay":kind==="result"?"Return to results":kind==="preview"?"Return to menu":resumeInfo.paused?"Return to pause menu":"Resume drive";
    restart.textContent=kind==="stage"?"Restart ranked stage":"Restart ranked event";
    show(kind==="stage"||kind==="trial"||kind==="greenvale"?"Graphics restored. Your position is preserved. Continue without a personal best, or start a fresh ranked attempt.":kind==="replay"?"Graphics restored. Your recorded run and replay position are intact.":"Graphics restored. Your position and settings are intact.");
   }catch(err){
    if(alive()){setPhase("failed");show("Your drive is still held in memory. "+(err?.message||"Graphics restoration failed")+". Retry graphics, or leave this drive.");}
   }finally{
    if(assets)closeDecoded(assets);
    if(owned&&renderer)renderer.abandonV95?.();
    if(pendingRenderer===renderer)pendingRenderer=null;
   }
  });
 }
 function accept(fresh){
  if(phase!=="ready")return;const k=kind,info=resumeInfo;
  setPhase("idle");resumeInfo=null;kind=null;dialog.close();fe.clear();Tt=performance.now();Xt=true;
  // Do not turn a held gamepad A into an upshift after accepting.
  try{const pad=Array.from(navigator.getGamepads?.()||[]).find(p=>p?.connected);Wt=pad?pad.buttons.map(b=>b.value>.52):[]}catch{Wt=[]}
  if(fresh){if(k==="trial"){RegionalTrialsUI.restart();return}bt(false);return}
  if(k==="replay"){replayPause(!info.playing);return}
  Se=info.paused;if(!Se&&!T.done&&!T.demo)ee.wake();ee.update(T,Se||T.done||T.demo);Ce();
 }
 function pad(){
  if(!dialog?.open)return;
  let p;try{p=Array.from(navigator.getGamepads?.()||[]).find(b=>b?.connected)}catch{return}if(!p)return;
  const yes=!!p.buttons[0]?.pressed,dir=p.buttons[14]?.pressed||p.buttons[12]?.pressed?-1:p.buttons[15]?.pressed||p.buttons[13]?.pressed?1:0;
  if(!yes&&!dir){armed=true;navHeld=false;return}if(!armed)return;
  const bs=[proceed,restart,retry,reload].filter(b=>!b.hidden);if(dir&&!navHeld&&bs.length){const i=bs.indexOf(document.activeElement);bs[(i+dir+bs.length)%bs.length].focus()}
  navHeld=!!dir;if(yes){armed=false;if(bs.includes(document.activeElement))document.activeElement.click()}
 }
 function install(canvas){if(installed)return;installed=true;canvas.addEventListener("webglcontextlost",lost);canvas.addEventListener("webglcontextrestored",schedule)}
 return {install,bootComplete(){booted=true},pad,get active(){return phase!=="idle"},get state(){return {phase,kind,epoch,losses,detail:lastDetail}}};
})();
/* END ENG01 */
