/* V85: track the exact files requested by the loader, even before the SW controls
   first navigation. Never patch window.fetch or cache media, ads or external URLs. */
const rallyBootV85=(()=>{
 let capture=null,shared=null;
 const base=()=>new URL('./',typeof document!=='undefined'&&document.baseURI||location.href);
 function url(input){try{const b=base(),u=new URL(typeof input==='string'?input:input?.url||String(input),b);if(u.origin!==b.origin||!u.pathname.startsWith(b.pathname))return null;
  const p=u.pathname.slice(b.pathname.length);return /^assets\/[\w./-]+\.(?:gz|json|webp|png|jpe?g)$/i.test(p)||/^world-geometry-worker-[\da-f]+\.js$/.test(p)?u.href:null;}catch{return null}}
 function seen(input){if(capture){const u=url(input);if(u)capture.add(u)}}
 function begin(){capture=new Set()}
 function commit(id,isSwap=false){
  if(!capture)return;
  try{
   const selected=RallyStage.describeVehicle(id),known=new Set();
   for(const d of Object.values(RallyStage.fleet)){for(const f of [d.file,d.paint])if(f){known.add('assets/'+f);const low=lowTextureEntryV69(f);if(low)known.add('assets/'+low.file)}}
   function vehicle(u){const p=new URL(u).pathname.slice(base().pathname.length);return known.has(p)||/\/cabin-variant-|\/vehicle-wreck\//.test(p)}
   let files=Array.from(capture);capture=null;
   if(!isSwap){shared=files.filter(u=>!vehicle(u))}
   if(isSwap&&!shared)return;
   const map=url('assets/world/map-terrain-61.webp');if(map)shared=Array.from(new Set([...shared,map]));
   if(RallyWorld.enabled()){const worker=url(rallyGeometryWorkerFileV85);if(worker)shared=Array.from(new Set([...shared,worker]))}
   const urls=Array.from(new Set([...shared,...files.filter(vehicle)]));
   const q=new URL(location.href).searchParams;
   globalThis.rallyOfflineVisitV85={v:85,mode:RallyWorld.enabled()?'world':'stage',stage:RallyWorld.enabled()?'open-world':RallyStage.active().id,car:selected.id,graphics:GraphicsSettings.requested(),foliage:q.get('procTrees')==='0'?'legacy':'proc',urls};
   if(typeof dispatchEvent==='function'&&typeof Event==='function')dispatchEvent(new Event('rally-offline-visit'));
  }catch{capture=null}
 }
 // On failed hot swap the previously published descriptor remains valid.
 function cancel(){capture=null}
 function gl(canvas){const x=canvas.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance',depth:false,stencil:false});if(!x){const e=Error('WebGL 2 is unavailable. Enable graphics acceleration in your browser settings, then restart the browser.');e.code='WEBGL2_UNAVAILABLE';throw e}return x}
 function errorUI(e){const a=V('boot-actions');if(!a)return;a.hidden=false;V('boot-retry').onclick=()=>location.reload();V('boot-home').onclick=()=>{const u=new URL('./',location.href);location.assign(u.href)};V('boot-help').textContent=e?.code==='WEBGL2_UNAVAILABLE'?'If acceleration is already on, try an up-to-date Chrome, Edge or Firefox.':'Your settings and saved times have not been erased.'}
 function proc(e){const err=e instanceof Error?e:Error(String(e));err.rallyAssetKind='proc-vegetation';return err}
 return {seen,begin,commit,cancel,gl,errorUI,proc}
})();
function fetch(input,...options){rallyBootV85.seen(input);return globalThis.fetch(input,...options)}
