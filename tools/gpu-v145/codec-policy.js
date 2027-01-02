/* RW GPU codec pilot: explicit gpuCodec=1; current original assets remain authoritative. */
const RallyGPUCodecV143=(()=>{
'use strict';
const cfg=__RW_CODEC_MANIFEST__,base='assets/gpu-v143/';
const enabled=()=>RallyGPUTextureV143.setting('gpuCodec')&&globalThis.navigator?.onLine!==false&&!globalThis.BUNDLE;
const telemetry={mesh:[],texture:[],fallback:[]},readyImages=new WeakMap();
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function verified(file,bytes,sha,signal){
 if(!globalThis.crypto?.subtle)throw Error('integrity unavailable');
 const res=await globalThis.fetch(base+file,{signal});if(!res.ok)throw Error('codec HTTP '+res.status);
 const b=await res.arrayBuffer();if(b.byteLength!==bytes||await digest(b)!==sha)throw Error('codec integrity');
 return b;
}
async function deadline(task,ms){
 let id;const controller=new AbortController();
 try{return await Promise.race([task(controller.signal),new Promise((_,reject)=>{id=setTimeout(()=>{controller.abort();reject(Error('codec deadline'));},ms);})]);}
 finally{clearTimeout(id);}
}
function decodeMeshopt(packed,m,dec){
 if(packed.byteLength<32)throw Error('mesh codec truncated');
 const a=new Uint8Array(packed),d=new DataView(packed),vb=d.getUint32(0,true),ib=d.getUint32(4,true);
 if(vb===0||ib===0||32+vb+ib!==packed.byteLength)throw Error('mesh codec bounds');
 const header=new DataView(packed,8,24),nv=header.getUint32(8,true),ni=header.getUint32(12,true),stride=header.getUint32(20,true);
 const magic=String.fromCharCode(...a.subarray(8,16));
 if(magic!=='FIRCAR01'||nv!==m.vertices||ni!==m.indices||stride!==m.stride||24+nv*stride+ni*4!==m.rawBytes||m.rawBytes>16*1024*1024)throw Error('mesh codec shape');
 const out=new Uint8Array(m.rawBytes);out.set(a.subarray(8,32));
 dec.decodeVertexBuffer(out.subarray(24,24+nv*stride),nv,stride,a.subarray(32,32+vb));
 dec.decodeIndexSequence(out.subarray(24+nv*stride),ni,4,a.subarray(32+vb));
 return out.buffer;
}
let meshModule=null;
async function mesh(meta,dependencies={}){
 if(!enabled()||!globalThis.WebAssembly||!globalThis.DecompressionStream||!globalThis.crypto?.subtle)return null;
 const m=cfg.meshes[meta?.file];if(!m||m.sourceSHA!==meta.sha256)return null;
 try{
  return await deadline(async signal=>{
   const dec=(await (meshModule ||= (dependencies.importModule||(()=>import(new URL(base+'meshopt/meshopt_decoder.mjs',location.href).href)))())).MeshoptDecoder;
   if(!dec.supported)throw Error('meshopt unsupported');await dec.ready;
   const compressed=await (dependencies.fetchVerified||verified)('meshopt/'+m.file,m.meshoptGzipBytes,m.meshoptSHA,signal);
   const packed=await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const raw=decodeMeshopt(packed,m,dec);
   if(await digest(raw)!==m.rawSHA)throw Error('mesh reconstruction integrity');
   telemetry.mesh.push({file:meta.file,bytes:compressed.byteLength,raw:raw.byteLength});return raw;
  },4000);
 }catch(e){telemetry.fallback.push({file:meta.file,reason:String(e?.message||e)});return null;}
}
let basis=null;
function script(signal){
 return new Promise((resolve,reject)=>{
  const s=document.createElement('script');s.src=base+cfg.script.file;
  s.integrity='sha256-'+btoa(String.fromCharCode(...cfg.script.sha.match(/../g).map(x=>parseInt(x,16))));
  const clean=()=>{s.onload=null;s.onerror=null;signal.removeEventListener('abort',abort)};
  const abort=()=>{clean();s.remove();reject(Error('Basis deadline'))};
  signal.addEventListener('abort',abort,{once:true});
  s.onload=()=>{clean();if(typeof BASIS==='function')resolve(BASIS);else reject(Error('Basis unavailable'))};
  s.onerror=()=>{clean();reject(Error('Basis script unavailable'))};document.head.append(s);
 });
}
async function prime(image,name){
 if(!enabled()||name!=='bark.jpg'||image?.width!==cfg.bark.width||image?.height!==cfg.bark.height||!globalThis.WebAssembly||!globalThis.crypto?.subtle)return image;
 try{
  const prepared=await deadline(async signal=>{
   const [bytes,wasm,init]=await Promise.all([verified(cfg.bark.file,cfg.bark.bytes,cfg.bark.sha,signal),verified(cfg.wasm.file,cfg.wasm.bytes,cfg.wasm.sha,signal),script(signal)]);
   const mod=await (basis ||= init({wasmBinary:new Uint8Array(wasm)}));mod.initializeBasis();
   return {bytes,mod};
  },4000);
  readyImages.set(image,prepared);
 }catch(e){telemetry.fallback.push({file:name,reason:String(e?.message||e)});}
 return image;
}
function select(gl){
 // ETC1S ETC2/BC1 demonstrated equivalent high quality on this opaque source.
 const etc=gl.getExtension('WEBGL_compressed_texture_etc');if(etc)return {code:0,format:etc.COMPRESSED_RGB8_ETC2,name:'ETC2'};
 const bc=gl.getExtension('WEBGL_compressed_texture_s3tc');if(bc)return {code:2,format:bc.COMPRESSED_RGB_S3TC_DXT1_EXT,name:'BC1'};
 const astc=gl.getExtension('WEBGL_compressed_texture_astc');if(astc)return {code:10,format:astc.COMPRESSED_RGBA_ASTC_4x4_KHR,name:'ASTC'};
 return null;
}
function upload(gl,image){
 const p=readyImages.get(image);if(!p)return false;
 readyImages.delete(image);let f=null;
 try{
  const target=select(gl);if(!target){telemetry.fallback.push({file:'bark.jpg',reason:'No supported compressed texture format'});return false;}
  if(gl.isContextLost?.())throw Error('graphics context lost');
  f=new p.mod.KTX2File(new Uint8Array(p.bytes));
  if(!f.isValid()||!f.isETC1S()||f.getHasAlpha()||f.getLayers()>1||f.getFaces()!==1||f.getWidth()!==image.width||f.getHeight()!==image.height||f.getLevels()!==Math.floor(Math.log2(Math.max(image.width,image.height)))+1||!f.startTranscoding())throw Error('Basis incompatible asset');
  let bytes=0;
  // Decode all levels first. Any WASM failure leaves the original texture untouched.
  const levels=[];
  for(let l=0;l<f.getLevels();l++){const dim=f.getImageLevelInfo(l,0,0),b=new Uint8Array(f.getImageTranscodedSizeInBytes(l,0,0,target.code));
   if(dim.origWidth!==Math.max(1,image.width>>l)||dim.origHeight!==Math.max(1,image.height>>l)||!f.transcodeImage(b,l,0,0,target.code,0,-1,-1))throw Error('Basis level mismatch');
   bytes+=b.length;levels.push({dim,b});}
  for(let l=0;l<levels.length;l++){const {dim,b}=levels[l];gl.compressedTexImage2D(gl.TEXTURE_2D,l,target.format,dim.origWidth,dim.origHeight,0,b);if(gl.getError()!==gl.NO_ERROR)throw Error('compressed upload rejected');}
  telemetry.texture.push({name:'bark.jpg',format:target.name,bytes});return true;
 }catch(e){telemetry.fallback.push({file:'bark.jpg',reason:String(e?.message||e)});return false;}
 finally{if(f){f.close();f.delete();}}
}
if(typeof location!=='undefined'&&new URLSearchParams(location.search).get('qa')==='1')globalThis.rallyGPUCodecPilotV143=telemetry;
return {mesh,prime,select,upload,decodeMeshopt,telemetry};
})();
