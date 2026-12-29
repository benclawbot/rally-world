'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),{context}=require('../test_stage_entry.cjs'),header=require('./image-header.cjs');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn,why){const t=Date.now();while(!fn()){if(Date.now()-t>60000)throw Error('timeout '+why);await sleep(12)}}
const watchdog=setTimeout(()=>{console.error('FAIL: garage async UI test timed out');process.exit(1)},120000);
const defer=()=>{let done;const wait=new Promise(r=>{done=r});return{wait,done}};
(async()=>{
 const sys=context('fafe',{'rallyWorld.graphics':'low'}),{c,node}=sys;await until(()=>c.stageTest,'stage');
 const menu=node('#garage'),canvas=node('#showroom'),msg=node('#car-status'),cards=node('#cars').children;
 const fit=node('#accept-car'),close=node('#close-car'),visible=()=>msg.textContent===''&&canvas.style.opacity===1;
 const pick=id=>cards.find(b=>b.dataset.car===id).click(),selected=()=>cards.find(b=>b.getAttribute('aria-pressed')==='true')?.dataset.car;
 const original=c.fetch,baseDecode=c.createImageBitmap;let hook=null,decode=null,warn=[];
 c.console.warn=e=>warn.push(String(e));
 c.fetch=async url=>{const response=await original(url);return hook?await hook(url,response):response};
 c.createImageBitmap=async(blob,opts)=>{if(blob?.type!=='image/webp'&&blob?.type!=='image/png')return baseDecode(blob,opts);
  const b=Buffer.from(await blob.arrayBuffer()),[width,height]=header(b);const img={width,height,closed:0,close(){this.closed++}};
  return decode?await decode(img):img;};
 canvas.clientWidth=720;canvas.clientHeight=360;canvas.setPointerCapture=()=>{};
 node('#garage-open').click();await until(visible,'initial');assert(menu.open);assert.equal(selected(),'works');
 // Old paint decode delayed. A newer car is uploaded first. The obsolete bitmap
 // is CLOSED and its arrival cannot change the preview/hint/card selection.
 let d=defer(),caught=defer(),oldBitmap;decode=async img=>{if(!oldBitmap){oldBitmap=img;caught.done();await d.wait}return img};
 pick('a3');await caught.wait;pick('gr');await until(visible,'replacement');assert.equal(selected(),'gr');d.done();await until(()=>oldBitmap.closed,'stale bitmap close');assert.equal(oldBitmap.closed,1);assert(visible());
 // Same car selected on a different effective quality: even if the earlier
 // Low request is still decoding, only the new full atlas may become current.
 decode=null;d=defer();caught=defer();oldBitmap=null;const originalGraphics=c.GraphicsSettings;
 let effective=0,fullDecoded=0;c.GraphicsSettings={...originalGraphics,level:()=>effective};
 decode=async img=>{if(!oldBitmap){oldBitmap=img;caught.done();await d.wait}else fullDecoded=img.width;return img};
 pick('a3');await caught.wait;assert.equal(oldBitmap.width,1024);
 effective=1;pick('a3');await until(visible,'same-car changed tier');assert.equal(fullDecoded,2048);
 d.done();await until(()=>oldBitmap.closed,'stale Low texture close');assert.equal(oldBitmap.closed,1);assert(visible());
 const requests=sys.log.length;effective=0;decode=null;pick('a3');await until(visible,'same loaded model changed tier');
 assert(sys.log.slice(requests).some(x=>x.includes('low-v69/a3-paint-')));c.GraphicsSettings=originalGraphics;
 pick('gr');await until(visible,'reset for delayed error');d=defer();caught=defer();
 // Returning an erroneous response from an older fetch cannot black out a
 // successfully drawn different car, nor warn about a no-longer-selected car.
 hook=async(url,res)=>{if(url.includes('a3-paint-')){caught.done();await d.wait;return new Response('obsolete',{status:503})}return res};
 pick('a3');await caught.wait;pick('i20');await until(visible,'newer i20');const w=warn.length;d.done();await sleep(25);assert.equal(selected(),'i20');assert(visible());assert.equal(warn.length,w);
 // A current corrupt preview stays hidden. Re-selecting the same car is a real
 // retry of the same tier; it cannot reuse the preceding working car.
 hook=async(url,res)=>{if(url.includes('a3-paint-')){const b=Buffer.from(await res.arrayBuffer());b[79]^=1;return new Response(b)}return res};
 pick('a3');await until(()=>msg.textContent==='3D preview unavailable','current failure');assert.equal(canvas.style.opacity,0);assert.equal(selected(),'a3');
 hook=null;pick('a3');await until(visible,'retry');assert.equal(selected(),'a3');
 // Closing the garage while decode is in flight invalidates the request.
 d=defer();caught=defer();oldBitmap=null;decode=async img=>{oldBitmap=img;caught.done();await d.wait;return img};
 pick('gr');await caught.wait;close.click();assert(!menu.open);menu.emit('close',{}); /* the instrumented DOM does not queue the native dialog close event */ d.done();await until(()=>oldBitmap.closed,'closed menu stale bitmap');assert.equal(canvas.style.opacity,0);
 decode=null;node('#garage-open').click();await until(visible,'reopen');assert.equal(selected(),'works');
 c.nextFrame(c.performance.now()+30);assert(sys.draws.n>0);pick('a3');await until(visible,'final select');fit.click();
 assert(sys.nav.includes('car=a3')&&sys.nav.includes('view=chase'));
 console.log('PASS real released WRC menu logic with delayed old decode (bitmap disposed), delayed obsolete error, same-car effective-preset race, same-tier corrupt/retry, close-in-flight/reopen and exit to selected chase car. Instrumented DOM/GL; not native GPU.');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>clearTimeout(watchdog));
