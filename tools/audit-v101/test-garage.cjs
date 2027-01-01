'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto'),assert=require('node:assert/strict');
const imageHeader=require('./image-header.cjs'),folder=path.resolve(process.argv[2]||'dist'),html=fs.readFileSync(path.join(folder,'index.html'),'utf8');
const entry=html.match(/<script src="(rally-[a-f0-9]{16}\.js)">/)[1],s=fs.readFileSync(path.join(folder,entry),'utf8'),old=fs.readFileSync(path.join(folder,'rally-19538af1b1d5d1c0.js'),'utf8');
const cut=(s,a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i,a);return s.slice(i,j)},decl=(s,k)=>cut(s,'const '+k+'=',';')+';';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>fs.readFileSync(path.join(folder,'assets',f)),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function setup(s,newEntry){
 const c={level:0,urls:[],uploads:[],warnings:[],crypto:crypto.webcrypto,Blob,Response,Uint8Array,atob,console,URLSearchParams,location:{search:"?fullTextures=0"},navigator:{deviceMemory:8}};
 c.GraphicsSettings={level:()=>c.level};
 c.fetch=async url=>{assert(String(url).startsWith('assets/'));c.urls.push(String(url));const file=url.slice(7).split('?')[0],bytes=read(file);
  if(c.transport)return c.transport(file,bytes);return new Response(bytes);};
 c.createImageBitmap=async(blob,opts)=>{const b=Buffer.from(await blob.arrayBuffer());const [width,height]=imageHeader(b);
  const img={width,height,calls:0,close(){this.calls++}};c.uploads.push({width,height,mime:blob.type,sha:sha(b),premultiply:opts.premultiplyAlpha,conversion:opts.colorSpaceConversion,img});
  if(c.corruptDecode)img.height--;return img;};
 vm.createContext(c);
 const pos=newEntry?'const garagePaintV101=':'async function garageVerified(';
 vm.runInContext(['works','fleet','streetFleet','garageIdentity'].map(k=>decl(s,k)).join('')+cut(s,'const lowTextureTierV69=','async function kl(')+cut(s,pos,'function turntable(menu){')+
  ";globalThis.f={...fleet,...streetFleet};globalThis.ledger=garageIdentity;globalThis.low=lowTextureTierV69;",c);
 return c;
}
(async()=>{
 const a=setup(old,false),c=setup(s,true),cars=['works','a3','gr','i20','bmw','ferrari'],legacy=[],passed=[];
 for(const level of [0,1])for(const id of cars){a.level=level;const g=a.f[id];let ok=true;
  try{await a.garageVerified(g.file,g.sha256);if(g.paint)await a.garageVerified(g.paint,a.ledger[id]?.paint)}catch(e){assert.match(e.message,/integrity check/);ok=false}
  if(!ok)legacy.push([level,id]);
 }
 assert.deepEqual(legacy,[[0,'works'],[0,'a3'],[0,'gr']]);
 for(const level of [0,1,2,3])for(const id of cars){c.level=level;const g=c.f[id],sel=c.garagePaintSelectionV101(id,g);
  const mesh=await c.garageVerified(g.file,g.sha256);assert.equal(sha(Buffer.from(mesh)),g.sha256);
  const start=c.urls.length,r=await c.garageBitmapV101(sel);
  if(g.paint){
   const expect=level===0&&c.low[g.paint]?c.low[g.paint].file:g.paint;
   assert.equal(sel.file,expect);assert.equal(sel.sha,sha(read(expect)));assert.equal(sel.bytes,read(expect).length);
   const exact='assets/'+expect+(expect.startsWith('low-v69/')?'':'?b=5');assert.deepEqual(c.urls.slice(start),[exact]);
   assert.deepEqual(imageHeader(read(expect)),[sel.size,sel.size]);
   const u=c.uploads.at(-1);assert.equal(u.sha,sel.sha);assert.equal(u.premultiply,'none');assert.equal(u.conversion,'none');
   assert.equal(u.mime,expect.endsWith('.png')?'image/png':'image/webp');assert.equal(r.calls,0);r.close();
  }else{assert.equal(id,'ferrari');assert.equal(r,null);assert.equal(c.urls.length,start)}
  passed.push([level,id]);
 }
 c.level=0;const audi=c.f.a3,small=c.garagePaintSelectionV101('a3',audi);
 const h=small.sha;
 c.level=1;const full=c.garagePaintSelectionV101('a3',audi);
 // Preset swapped after the ticket was created: no second tier lookup in fetch.
 await c.garageBitmapV101(small);assert.equal(c.uploads.at(-1).sha,h);assert(c.urls.at(-1).includes('low-v69'));
 c.level=0;await c.garageBitmapV101(full);assert.equal(c.uploads.at(-1).sha,full.sha);assert(!c.urls.at(-1).includes('low-v69'));
 // Actual transport failures and the other authorized tier never relax integrity.
 const failures=[
  ['truncated',(f,b)=>new Response(b.subarray(0,-1)),/byte length/],
  ['other tier',()=>new Response(read(full.file)),/byte length/],
  ['other car',()=>new Response(read(c.low[c.f.gr.paint].file)),/byte length/],
  ['same length corrupt',(f,b)=>{b[525]^=1;return new Response(b)},/integrity check/],
  ['404',()=>new Response('not found',{status:404}),/could not load/],
  ['503',()=>new Response('',{status:503}),/could not load/],
 ];
 for(const [name,fn,match] of failures){
  c.transport=fn;const n=c.uploads.length,u=c.urls.length;await assert.rejects(c.garageBitmapV101(small),match,name);
  assert.equal(c.uploads.length,n,name);assert.equal(c.urls.length,u+1,'no fallback/second request: '+name);
 }
 c.transport=(f,b)=>{b[100]^=1;return new Response(b)};
 await assert.rejects(c.garageVerified(audi.file,audi.sha256),/integrity check/);
 c.transport=null;c.corruptDecode=true;await assert.rejects(c.garageBitmapV101(small),/dimensions/);assert.equal(c.uploads.at(-1).img.calls,1);
 c.corruptDecode=false;await c.garageBitmapV101(small);assert.equal(c.uploads.at(-1).sha,h);
 assert.throws(()=>c.garagePaintSelectionV101('a3',{...audi,paint:c.f.gr.paint}),/identity/);
 assert.throws(()=>c.garagePaintSelectionV101('a3',{...audi,sha256:c.f.gr.sha256}),/identity/);
 assert.throws(()=>c.garagePaintSelectionV101('ferrari',{...c.f.ferrari,sha256:audi.sha256}),/identity/);
 const originalLow=c.low[audi.paint].file;c.low[audi.paint].file=c.low[c.f.gr.paint].file;
 assert.throws(()=>c.garagePaintSelectionV101('a3',audi),/tier/);c.low[audi.paint].file=originalLow;
 const sw=c.low[audi.paint].size[0];c.low[audi.paint].size[0]--;assert.throws(()=>c.garagePaintSelectionV101('a3',audi),/tier/);c.low[audi.paint].size[0]=sw;
 c.crypto=undefined;const z=c.urls.length;await assert.rejects(c.garageBitmapV101(small),/verification unavailable/);assert.equal(c.urls.length,z);c.crypto=crypto.webcrypto;
 // Legacy inline selection is deliberate and single-use. Unknown/corrupt Low
 // cannot downgrade to a valid original present in the same bundle.
 const inline=f=>read(f).toString('base64');
 for(const forms of ['full','low','both','empty']){
  c.BUNDLE={};if(forms==='full'||forms==='both')c.BUNDLE[full.file]=inline(full.file);if(forms==='low'||forms==='both')c.BUNDLE[small.file]=inline(small.file);
  const start=c.urls.length,sel=c.garagePaintSelectionV101('a3',audi);assert.equal(sel.file,forms==='full'?full.file:small.file);
  await c.garageBitmapV101(sel);assert.equal(c.uploads.at(-1).sha,sel.sha);assert.equal(c.urls.length-start,forms==='empty'?1:0);assert(!(sel.file in c.BUNDLE));
 }
 c.BUNDLE={[small.file]:Buffer.alloc(small.bytes).toString('base64'),[full.file]:inline(full.file)};
 await assert.rejects(c.garageBitmapV101(c.garagePaintSelectionV101('a3',audi)),/integrity check/);
 assert(c.BUNDLE[full.file]);delete c.BUNDLE;
 // Modern default Low intentionally stays source-sharp unless device memory
 // is constrained. Exercise both new policy branches in the real selector.
 c.level=0;c.location.search='';for(const id of cars){const g=c.f[id],q=c.garagePaintSelectionV101(id,g);if(g.paint)assert.equal(q.file,g.paint);}
 c.navigator.deviceMemory=4;for(const id of cars){const g=c.f[id],q=c.garagePaintSelectionV101(id,g);if(g.paint)assert.equal(q.file,c.low[g.paint]?.file||g.paint);}
 c.navigator.deviceMemory=8;c.location.search='?compactTextures=1';c.level=3;for(const id of cars){const g=c.f[id],q=c.garagePaintSelectionV101(id,g);if(g.paint)assert.equal(q.file,c.low[g.paint]?.file||g.paint);}
 console.log('PASS exact V100 negative controls (Low: works/a3/gr); V101',passed.length,'car/preset combinations, exact paths/digests and image headers; mismatched tiers/identities, HTTP/digest/bytes/dimensions/mesh, crypto, retry, quality race and 5 inline-source cases.');
})().catch(e=>{console.error(e);process.exitCode=1});
