// FULL_TEXTURE_V119_BEGIN. Resolution independent of render-scale settings.
// Authorized first-party public repo; each reconstructed image is verified
// byte count, SHA256 and actual decoded dimensions before upload.
const fullTextureManifestV119=Object.freeze(/*V119_MANIFEST*/);
const fullTextureRepoV119='https://raw.githubusercontent.com/benclawbot/rally-world/main/dist/assets/';
function compactTexturesV119(){
 const q=new URLSearchParams(typeof location!=='undefined'?location.search:'');
 return q.get('compactTextures')==='1';
}
function legacyTexturesV119(){return new URLSearchParams(typeof location!=='undefined'?location.search:'').get('fullTextures')==='0';}
function textureCapV119(){
 try{return document.getElementById('road')?.getContext("webgl2",{antialias:false,alpha:false,powerPreference:"high-performance",depth:false,stencil:false})?.getParameter(0x0D33)||16384;}catch{return 16384;}
}
function textureMemorySafetyV119(){
 if(globalThis.GraphicsSettings?.level?.()!==0)return false;
 // An explicit Low preset stays source-sharp except on genuinely constrained
 // hardware (browser-reported <=4GiB device memory or <=4096 maximum texture).
 const memory=globalThis.navigator?.deviceMemory;
 return (Number.isFinite(memory)&&memory<=4)||textureCapV119()<=4096;
}
function lowSelectionV119(){return compactTexturesV119()||textureMemorySafetyV119()||(legacyTexturesV119()&&globalThis.GraphicsSettings?.level?.()===0);}
function fullTextureCandidateV119(n){
 if(compactTexturesV119()||legacyTexturesV119()||textureMemorySafetyV119()||globalThis.BUNDLE||!globalThis.crypto?.subtle)return null;
 const m=fullTextureManifestV119[n];if(!m)return null;
 const cap=textureCapV119();
 if(Math.max(...m.size)>cap)return null;
 return m;
}
let fullTextureQueueV119=Promise.resolve();
const fullTextureStatsV119={hits:[],fallbacks:[]};
let fullTexturePhaseV119=null;
function beginFullTexturePhaseV119(boot){
 if(fullTexturePhaseV119){clearTimeout(fullTexturePhaseV119.timer);fullTexturePhaseV119.ctrl.abort();}
 if(typeof AbortController!=='function'){fullTexturePhaseV119=null;return;}
 const ctrl=new AbortController(),phase={ctrl,timer:setTimeout(()=>ctrl.abort(),15000)};
 fullTexturePhaseV119=phase;fullTextureStatsV119.hits.length=0;fullTextureStatsV119.fallbacks.length=0;
 boot?.onClose?.(()=>{clearTimeout(phase.timer);ctrl.abort();});
}
function fullTexturePriorityV119(file){
 return /world-surfaces|worn_asphalt|gravel_road|gravelly_sand|rocky_trail|snow_04|brown_mud_rocks/.test(file)?0:/world-macro-ground|leaves_forest_ground|dry_ground_rocks|snow_03/.test(file)?1:2;
}
globalThis.rallyFullTexturesV119=fullTextureStatsV119;
async function fullTextureVerifyV119(bytes,meta){
 if(bytes.byteLength!==meta.bytes)throw Error('Full texture length mismatch');
 const h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
 if(h!==meta.sha256)throw Error('Full texture digest mismatch');
}
async function fullTextureFetchV119(url,meta,boot,signal,local=false){
 const opts={signal,cache:'force-cache'};
 const response=await globalThis.fetch(url,boot?boot.options(opts):opts);
 if(!response.ok)throw Error('Full texture unavailable '+response.status);
 const raw=await response.arrayBuffer();await fullTextureVerifyV119(raw,meta);boot?.check();return raw;
}
async function fullTextureImageV119(raw,m){
 const im=await createImageBitmap(new Blob([raw],{type:m.file.endsWith('.jpg')?'image/jpeg':'image/webp'}),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
 if(im.width!==m.size[0]||im.height!==m.size[1]){im.close();throw Error('Full texture dimension mismatch')}
 return im;
}
function tryFullTextureV119(n,boot){
 const m=fullTextureCandidateV119(n),phase=fullTexturePhaseV119;if(!m||!phase)return null;
 // A single decoded upgrade at a time; no simultaneous giant CPU allocations.
 // Existing pregame upload/mipmap creation remains unchanged.
 const work=fullTextureQueueV119.catch(()=>{}).then(async()=>{
  boot?.check();const ctrl=phase.ctrl;if(phase!==fullTexturePhaseV119||ctrl.signal.aborted){fullTextureStatsV119.fallbacks.push({file:n,reason:'HQ boot time budget exhausted'});return null;}
  try{
   let raw,source='site';
   try{raw=await fullTextureFetchV119('assets/'+m.file,m,boot,ctrl.signal,true);}
   catch(error){
    boot?.check();if(ctrl.signal.aborted)throw error;
    source='repo';const combined=new Uint8Array(m.bytes);let next=0;const offsets=[];let offset=0;
    for(const part of m.parts){offsets.push(offset);offset+=part.bytes}
    if(offset!==m.bytes)throw Error('Full texture chunk metadata mismatch');
    // Small bounded chunks; at most three concurrent bodies and no duplicate
    // full-size blob copies beyond one final contiguous image buffer.
    await Promise.all(Array.from({length:Math.min(3,m.parts.length)},async()=>{while(next<m.parts.length){
     const i=next++,part=m.parts[i];const bytes=await fullTextureFetchV119(fullTextureRepoV119+part.file,part,boot,ctrl.signal);
     combined.set(new Uint8Array(bytes),offsets[i]);
    }}));
    raw=combined.buffer;await fullTextureVerifyV119(raw,m);
   }
   const im=await fullTextureImageV119(raw,m);
   try{boot?.check();}catch(error){im.close();throw error;}
   // Include compact local baseline in offline descriptor even on an HQ hit.
   rallyBootV85.seen('assets/'+n);
   fullTextureStatsV119.hits.push({file:n,size:m.size,source,bytes:m.bytes});return im;
  }catch(error){boot?.check();fullTextureStatsV119.fallbacks.push({file:n,reason:error?.message||'Unavailable'});return null;}
  finally{/* Shared absolute 15-second phase; later maps do not extend it. */}
 });
 fullTextureQueueV119=work.then(()=>{},()=>{});return work;
}
// FULL_TEXTURE_V119_END
