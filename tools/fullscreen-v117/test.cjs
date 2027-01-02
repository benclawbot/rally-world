'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const html=fs.readFileSync('dist/index.html','utf8'),shellName=html.match(/<script src="(fullscreen-shell-v\d+\.js)"/)[1],pwaName=html.match(/<script src="(pwa-v\d+\.js)"/)[1],code=fs.readFileSync('dist/'+shellName,'utf8');
const entry=html.match(/<script src="(rally-[a-f0-9]{16}\.js)"/)[1],run=fs.readFileSync('dist/'+entry,'utf8');
const hostKey='rallyFullscreenHostV117',ownerKey='rallyShellOwnerV117';
let checks=0;function check(v,message){assert.ok(v,message);checks++}
const wait=()=>new Promise(r=>setImmediate(r));
class Events{
 constructor(){this.events=new Map()}
 addEventListener(k,f){let a=this.events.get(k);if(!a)this.events.set(k,a=[]);a.push(f)}
 removeEventListener(k,f){const a=this.events.get(k)||[];this.events.set(k,a.filter(x=>x!==f))}
 emit(k,v={}){for(const f of [...(this.events.get(k)||[])])f(v)}
}
function parent(start='https://rally.test/app/?v=117',stored=new Map()){
 const w=new Events(),d=new Events(),child=new Events(),cd=()=>Object.assign(new Events(),{getElementById:()=>null,body:{}});
 let requests=0,exits=0,denied=false,focus=0;const nav=[],history=[],classes=new Set(),attrs={},frame=Object.assign(new Events(),{allow:'',setAttribute(k,v){attrs[k]=v},contentWindow:child});
 w.document=d;w.parent=w;w.location=new URL(start);w.performance={now:()=>Date.now()};w.navigator={userActivation:{isActive:false}};
 w.localStorage={getItem:k=>stored.get(k)||null,setItem:(k,v)=>stored.set(k,v)};w.matchMedia=()=>({matches:false});
 child.location=new URL('about:blank');child.location.replace=u=>{nav.push(u);child.location.href=u;child.document=cd();};child.document=cd();child.navigator={userActivation:{isActive:false}};child.focus=()=>focus++;
 d.body={appendChild:f=>{assert.equal(f,frame)}};d.createElement=tag=>{assert.equal(tag,'iframe');return frame};
 d.documentElement={classList:{add:x=>classes.add(x)},requestFullscreen:()=>{requests++;if(denied)return Promise.reject(Error('denied'));d.fullscreenElement=d.documentElement;d.emit('fullscreenchange');return Promise.resolve()}};
 d.exitFullscreen=()=>{exits++;d.fullscreenElement=null;d.emit('fullscreenchange');return Promise.resolve()};
 w.history={state:null,pushState(s,t,u){history.push(['push',u]);w.location.href=u},replaceState(s,t,u){history.push(['replace',u]);w.location.href=u}};
 const c={window:w,document:d,URL,URLSearchParams,Date,console,Promise};vm.runInNewContext(code,c);
 return {w,d,child,frame,history,nav,classes,attrs,stored,api:w[hostKey],get requests(){return requests},get exits(){return exits},get focus(){return focus},deny:v=>denied=v,connect:()=>w[hostKey].connect(child),gesture:(trusted=true,target={closest:()=>null},code)=>{w.navigator.userActivation.isActive=child.navigator.userActivation.isActive=true;child.document.emit('pointerup',{isTrusted:trusted,target,code});}};
}
async function shell(){
 const p=parent(),{w,d,child,api}=p;
 check(w[ownerKey]&&p.classes.has('rally-shell-owner')&&p.nav.length===1,'one parent shell and initial child route');
 check(p.attrs.allow.includes('fullscreen')&&p.attrs.allow.includes('gamepad')&&p.attrs.allow.includes('autoplay')&&!Object.hasOwn(p.attrs,'allowfullscreen'),'modern browser permissions without duplicate legacy flag');
 let c=p.connect();check(c&&api.connect({})===null,'only current child accepted');
 check(p.requests===0&&api.state().preferred,'default fullscreen desired without fake activation');
 p.gesture(false);await wait();check(p.requests===0,'synthetic gesture ignored');
 p.gesture(true,{closest:()=>({id:'full'})});await wait();check(p.requests===0,'explicit button is not swallowed as auto entry');
 p.gesture();await wait();check(p.requests===1&&api.state().fullscreen&&d.fullscreenElement===d.documentElement,'trusted child gesture fullscreen parent');
 // Each real query navigation replaces then reconnects only the child.
 for(const route of ['?v=117&stage=fafe&start=1','?mode=world&x=123&z=456&start=1','?stage=vargasen&car=i20&start=1','?mode=world&car=gr&graphics=low&resumeDrive=abc','?v=117']){
  const old=child.document;check(c.navigate(route,'push')&&p.nav.at(-1)===w.location.href,'push and child route mirrored');
  c=p.connect();check(old!==child.document&&p.requests===1&&p.exits===0&&api.state().fullscreen,'fullscreen owner survives navigation');
 }
 c.replaceURL('?v=117&view=chase');check(w.location.search.includes('view=chase'),'child same-document URL mirrored');
 const pushes=p.history.filter(a=>a[0]==='push').length;
 c.navigate(w.location.href,'reload');c=p.connect();check(p.history.filter(a=>a[0]==='push').length===pushes&&api.state().fullscreen,'retry reload remains child-only without new Back entry');
 c.navigate('?procTrees=0&v=117','replace');c=p.connect();check(p.history.filter(a=>a[0]==='push').length===pushes&&w.location.search.includes('procTrees=0'),'fallback one replacement');
 w.location.href='https://rally.test/app/?stage=fafe&v=117';w.emit('popstate');c=p.connect();check(p.nav.at(-1)===w.location.href&&api.state().fullscreen,'Back forwards exact route without fullscreen exit');
 assert.throws(()=>c.navigate('https://outside.test/'));checks++;
 await c.toggle();check(p.exits===1&&!api.state().preferred&&!api.state().fullscreen,'explicit OFF persists');
 p.gesture();await wait();check(p.requests===1,'explicit OFF ignores future gestures');
 c.navigate('?mode=world&x=2&z=3','push');c=p.connect();p.gesture();await wait();check(p.requests===1&&!api.state().preferred,'explicit OFF across reload');
 const same=parent('https://rally.test/app/',p.stored);same.connect();same.gesture();await wait();check(!same.api.state().preferred&&same.requests===0,'explicit OFF across new owner');
 await c.toggle();check(api.state().fullscreen&&api.state().preferred&&p.requests===2,'explicit ON');
 d.fullscreenElement=null;d.emit('fullscreenchange');check(api.state().preferred,'browser forced exit retains intent');
 p.gesture();await wait();check(p.requests===3&&api.state().fullscreen,'next real gesture repairs browser-driven exit');
 let revealed=null,prompts=0;c.installSubscribe(x=>revealed=x);check(revealed===false,'install hidden before offer');
 w.emit('beforeinstallprompt',{preventDefault(){},prompt:async()=>prompts++,userChoice:Promise.resolve()});check(revealed===true,'top-level install offer delegated');
 await c.promptInstall();check(prompts===1&&revealed===false,'child prompts top level once');
 w.emit('appinstalled');check(revealed===false,'installed state hidden');
 const q=parent('https://rally.test/app/?qa=1');check(!q.api&&!q.w[ownerKey],'diagnostic query direct');
 const bytes=fs.readFileSync('dist/'+entry);check(crypto.createHash('sha256').update(bytes).digest('hex').slice(0,16)===entry.slice(6,22),'new hashed runtime exact');
 check(run.includes('if(globalThis.rallyShellOwnerV117)return;'),'no duplicate outer game boot');
 check((run.match(/location\.assign\(/g)||[]).length===1&&(run.match(/location\.replace\(/g)||[]).length===1&&(run.match(/location\.reload\(/g)||[]).length===1,'all game navigations use host helpers');
 check((run.match(/history\.replaceState\(/g)||[]).length===1,'all game URL updates mirror host');
 const pwa=fs.readFileSync('dist/'+pwaName,'utf8'),swName=pwa.match(/(sw-v\d+\.js)\?entry=/)[1],sw=fs.readFileSync('dist/'+swName,'utf8');check(sw.includes("'"+shellName+"'")&&sw.includes("'"+pwaName+"'")&&sw.includes("p==='index.html'")&&pwa.includes(swName+'?entry='),'shell and same index offline paths are generation cached');
 // Child onReady connection takes default preference, actual shell code does
 // not create a second frame inside child.
 const sub={window:child,document:child.document,URL,URLSearchParams,Date,console,Promise};
 child.parent=w;vm.runInNewContext(code,sub);check(child.rallyFrameHostV117&&!child[ownerKey],'child attaches to owner, no nested shell');
 console.log('PASS',checks,'actual shell controller, history, trust, PWA and navigation contracts');
}
async function runtime(){
 const {context}=require('../test_stage_entry.cjs'),calls=[],host={navigate:(u,k)=>{calls.push({u:new URL(u),k});return true},replaceURL:u=>{calls.push({u:new URL(u),k:'mirror'});return true},request:()=>Promise.resolve(true),toggle:()=>Promise.resolve(true)};
 const ready=async s=>{const end=Date.now()+45000;while(!s.c.stageTest&&!s.log.some(x=>x.startsWith('ERROR'))&&Date.now()<end)await new Promise(r=>setTimeout(r,10));check(s.c.stageTest,s.log.filter(x=>x.startsWith('ERROR')).join(';'));return s};
 const s=await ready(context('fafe',{},false,null,{fullscreenHost:host,mobile:false}));
 s.node('#stage-open').click();s.node('#rally-list').querySelectorAll('button').find(x=>x.dataset.rally==='original-practice').click();s.node('#stage-list').onclick({target:s.node('#stage-list').querySelectorAll('button').find(x=>x.dataset.id==='ouninpohja'),detail:1});s.node('#rally-drive').click();
 check(calls.at(-1).u.searchParams.get('stage')==='ouninpohja'&&calls.at(-1).u.searchParams.get('start')==='1','real WRC click uses host and start=1');
 s.node('#stage-back').click();s.node('#garage-open').click();s.node('#cars').children.find(x=>x.dataset.car==='i20').click();await s.node('#accept-car').onclick();
 check(calls.at(-1).u.searchParams.get('car')==='i20','real garage selection uses host');
 s.node('#graphics-main').click();s.node('#graphics-low').click();s.node('#graphics-apply').click();
 check(calls.at(-1).u.searchParams.get('graphics')==='low','real graphics reload uses host');
 s.node('#drive').click();s.node('#world-map-canvas').emit('click',{clientX:290,clientY:430,preventDefault(){}});s.node('#world-map-spawn').click();
 check(calls.at(-1).u.searchParams.get('mode')==='world'&&calls.at(-1).u.searchParams.get('start')==='1','real open world launch through host');
 s.node('#world-map-home').click();
 check(!calls.at(-1).u.searchParams.has('mode')&&!calls.at(-1).u.searchParams.has('stage'),'real return-to-menu through host');
 check(s.nav===''&&s.full.requests===0&&s.full.exits===0,'real game never independently navigates or controls fullscreen');
 console.log('PASS',checks,'including real WRC/garage/graphics/world load URLs');
 await require('./offline.cjs')(s.c.rallyOfflineVisitV85);
}
(async()=>{await shell();await runtime()})().catch(e=>{console.error(e);process.exitCode=1});
