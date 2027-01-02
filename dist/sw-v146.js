/* Rally World V85: cache a verified drive, not individual "visited" guesses.
   Generation-scoped assets; no unrelated tour stages, arbitrary audio, or third-party content. */
'use strict';
const base=new URL(self.registration.scope),entry=new URL(self.location.href).searchParams.get('entry');
if(!/^rally-[a-f0-9]{16}\.js$/.test(entry||''))throw Error('Missing release identity');
const absolute=p=>new URL(p,base).href,ns='fir-pass-rally-pwa-',prefix=ns+'v2:'+entry+':';
const CORE=prefix+'shell',DATA=prefix+'assets',META=prefix+'metadata',TEMP=prefix+'pending',indexKey=absolute('__fir_private/bundles');
const htmlKey=absolute('index.html'),limit=80*1024*1024,maxEntries=144,perFile=32*1024*1024;
const staticFiles=['manifest.webmanifest','pwa-v146.js','fullscreen-shell-v132.js','icons/icon-192.png','icons/icon-512.png','icons/maskable-192.png','icons/maskable-512.png','icons/apple-touch.png','icons/favicon.png','favicon.ico'];
const entryOf=h=>h.match(/<script src="(rally-[a-f0-9]{16}\.js)"/)?.[1];
const ok=r=>!!r&&r.ok&&r.status===200&&!r.redirected;
const network=u=>fetch(u,{cache:'no-store'});
function path(url){try{const u=new URL(url);return u.origin===base.origin&&u.pathname.startsWith(base.pathname)?u.pathname.slice(base.pathname.length):null}catch{return null}}
function allowed(u){const p=path(u);return p!==null&&(/^assets\/(?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+\.(?:bin\.gz|raw\.gz|json\.gz|json|webp|png|jpg|jpeg)$/i.test(p)||(p==='full-wrc-stage-worker-v132.js'||p==='full-wrc-stage-worker-v135.js'||p==='full-wrc-stage-worker-v136.js'||p==='full-wrc-stage-worker-v137.js'||p==='full-wrc-stage-worker-v138.js'||p==='full-wrc-stage-worker-v139.js'||p==='full-wrc-stage-worker-v140.js'||p==='full-wrc-stage-worker-v141.js'||p==='full-wrc-stage-worker-v142.js'||p==='full-wrc-stage-worker-v143.js'||p==='full-wrc-stage-worker-v144.js'||p==='full-wrc-stage-worker-v145.js'||p==='full-wrc-stage-worker-v146.js')||/^world-geometry-worker-[a-f0-9]{16}\.js$/.test(p)||/^assets\/pace-notes-v1\/pace-voice-[a-f0-9]{16}\.ogg$/.test(p))&&(!new URL(u).search||/^\?b=\d+$/.test(new URL(u).search))}
const full=r=>ok(r)&&!r.headers.get('content-range')&&!/text\/html/i.test(r.headers.get('content-type')||'');
let writes=Promise.resolve(),counter=0;
function serial(fn){const p=writes.then(fn);writes=p.catch(()=>{});return p}
const clientKey=id=>absolute('__fir_private/client/'+encodeURIComponent(id));
async function bind(id){if(!id)return;const m=await caches.open(META);if(await m.match(clientKey(id)))return;await m.put(clientKey(id),new Response(entry));const a=(await m.keys()).filter(k=>k.url.includes('/client/'));while(a.length>128)await m.delete(a.shift())}
async function bound(id){return !!id&&!!await(await caches.open(META)).match(clientKey(id))}
async function loadIndex(){try{return JSON.parse(await (await(await caches.open(META)).match(indexKey)).text())}catch{return {}}}
async function saveIndex(i){await(await caches.open(META)).put(indexKey,new Response(JSON.stringify(i)))}
async function rows(c){const entries=new Map();for(const k of await c.keys()){const r=await c.match(k),size=Number(r?.headers.get('x-fir-bytes'));if(size>0)entries.set(k.url,size)}return entries}
const total=a=>[...a.values()].reduce((n,v)=>n+v,0);
async function normalized(response){if(!full(response))return null;if(Number(response.headers.get('content-length'))>perFile)return null;const b=await response.arrayBuffer(),n=b.byteLength;if(!n||n>perFile)return null;
 const h=new Headers(response.headers);h.delete('content-encoding');h.delete('content-length');h.set('x-fir-bytes',String(n));return [n,new Response(b,{status:200,headers:h})]}
self.addEventListener('install',ev=>ev.waitUntil((async()=>{const [page,js]=await Promise.all([network(htmlKey),network(absolute(entry))]);if(!ok(page)||entryOf(await page.clone().text())!==entry||!full(js))throw Error('Release changed during install');
 const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',await js.clone().arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('');if('rally-'+digest.slice(0,16)+'.js'!==entry)throw Error('Release integrity check failed');
 const c=await caches.open(CORE);await c.put(htmlKey,page);await c.put(absolute(entry),js);await Promise.all(staticFiles.map(async p=>{const r=await network(absolute(p));if(!full(r))throw Error('Missing application asset: '+p);await c.put(absolute(p),r)}))})()));
self.addEventListener('activate',ev=>ev.waitUntil((async()=>{for(const n of await caches.keys())if(n.startsWith(ns)&&(!n.startsWith(prefix)||n===TEMP))await caches.delete(n);await self.clients.claim()})()));
const driveId=d=>[d.mode,d.stage,d.car,d.graphics,d.foliage].join('.');
function descriptor(d){
 const stages=["fir-pass", "ouninpohja", "fafe", "monte-lerno", "turini-entrevaux", "vargasen", "panzerplatte", "sweet-lamb", "monte-carlo-ss01", "monte-carlo-ss02", "monte-carlo-ss03", "monte-carlo-ss04", "monte-carlo-ss05", "monte-carlo-ss09", "monte-carlo-ss10", "monte-carlo-ss13", "monte-carlo-ss14", "finland-ss02", "finland-ss03", "finland-ss04", "finland-ss05", "finland-ss06", "finland-ss12", "finland-ss13", "finland-ss14", "finland-ss15", "finland-ss20", "finland-ss21", "sweden-ss02", "sweden-ss03", "sweden-ss04", "sweden-ss08", "sweden-ss09", "sweden-ss10", "sweden-ss11", "sweden-ss17", "portugal-ss01", "portugal-ss02", "portugal-ss03", "portugal-ss08", "portugal-ss09", "portugal-ss10", "portugal-ss16", "portugal-ss17", "portugal-ss18", "spain-ss01", "spain-ss02", "spain-ss03", "spain-ss07", "spain-ss08", "spain-ss09", "spain-ss14", "spain-ss15", "corsica-ss01", "corsica-ss02", "corsica-ss03", "corsica-ss07", "corsica-ss08", "corsica-ss09", "corsica-ss13", "corsica-ss14", "germany-ss01", "germany-ss02", "germany-ss03", "germany-ss08", "germany-ss09", "germany-ss12", "germany-ss13", "germany-ss16", "germany-ss17", "wales-ss02", "wales-ss03", "wales-ss04", "wales-ss05", "wales-ss11", "wales-ss12", "wales-ss13", "wales-ss18", "wales-ss19", "wales-ss20", "estonia-ss02", "estonia-ss03", "estonia-ss04", "estonia-ss05", "estonia-ss06", "estonia-ss12", "estonia-ss13", "estonia-ss14"];
 if(d?.v!==85||!(d.mode==='world'&&d.stage==='open-world'||d.mode==='stage'&&stages.includes(d.stage))||!['works','a3','gr','i20','bmw','ferrari','supra'].includes(d.car)||d.car==='supra'&&d.mode!=='world'||!['auto','low','balanced','medium','high','ultra'].includes(d.graphics)||!['proc','legacy'].includes(d.foliage)||!Array.isArray(d.urls)||d.urls.length>maxEntries)return null;
 if(d.urls.some(u=>typeof u!=='string'||!allowed(u)))return null;
 const urls=[...new Set(d.urls)],p=urls.map(path);
 if(!p.some(x=>/^assets\/cockpit-.*\.bin\.gz$/.test(x))||!p.some(x=>x.endsWith('.webp')))return null;
 if(d.mode==='world'?!p.some(x=>/^world-geometry-worker-/.test(x)):d.stage==='fir-pass'?!p.includes('assets/course.json'):!(p.some(x=>x.startsWith('assets/stage-tour/'))||(p.includes('assets/full-wrc-v132/'+d.stage+'.json.gz')&&(p.includes('full-wrc-stage-worker-v132.js')||p.includes('full-wrc-stage-worker-v135.js')||p.includes('full-wrc-stage-worker-v136.js')||p.includes('full-wrc-stage-worker-v137.js')||p.includes('full-wrc-stage-worker-v138.js')||p.includes('full-wrc-stage-worker-v139.js')||p.includes('full-wrc-stage-worker-v140.js')||p.includes('full-wrc-stage-worker-v141.js')||p.includes('full-wrc-stage-worker-v142.js')||p.includes('full-wrc-stage-worker-v143.js')||p.includes('full-wrc-stage-worker-v144.js')||p.includes('full-wrc-stage-worker-v145.js')||p.includes('full-wrc-stage-worker-v146.js')))))return null;
 return {mode:d.mode,stage:d.stage,car:d.car,graphics:d.graphics,foliage:d.foliage,urls,stamp:Date.now()}
}
async function stageAndPublish(d){
 const c=await caches.open(DATA),stage=await caches.open(TEMP),existing=await rows(c),expected=new Map(),added=[],i=await loadIndex();const key=driveId(d);let committed=false;
 try{
  // Copy only missing bodies into a temporary namespace; old ready bundles
  // stay playable if download/quota/integrity fails. Real bytes, never estimates.
  for(const url of d.urls){if(existing.has(url)){expected.set(url,existing.get(url));continue}
   const norm=await normalized(await fetch(url));if(!norm)throw Error('missing or oversized asset');expected.set(url,norm[0]);
   if(total(expected)>limit)throw Error('bundle exceeds offline budget');await stage.put(url,norm[1]);}
  if(total(expected)>limit)throw Error('bundle exceeds offline budget');
  for(const [url,size] of expected){if(existing.has(url))continue;const r=await stage.match(url);if(!r)throw Error('staging interrupted');await c.put(url,r);added.push(url);existing.set(url,size)}
  // Re-read all selected keys at publish time, including those cached before
  // this drive. A write or eviction can never silently mean "complete".
  for(const u of d.urls)if(!await c.match(u))throw Error('incomplete candidate');
  const keep=new Map(expected),out={[key]:d};
  for(const b of Object.values(i).filter(b=>driveId(b)!==key).sort((a,b)=>b.stamp-a.stamp)){const union=new Map(keep);let all=true;for(const u of b.urls){if(!existing.has(u)){all=false;break}union.set(u,existing.get(u))}
   if(all&&union.size<=maxEntries&&total(union)<=limit){out[driveId(b)]=b;for(const [u,v] of union)keep.set(u,v)}}
  // Spare capacity may retain recently visited temporary assets, but cannot
  // evict a file referenced by a drive we advertise.
  let used=total(keep);for(const [u,n] of [...existing].reverse())if(!keep.has(u)&&used+n<=limit&&keep.size<maxEntries){keep.set(u,n);used+=n}
  await saveIndex(out);committed=true;
  for(const u of existing.keys())if(!keep.has(u))await c.delete(u);
  return true;
 }catch(e){if(!committed)for(const u of added)await c.delete(u);return false}
 finally{await caches.delete(TEMP)}
}
async function verifiedBundles(){const idx=await loadIndex(),c=await caches.open(DATA),live={};const present=new Set((await c.keys()).map(k=>k.url));for(const [key,b] of Object.entries(idx))if(b.urls.every(u=>present.has(u)))live[key]=b;
 if(Object.keys(live).length!==Object.keys(idx).length)await saveIndex(live);return Object.values(live).sort((a,b)=>b.stamp-a.stamp)}
function destination(b,from){const url=new URL(from);if(b.mode==='world'){url.searchParams.set('mode','world');url.searchParams.delete('stage')}else{url.searchParams.delete('mode');url.searchParams.set('stage',b.stage)}
 url.searchParams.set('car',b.car);url.searchParams.set('graphics',b.graphics);url.searchParams.set('procTrees',b.foliage==='legacy'?'0':'1');return url}
function unavailable(bundles){const links=bundles.map(b=>'<li><a href="'+destination(b,base).href.replaceAll('&','&amp;')+'">'+(b.mode==='world'?'Open World':b.stage)+' · '+b.car+' · '+b.graphics+'</a></li>').join('');return new Response('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Rally World · Offline</title><style>body{background:#11191d;color:#edf4f2;font:18px system-ui;max-width:38em;margin:12vh auto;padding:1rem}a{color:#ffd271}li{margin:.7em 0}</style><h1>Rally World is offline</h1><p>This combination of map, car and graphics has not been saved completely. Reconnect to load it.</p>'+(links?'<h2>Available offline</h2><ul>'+links+'</ul>':''),{status:503,headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}})}
async function navigation(e){
 const u=new URL(e.request.url);let r;try{r=await network(e.request)}catch{}
 if(r){if(ok(r)&&entryOf(await r.clone().text())===entry)await bind(e.resultingClientId||e.clientId).catch(()=>{});return r}
 const choices=await serial(verifiedBundles),p=u.searchParams,explicit=p.has('stage')||p.has('mode'),isWorld=p.get('mode')==='world',mode=isWorld?'world':'stage';
 const match=choices.find(b=>(!explicit||b.mode===mode&&(isWorld||b.stage===(p.get('stage')||'fir-pass')))&&(!p.has('car')||p.get('car')===b.car)&&(!p.has('graphics')||p.get('graphics')===b.graphics)&&(!p.has('procTrees')||(p.get('procTrees')==='0')===(b.foliage==='legacy')));
 if(!match)return unavailable(choices);
 const dest=destination(match,u);if(dest.href!==u.href)return Response.redirect(dest.href,302);
 const shell=await(await caches.open(CORE)).match(htmlKey);if(!shell)return unavailable([]);await bind(e.resultingClientId||e.clientId);return shell;
}
let looseInfo=null;
async function loose(url,response){const c=await caches.open(DATA);if(await c.match(url))return;const n=await normalized(response);if(!n)return;
 // Best-effort first load uses free space only. Never evict confirmed bundles
 // for thumbnails or partial downloads. Avoid rescanning all files per fetch.
 if(!looseInfo)looseInfo=await rows(c);if(looseInfo.size>=maxEntries||total(looseInfo)+n[0]>limit)return;await c.put(url,n[1]);looseInfo.set(url,n[0])}
async function asset(e){if(!await bound(e.clientId).catch(()=>false))return fetch(e.request);
 const u=e.request.url,c=await caches.open(DATA),cached=await c.match(u);if(cached&&/-[a-f0-9]{10,20}\./.test(path(u)))return cached;
 try{const r=await fetch(e.request);if(!cached&&full(r)){const copy=r.clone();e.waitUntil(serial(()=>loose(u,copy)).catch(()=>{}))}return r}catch(err){if(cached)return cached;throw err}}
self.addEventListener('fetch',e=>{const req=e.request,p=path(req.url);if(req.method!=='GET'||req.headers.has('range')||p===null)return;
 if(req.mode==='navigate'&&(p===''||p==='index.html')){e.respondWith(navigation(e));return}
 if(p===entry||staticFiles.includes(p)){e.respondWith((async()=>{const c=await caches.open(CORE),cached=await c.match(absolute(p));if(cached&&(p===entry||await bound(e.clientId)))return cached;return fetch(req)})());return}
 if(allowed(req.url))e.respondWith(asset(e));
});
self.addEventListener('message',e=>{if(e.data?.type!=='rally-offline-publish'||e.data.entry!==entry||!e.source?.id)return;
 e.waitUntil(serial(async()=>{const d=descriptor(e.data.visit);if(!d)return;await bind(e.source.id);const ready=await stageAndPublish(d);looseInfo=null;e.source.postMessage?.({type:'rally-offline-result',entry,key:driveId(d),ready})}));});

