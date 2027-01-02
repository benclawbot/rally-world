#!/usr/bin/env python3
"""Keep full WRC fetches bounded and concurrent. No stage data/physics changes."""
from pathlib import Path
import sys
a,b=map(Path,sys.argv[1:3]);s=a.read_text()
start=s.index(' async function bytes(path,hash){',s.index('const RallyFullWRCV132='))
end=s.index('  let assets;',start)
old=s[start:end]
assert "assets/full-wrc-v135/manifest.json" in old and "assets/full-wrc-v136/manifest.json" in old
new=""" // RW_STAGE_LOAD_V137: route, regional architecture, elevation, and
 // classified cover fetches overlap. Cache only the small immutable manifests.
 const stageManifestsV137=new Map();
 async function boundedFetchV137(path,ms,decode){
  rallyBootV85.seen(path);
  const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),ms);
  try{const r=await fetch(path,{signal:ctrl.signal});if(!r.ok)throw Error('Stage data could not load: '+r.status);return await decode(r);}
  finally{clearTimeout(timer);}
 }
 async function bytes(path,hash,ms=45000){
  const b=await boundedFetchV137(path,ms,r=>r.arrayBuffer());
  if(hash&&globalThis.crypto?.subtle){const d=new Uint8Array(await crypto.subtle.digest('SHA-256',b));const actual=Array.from(d,v=>v.toString(16).padStart(2,'0')).join('');if(actual!==hash)throw Error('Stage asset integrity check failed');}
  return b;
 }
 async function unpack(b){return await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}
 function stageManifestV137(path){
  // Offline packaging must see the manifest even if previously decoded.
  rallyBootV85.seen(path);
  let p=stageManifestsV137.get(path);
  if(!p){p=boundedFetchV137(path,8000,r=>r.json()).catch(error=>{stageManifestsV137.delete(path);throw error;});stageManifestsV137.set(path,p);}
  return p;
 }
 async function sidecarV137(stage,path,label){
  try{const list=await stageManifestV137(path),item=list[stage.id];
   if(item?.path&&item?.sha256)return JSON.parse(new TextDecoder().decode(await unpack(await bytes(item.path,item.sha256,12000))));
  }catch(error){console.warn(label+' unavailable:',error.message);}
  return null;
 }
 async function fetchStage(stage){
  const route=bytes(stage.fullPack,stage.fullSha).then(unpack).then(a=>JSON.parse(new TextDecoder().decode(a)));
  const houses=stage.houseFile?bytes(stage.houseFile,stage.houseSha,12000).then(unpack).then(a=>new Float32Array(a)).catch(error=>{console.warn('Regional architecture unavailable:',error.message);return null;}):null;
  const visuals=sidecarV137(stage,'assets/full-wrc-v135/manifest.json','Detailed visual elevation');
  const cover=sidecarV137(stage,'assets/full-wrc-v136/manifest.json','Land-cover classification');
  const results=await Promise.allSettled([route,houses,visuals,cover]);
  if(results[0].status==='rejected')throw results[0].reason;
  const [payload,house,visualTerrain,landCover]=results.map(v=>v.status==='fulfilled'?v.value:null);
  if(payload.id!==stage.id||Math.abs(payload.lengthKm*1000-stage.length)>1.1)throw Error('Full stage route does not match selection');
  if(house)payload.house=house;
  if(visualTerrain)payload.visualTerrain=visualTerrain;
  if(landCover)payload.landCover=landCover;
"""
s=s[:start]+new+s[end:]
b.write_text(s)
