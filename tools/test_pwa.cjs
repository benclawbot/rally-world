/* Whole real release SW, shell, PNGs and actual scene bytes. Cache/client/network
   are bounded adapters. Does not claim physical browser storage quota or offline audio. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm'),crypto=require('node:crypto');
const dist=path.resolve('dist'),html=fs.readFileSync(path.join(dist,'index.html'),'utf8'),entry=html.match(/<script src="(rally-[a-f0-9]{16}\.js)"/)[1],manifest=JSON.parse(fs.readFileSync(path.join(dist,'manifest.webmanifest')));
let checks=0;function check(x,n){assert.ok(x,n);checks++}
check(manifest.display==='standalone'&&manifest.scope==='./'&&manifest.start_url==='./','Standalone manifest');
for(const i of manifest.icons){const b=fs.readFileSync(path.join(dist,i.src)),n=parseInt(i.sizes);check(b.subarray(0,8).toString('hex')==='89504e470d0a1a0a'&&b.readUInt32BE(16)===n&&b.readUInt32BE(20)===n,i.src)}
const root='https://rally.example.test/play/',url=p=>new URL(p,root).href,handlers={},db=new Map(),mocks=new Map(),messages=[],fetched=[];
let online=true,doc=html;
class Cache{
 constructor(){this.map=new Map()}k(k){return typeof k==='string'?k:k.url}
 async put(k,r){const bytes=Buffer.from(await r.arrayBuffer());this.map.set(this.k(k),{bytes,status:r.status,headers:new Headers(r.headers)})}
 async keys(){return [...this.map.keys()].map(url=>({url}))}
 async delete(k){return this.map.delete(this.k(k))}
 async match(k){const a=this.map.get(this.k(k));return a&&new Response(a.bytes,{status:a.status,headers:a.headers})}
}
const caches={async open(k){if(!db.has(k))db.set(k,new Cache);return db.get(k)},async keys(){return [...db.keys()]},async delete(k){return db.delete(k)}};
const self={location:{href:url('sw.js?entry='+entry)},registration:{scope:root},clients:{async claim(){}},addEventListener:(k,f)=>handlers[k]=f};
async function network(req){const u=typeof req==='string'?req:req.url;fetched.push(u);if(!online)throw Error('offline');const pathName=new URL(u).pathname.slice('/play/'.length);
 if(!pathName||pathName==='index.html')return new Response(doc,{headers:{'content-type':'text/html'}});
 if(mocks.has(u))return new Response(mocks.get(u),{headers:{'content-type':'application/octet-stream'}});
 const f=path.join(dist,pathName);return fs.existsSync(f)&&fs.statSync(f).isFile()?new Response(fs.readFileSync(f),{headers:{'content-type':pathName.endsWith('.js')?'text/javascript':'application/octet-stream'}}):new Response('not found',{status:404})
}
vm.runInNewContext(fs.readFileSync(path.join(dist,'sw.js'),'utf8'),{self,caches,fetch:network,URL,Response,Headers,crypto:crypto.webcrypto,console});
const source={id:'tab1',postMessage:m=>messages.push(m)};
async function dispatch(k,e={}){const tasks=[];let rp;handlers[k]({...e,waitUntil:p=>tasks.push(p),respondWith:p=>rp=p});const v=await rp;await Promise.all(tasks);return v}
const nav=(p,id='tab1')=>dispatch('fetch',{request:{method:'GET',url:url(p),mode:'navigate',headers:new Headers()},clientId:id,resultingClientId:id}),file=(u,headers={},id='tab1')=>dispatch('fetch',{request:{method:'GET',url:u,mode:'cors',headers:new Headers(headers)},clientId:id});
const publish=visit=>dispatch('message',{data:{type:'rally-offline-publish',entry,visit},source});
async function follow(p){let r=await nav(p);for(let j=0;r?.status===302&&j<3;j++)r=await nav(r.headers.get('location'));return r}
async function visits(){if(process.env.RALLY_V85_VISITS&&fs.existsSync(process.env.RALLY_V85_VISITS))return JSON.parse(fs.readFileSync(process.env.RALLY_V85_VISITS));
 const {context}=require('./test_stage_entry.cjs'),v={};
 for(const [name,search] of [['stage','?qa=1&stage=fafe&start=1'],['world','?qa=1&mode=world&start=1']]){const s=context('',{},false,null,{search}),t=Date.now();while(!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'))&&Date.now()-t<160000)await new Promise(r=>setTimeout(r,15));check(s.c.stageTest,'Real '+name+' entry');v[name]=s.c.rallyOfflineVisitV85}
 return v
}
// Reuse real pwa.js against controllerchange/installation event sequence.
async function checkPageRegistration(visit){
 const pageEvents={},swEvents={},clicks={},sent=[],install={hidden:true,addEventListener:(k,f)=>clicks[k]=f},status={hidden:true,textContent:''},boot={hidden:true};
 let observer,registered=0,asked=0,prevented=0;const ctl={scriptURL:url('sw.js?entry='+entry),postMessage:m=>sent.push(m)};
 const sw={controller:ctl,ready:Promise.resolve(),register:async(p,o)=>{check(p==='sw.js?entry='+entry&&o.scope==='./','Exact generation registration');registered++;return{}},addEventListener:(k,f)=>swEvents[k]=f};
 const s={navigator:{serviceWorker:sw},document:{scripts:[{getAttribute:()=>entry}],getElementById:id=>id==='boot'?boot:id==='install-app'?install:status},matchMedia:()=>({matches:false}),URL,MutationObserver:class{constructor(f){observer=f}observe(){}},addEventListener:(k,f)=>pageEvents[k]=f,isSecureContext:true,rallyOfflineVisitV85:visit};s.window=s;
 vm.runInNewContext(fs.readFileSync(path.join(dist,'pwa.js'),'utf8'),s);pageEvents.DOMContentLoaded();await new Promise(r=>setTimeout(r,0));
 check(registered===1&&sent.length===1&&sent[0].visit===visit&&install.hidden,'First controlled boot reports verified loader manifest, no automatic install prompt');observer();swEvents.controllerchange();check(sent.length===1,'Multiple readiness notifications do not duplicate same drive');
 const key=[visit.mode,visit.stage,visit.car,visit.graphics,visit.foliage].join('.');swEvents.message({source:ctl,data:{type:'rally-offline-result',entry,key,ready:false}});check(status.textContent.includes('online only'),'Incomplete not represented as ready');swEvents.message({source:ctl,data:{type:'rally-offline-result',entry,key,ready:true}});check(status.textContent.includes('saved for offline'),'Only worker success marks ready');
 pageEvents.beforeinstallprompt({preventDefault:()=>prevented++,prompt:async()=>asked++,userChoice:Promise.resolve({outcome:'accepted'})});check(!install.hidden&&prevented===1&&asked===0,'Native offer makes install button available but does not prompt');await clicks.click();check(asked===1&&install.hidden,'User click requests browser installation exactly once');pageEvents.appinstalled();check(install.hidden,'Installed state hides prompt');
}


async function main(){
 const v=await visits();await checkPageRegistration(v.stage);for(const d of Object.values(v))d.urls=d.urls.map(x=>url(new URL(x).pathname.slice(1)+new URL(x).search));
 await dispatch('install');await dispatch('activate');check(!fetched.some(u=>u.includes('/assets/')),'No whole-tour precache');await nav('');
 check(await file('https://outside.example/aaa')===undefined&&await file(url('assets/song.mp3'))===undefined,'No unrelated or music collection');check(await file(url('assets/course.json'),{range:'bytes=0-4'})===undefined,'Partial body bypass');
 await publish(v.stage);check(messages.at(-1).ready,'First-visit true stage bundle');await publish(v.world);check(messages.at(-1).ready,'Actual full World descriptor saved');
 const cache=[...db.entries()].find(([k])=>k.endsWith(':assets'))[1];
 const atlas=v.world.urls.find(u=>u.includes('world-surfaces')),worker=v.world.urls.find(u=>u.includes('world-geometry-worker-'));check(cache.map.get(atlas).bytes.length>12*1024*1024,'Full >12 MiB atlas retained');check(cache.map.has(worker),'Geometry worker retained');online=false;
 let r=await nav('?mode=world&x=300&z=400');check(r.status===302&&!new URL(r.headers.get('location')).searchParams.has('stage')&&new URL(r.headers.get('location')).searchParams.get('x')==='300','World remains World with original pose');
 r=await follow('?mode=world&x=300&z=400');check(r.status===200&&(await r.text()).includes(entry),'Actual World shell offline');for(const u of v.world.urls)check((await file(u)).ok,'All World dependencies available offline');
 r=await follow('?stage=fafe');check(r.status===200,'Visited WRC also available');r=await follow('?stage=panzerplatte');check(r.status===503&&(await r.text()).includes('Available offline'),'Unvisited stage explicitly unavailable, no wrong stage substitution');r=await follow('?mode=world&car=i20');check(r.status===503,'Uncached car never claimed ready');
 online=true;const missing=url('assets/ui-v85-missing.bin.gz'),bad={...v.world,car:'i20',urls:[...v.world.urls,missing]};await publish(bad);check(!messages.at(-1).ready,'Incomplete transfer does not mark offline-ready');online=false;check((await follow('?mode=world&car=works')).status===200,'Prior ready drive preserved on transfer failure');
 online=true;const oversized=[...Array(9)].map((_,i)=>url('assets/test-large-'+i+'.webp'));for(const u of oversized)mocks.set(u,Buffer.alloc(11*1024*1024));
 await publish({...v.stage,car:'gr',urls:[...v.stage.urls,...oversized]});check(!messages.at(-1).ready,'Over-budget bundle rejected atomically');
 const before=cache.map.size;
 for(const u of oversized)await file(u);
 let n=[...cache.map.values()].reduce((n,r)=>n+r.bytes.length,0);
 check(n<=80*1024*1024&&cache.map.size<=144,'Bounded committed asset store under pressure');online=false;check((await follow('?mode=world&car=works')).status===200,'Orphan downloads do not evict ready drive');
 const partial=cache.map.get(atlas);await cache.delete(atlas);check((await follow('?mode=world&car=works')).status===503,'External eviction invalidates complete bundle before navigation');check((await follow('?stage=fafe')).status===200,'Unaffected stage still ready after external eviction');
 online=true;doc=html.replace(entry,'rally-0000000000000000.js');await nav('','new-release');online=false;await assert.rejects(file(v.stage.urls[0],{},'new-release'));checks++;
 console.log('PASS '+checks+' cache checks; genuine bundles: World '+v.world.urls.length+' files, WRC '+v.stage.urls.length+'; atlas '+partial.bytes.length+' B; under pressure '+n+' / '+(80*1024*1024)+' B. First-online, warm, offline, 2 coexisting bundles, incomplete-transfer/size-bound response, protected assets, external eviction, strict release isolation.')
}
main().catch(e=>{console.error(e);process.exitCode=1})

