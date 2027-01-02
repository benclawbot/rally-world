/* Execute the actual V117 SW against real release files and loader descriptor.
   Adapter simulates browser CacheStorage and offline network, not hardware. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
module.exports=async function verifyOffline(real,expectedStage="open-world"){
 let checks=0;const check=(x,m)=>{assert.ok(x,m);checks++};
 const dist=path.resolve('dist'),html=fs.readFileSync(path.join(dist,'index.html'),'utf8'),entry=html.match(/<script src="(rally-[a-f0-9]{16}\.js)"/)[1];
 const shellName=html.match(/<script src="(fullscreen-shell-v\d+\.js)"/)[1],pwaName=html.match(/<script src="(pwa-v\d+\.js)"/)[1],swName=fs.readFileSync(path.join(dist,pwaName),'utf8').match(/(sw-v\d+\.js)\?entry=/)[1];
 const base='https://rally.example.test/play/',url=p=>new URL(p,base).href,handlers={},db=new Map(),messages=[],fetched=[];
 let online=true;
 class Cache{
  constructor(){this.map=new Map()} k(k){return typeof k==='string'?k:k.url}
  async put(k,r){this.map.set(this.k(k),{body:Buffer.from(await r.arrayBuffer()),status:r.status,headers:new Headers(r.headers)})}
  async match(k){const a=this.map.get(this.k(k));return a&&new Response(a.body,{status:a.status,headers:a.headers})}
  async keys(){return [...this.map.keys()].map(url=>({url}))}
  async delete(k){return this.map.delete(this.k(k))}
 }
 const caches={async open(k){if(!db.has(k))db.set(k,new Cache);return db.get(k)},async keys(){return [...db.keys()]},async delete(k){return db.delete(k)}};
 const self={location:{href:url(swName+'?entry='+entry)},registration:{scope:base},clients:{claim:async()=>{}},addEventListener:(k,f)=>handlers[k]=f};
 async function fetcher(req){
  const a=typeof req==='string'?req:req.url;fetched.push(a);if(!online)throw Error('Offline');
  const f=new URL(a).pathname.slice('/play/'.length)||'index.html',p=path.join(dist,f);
  return fs.existsSync(p)&&fs.statSync(p).isFile()?new Response(fs.readFileSync(p),{headers:{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'}}):new Response('missing',{status:404})
 }
 vm.runInNewContext(fs.readFileSync(path.join(dist,swName),'utf8'),{self,caches,fetch:fetcher,URL,Response,Headers,crypto:crypto.webcrypto,console});
 async function dispatch(k,e={}){const tasks=[];let rp;handlers[k]({...e,waitUntil:p=>tasks.push(p),respondWith:p=>rp=p});const out=await rp;await Promise.all(tasks);return out}
 const nav=(p,id='outer')=>dispatch('fetch',{request:{method:'GET',url:url(p),mode:'navigate',headers:new Headers()},clientId:id,resultingClientId:id});
 const file=(p,id)=>dispatch('fetch',{request:{method:'GET',url:url(p),mode:'cors',headers:new Headers()},clientId:id});
 const follow=async(p,id)=>{let r=await nav(p,id);for(let k=0;r.status===302&&k<3;k++)r=await nav(r.headers.get('location'),id);return r};
 await dispatch('install');await dispatch('activate');
 check(fetched.includes(url(shellName))&&fetched.includes(url(pwaName)),'actual precache includes shell controller and installation script');
 check(!fetched.some(x=>x.includes('/assets/')),'does not preload entire world');
 await nav('?mode=world','outer');await nav('?mode=world','child');
 const description={...real,urls:real.urls.map(x=>url(new URL(x).pathname.slice(1)+new URL(x).search))};
 check(description.mode==="world"&&description.stage===expectedStage&&description.urls.length>10,'real stage descriptor from loaded V117 game');
 await dispatch('message',{source:{id:'child',postMessage:m=>messages.push(m)},data:{type:'rally-offline-publish',entry,visit:description}});
 check(messages.at(-1)?.ready,'complete actual drive committed');check(description.urls.some(x=>x.includes('heightfield-white-ridge-redstone-v142.bin.gz')),'sidecar present in actual published descriptor');
 online=false;
 for(const id of ['outer','child']){
  const r=await follow('?mode=world',id),h=await r.text();
  check(r.status===200&&h.includes(entry)&&h.includes(shellName),'outer and child resolve exact same cached complete game');
  check((await file(shellName,id)).ok&&(await file(pwaName,id)).ok,'offline shell scripts resolved for both clients');
  for(const u of description.urls)check((await file(u,id)).ok,'real saved drive asset '+u);
 }
 const missing=await follow('?stage=panzerplatte','child');check(missing.status===503&&(await missing.text()).includes('Available offline'),'offline unavailable route preserves explicit choices');
 console.log('PASS',checks,'actual V117 SW precache, same-index offline host/child and real selected stage bundle checks');
 return {checks,fetcher:async(_u,f)=>file(f+new URL(_u).search,'child'),sidecar:await file('assets/world/heightfield-white-ridge-redstone-v142.bin.gz','child')}
};
