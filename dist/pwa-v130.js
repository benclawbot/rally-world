/* Optional installation + verified per-drive offline availability. */
(()=>{
 'use strict';
 if(globalThis.rallyShellOwnerV117)return;
 const host=globalThis.rallyFrameHostV117;
 let offer=null;
 const button=()=>document.getElementById('install-app');
 const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
 function reflect(){const b=button();if(b)b.hidden=standalone()||!offer}
 if(!host)addEventListener('beforeinstallprompt',e=>{if(standalone())return;e.preventDefault();offer=e;reflect()});
 if(!host)addEventListener('appinstalled',()=>{offer=null;reflect()});
 addEventListener('DOMContentLoaded',()=>{
  if(host){host.installSubscribe(available=>{const b=button();if(b)b.hidden=!available});button()?.addEventListener('click',()=>host.promptInstall());}
  else {reflect();button()?.addEventListener('click',async()=>{if(!offer)return;const d=offer;offer=null;reflect();try{await d.prompt();await d.userChoice}catch{}});}
  if(!window.isSecureContext||!navigator.serviceWorker)return;
  const entry=[...document.scripts].map(s=>s.getAttribute('src')).find(s=>/^rally-[a-f0-9]{16}\.js$/.test(s||''));if(!entry)return;
  const sw=navigator.serviceWorker,boot=document.getElementById('boot'),indicator=document.getElementById('offline-drive');
  let sent=null,sentTo=null;
  function visit(){const ctl=sw.controller,d=globalThis.rallyOfflineVisitV85;
   if(!d||!ctl||new URL(ctl.scriptURL).searchParams.get('entry')!==entry||!boot?.hidden||sent===d&&sentTo===ctl)return;
   sent=d;sentTo=ctl;if(indicator){indicator.hidden=false;indicator.textContent='Checking this drive for offline play…'}ctl.postMessage({type:'rally-offline-publish',entry,visit:d})}
  sw.addEventListener('controllerchange',visit);addEventListener('rally-offline-visit',visit);
  sw.addEventListener('message',ev=>{if(ev.source!==sw.controller||ev.data?.entry!==entry||ev.data.type!=='rally-offline-result'||!indicator||!sent||ev.data.key!==[sent.mode,sent.stage,sent.car,sent.graphics,sent.foliage].join('.'))return;indicator.hidden=false;indicator.textContent=ev.data.ready?'This drive is saved for offline play (audio needs internet).':'This drive is online only.'});
  if(boot)new MutationObserver(visit).observe(boot,{attributes:true,attributeFilter:['hidden']});
  sw.register('sw-v130.js?entry='+encodeURIComponent(entry),{scope:'./',updateViaCache:'none'}).then(()=>sw.ready).then(visit).catch(()=>{});
 });
})();
