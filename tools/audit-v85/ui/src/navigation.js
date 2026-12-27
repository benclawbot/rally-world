/* V85: a graphics change is a renderer restart, not a new storm drive. One-shot
   tab-scoped token; opening a shared storm link still starts its canonical preview. */
const rallyResumeV85=(()=>{
 const store='rallyWorld.graphicsResume.v85';
 function save(u,c){
  try{if(u.searchParams.has('event'))return;const p=c.pose,e=c.weatherElapsed??c.weather?.elapsed;if(![p?.x,p?.y,p?.heading,e].every(Number.isFinite))return;
   const nonce=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
   const kind=u.searchParams.get('storm')||'',event=u.searchParams.get('event')||'';
   const d={nonce,kind,event,car:u.searchParams.get('car'),graphics:u.searchParams.get('graphics'),x:p.x,z:p.y,heading:p.heading,elapsed:e};
   sessionStorage.setItem(store,JSON.stringify(d));u.searchParams.set('resumeDrive',nonce);
  }catch{}
 }
 function read(){try{const u=new URL(location.href),q=u.searchParams,token=q.get('resumeDrive');if(!token||q.get('mode')!=='world')return null;
  const d=JSON.parse(sessionStorage.getItem(store)||'null');if(!d||d.nonce!==token||d.kind!==(q.get('storm')||'')||d.event!==(q.get('event')||'')||d.car!==q.get('car')||d.graphics!==q.get('graphics')||![d.x,d.z,d.heading,d.elapsed].every(Number.isFinite)||d.elapsed<0)return null;
  q.delete('resumeDrive');history.replaceState(history.state,'',u.href);sessionStorage.removeItem(store);return d;
 }catch{return null}}
 return {save,checkpoint:typeof location!=='undefined'?read():null};
})();
