/* Permanent fullscreen owner. Only the same-origin drive frame may navigate.
   The actual game remains index.html; no altered route or offline URL. */
(()=>{'use strict';
 const w=window,d=document;if(!w?.location||!d?.body)return;
 const own='rallyFullscreenHostV117',connected='rallyFrameHostV117',owner='rallyShellOwnerV117';
 try{if(w.parent!==w){const host=w.parent[own],connection=host?.connect(w);if(connection){w[connected]=connection;return}}}catch{}
 // Standalone test/diagnostic pages preserve their existing entry contract.
 if(new URLSearchParams(w.location.search).has('qa'))return;
 const key='rallyWorld.fullscreenPreferenceV117',root=d.documentElement;
 const storage=(()=>{try{return w.localStorage}catch{return null}})();
 let preferred=true;try{preferred=storage?.getItem(key)!=='off'}catch{}
 const full=()=>Boolean(d.fullscreenElement||d.webkitFullscreenElement);
 const supported=()=>Boolean((root.requestFullscreen&&d.fullscreenEnabled!==false)||(root.webkitRequestFullscreen&&d.webkitFullscreenEnabled!==false));
 let pending=null,lastAttempt=-Infinity,childDoc=null,childWindow=null,installListener=null,offer=null;
 const persist=on=>{preferred=on;try{storage?.setItem(key,on?'on':'off')}catch{}};
 const state=()=>({fullscreen:full(),preferred,supported:supported()});
 function updateButton(){try{const b=childDoc?.getElementById('full');if(b){b.setAttribute('aria-pressed',String(full()));b.title=full()?'Exit fullscreen (F)':'Fullscreen (F)';}}catch{}}
 function activeUser(){try{return w.navigator.userActivation?.isActive!==false||childWindow?.navigator.userActivation?.isActive===true}catch{return false}}
 function request(force=false){
  if(!preferred||full()||!supported()||pending||!activeUser())return Promise.resolve(full());
  const now=w.performance?.now?.()??Date.now();if(!force&&now-lastAttempt<350)return Promise.resolve(false);lastAttempt=now;
  let result;try{result=root.requestFullscreen&&d.fullscreenEnabled!==false?root.requestFullscreen({navigationUI:'hide'}):root.webkitRequestFullscreen()}catch{return Promise.resolve(false)}
  pending=Promise.resolve(result).then(()=>{if(!preferred&&full())return exit();updateButton();return full()},()=>false).finally(()=>{pending=null;updateButton()});
  return pending;
 }
 function exit(){try{const fn=d.exitFullscreen||d.webkitExitFullscreen;if(fn)return Promise.resolve(fn.call(d)).then(()=>{updateButton();return true},()=>false)}catch{}return Promise.resolve(false)}
 function toggle(){
  if(full()||(pending&&preferred)){persist(false);updateButton();return full()?exit():Promise.resolve(true)}
  persist(true);lastAttempt=-Infinity;return request(true)
 }
 const types=['pointerup','touchend','click','keydown'];
 function gesture(e){
  // Existing game capture listeners get audio activation first. Never let
  // the explicit F/button exit itself trigger an automatic enter.
  if(e.isTrusted!==true||e.repeat||e.code==='KeyF'||e.key==='F11'||e.code==='Escape'||e.altKey||e.ctrlKey||e.metaKey||e.target?.closest?.('#full,[data-rally-fullscreen-toggle],#install-app'))return;
  if(e.code==='Enter'&&childDoc?.activeElement?.id==='full')return;
  void request();
 }
 function unbind(){if(childDoc)for(const t of types)childDoc.removeEventListener(t,gesture,false);if(childDoc)childDoc.removeEventListener('click',offlineLink,false);childDoc=null;childWindow=null;installListener=null}
 function bind(child){if(childDoc===child.document)return;unbind();childWindow=child;childDoc=child.document;for(const t of types)childDoc.addEventListener(t,gesture,{passive:true});childDoc.addEventListener('click',offlineLink);updateButton()}
 // Browser/OS Escape and other forced exits do not rewrite explicit intent.
 // Next genuine input can restore it, without polling or synthesized events.
 for(const t of ['fullscreenchange','webkitfullscreenchange'])d.addEventListener(t,()=>{if(!full())lastAttempt=-Infinity;else try{childWindow?.focus()}catch{}updateButton()});
 for(const t of types)d.addEventListener(t,gesture,{passive:true});
 const base=new URL('./',w.location.href),shellPath=w.location.pathname;
 const paths=new Set([base.pathname,new URL('index.html',base).pathname,shellPath]);
 function route(input){const u=new URL(input,w.location.href);if(u.origin!==w.location.origin||!paths.has(u.pathname)||u.username||u.password)throw Error('Invalid Rally World route');return u}
 function publicURL(input){const a=route(input),u=new URL(w.location.href);u.pathname=shellPath;u.search=a.search;u.hash=a.hash;return u.href}
 const frame=d.createElement('iframe');frame.id='rally-drive-frame';frame.title='Rally World';if('allow' in frame)frame.setAttribute('allow','fullscreen; gamepad; autoplay');else frame.setAttribute('allowfullscreen','');frame.tabIndex=0;
 function changeFrame(input){const url=publicURL(input);unbind();frame.contentWindow.location.replace(url)}
 function mirror(child,input){if(child!==frame.contentWindow)return false;try{w.history.replaceState(w.history.state,'',publicURL(input));return true}catch{return false}}
 function navigate(child,input,kind='push'){
  if(child!==frame.contentWindow)return false;
  const url=publicURL(input);void request();
  if(kind==='replace')w.history.replaceState(w.history.state,'',url);
  else if(kind!=='reload'&&url!==w.location.href)w.history.pushState(null,'',url);
  changeFrame(url);return true
 }
 function offlineLink(e){
  if(e.defaultPrevented||e.button>0||e.ctrlKey||e.shiftKey||e.altKey||e.metaKey)return;
  const a=e.target?.closest?.('a[href]');if(!a||a.target&&a.target!=='_self')return;
  try{const u=route(a.href);e.preventDefault();navigate(childWindow,u.href)}catch{}
 }
 const standalone=()=>w.matchMedia?.('(display-mode: standalone)').matches||w.navigator.standalone===true;
 function reflectInstall(){try{installListener?.(!standalone()&&Boolean(offer))}catch{}}
 w.addEventListener('beforeinstallprompt',e=>{if(standalone())return;e.preventDefault();offer=e;reflectInstall()});
 w.addEventListener('appinstalled',()=>{offer=null;reflectInstall()});
 async function promptInstall(){if(!offer)return false;const e=offer;offer=null;reflectInstall();try{await e.prompt();await e.userChoice;return true}catch{return false}}
 const api=Object.freeze({
  connect(child){if(child!==frame.contentWindow)return null;bind(child);return Object.freeze({
   navigate:(input,kind)=>navigate(child,input,kind),replaceURL:input=>mirror(child,input),request:()=>request(),toggle,
   installSubscribe(fn){if(child!==frame.contentWindow)return;installListener=fn;reflectInstall()},promptInstall,
   state
  })},
  navigate,replaceURL:mirror,state
 });
 w[own]=api;w[owner]=true;root.classList.add('rally-shell-owner');
 frame.addEventListener('load',()=>{try{
  const child=frame.contentWindow;if(child.location.href==='about:blank')return;const url=route(child.location.href);bind(child);
  // SW may redirect an offline unqualified route to the exact saved drive.
  // Offline error-page links are also captured, keeping the same owner.
  mirror(child,url.href);child.focus();
 }catch{}});
 w.addEventListener('popstate',()=>{try{changeFrame(w.location.href)}catch{}});
 // Replace the initial about:blank entry to avoid an extra Back stop.
 d.body.appendChild(frame);changeFrame(w.location.href);
 try{frame.contentWindow.focus()}catch{}
})();
