(async()=>{
/* Offline rendering QA: record the released renderer's real GLES-compatible draw
   stream in Node. No website, no browser emulation, and no fake scene geometry.
   replay_stage.py executes the stream in a native EGL pbuffer. */
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),zlib=require('zlib');const {performance}=require('perf_hooks');
const scene=Number(process.argv[2]||0),out=process.argv[3]||'/tmp/rally-frame';
const srcPath=process.argv[4]||'dist/rally.js',src=fs.readFileSync(srcPath,'utf8').replace('if(RallyWorld.enabled())Object.assign(fleet,streetFleet);','Object.assign(fleet,streetFleet);');
const words='ACTIVE_UNIFORMS 8B86 ARRAY_BUFFER 8892 CLAMP_TO_EDGE 812F COLOR_ATTACHMENT0 8CE0 COLOR_BUFFER_BIT 4000 COMPILE_STATUS 8B81 DEPTH_ATTACHMENT 8D00 DEPTH_BUFFER_BIT 0100 DEPTH_COMPONENT24 81A6 DEPTH_TEST 0B71 DYNAMIC_DRAW 88E8 ELEMENT_ARRAY_BUFFER 8893 FLOAT 1406 FRAGMENT_SHADER 8B30 FRAMEBUFFER 8D40 FRAMEBUFFER_COMPLETE 8CD5 LINEAR 2601 LINEAR_MIPMAP_LINEAR 2703 LINK_STATUS 8B82 MAX_TEXTURE_SIZE 0D33 RENDERBUFFER 8D41 REPEAT 2901 RGBA 1908 RGBA8 8058 RGBA16F 881A HALF_FLOAT 140B SCISSOR_TEST 0C11 STATIC_DRAW 88E4 TEXTURE0 84C0 TEXTURE_2D 0DE1 TEXTURE_MAG_FILTER 2800 TEXTURE_MIN_FILTER 2801 TEXTURE_WRAP_S 2802 TEXTURE_WRAP_T 2803 TRIANGLES 0004 TRIANGLE_STRIP 0005 UNSIGNED_BYTE 1401 UNSIGNED_INT 1405 VERTEX_SHADER 8B31'.split(' ');
const constants={};for(let i=0;i<words.length;i+=2)constants[words[i]]=parseInt(words[i+1],16);
Object.assign(constants,{DEPTH_COMPONENT:0x1902,TEXTURE_COMPARE_MODE:0x884c,COMPARE_REF_TO_TEXTURE:0x884e,TEXTURE_COMPARE_FUNC:0x884d,LEQUAL:0x203,LESS:0x201,
 READ_FRAMEBUFFER:0x8ca8,DRAW_FRAMEBUFFER:0x8ca9,SAMPLES:0x80a9,NONE:0,BLEND:0x0be2,SRC_ALPHA:0x0302,ONE_MINUS_SRC_ALPHA:0x0303,SHORT:0x1402,NEAREST:0x2600});
Object.assign(constants,{TEXTURE_3D:0x806f,TEXTURE_2D_ARRAY:0x8c1a,RG:0x8227,RG8:0x822b,TEXTURE_WRAP_R:0x8072,CULL_FACE:0x0b44,UNSIGNED_SHORT:0x1403});Object.assign(constants,{ZERO:0,ONE:1,ALPHA:0x1906,DEPTH_COMPONENT:0x1902});const commands=[],fd=fs.openSync(out+'.bin','w');let written=0,id=0;const obj=(kind)=>({i:++id,k:kind});
const bin=data=>{const b=ArrayBuffer.isView(data)?Buffer.from(data.buffer,data.byteOffset,data.byteLength):Buffer.from(data);let o=written;written+=b.length;fs.writeSync(fd,b);return{b:o,n:b.length};};
const rec=(name,args)=>commands.push([name,...args]);const typed=a=>Array.from(a),wrappers={};
const gl=new Proxy(constants,{get(t,k){
 if(k in t)return t[k];if(k in wrappers)return wrappers[k];
 if(/^[A-Z_0-9]+$/.test(k))throw Error('unknown constant '+k);
 return wrappers[k]=(...a)=>{
  if(k==='getExtension')return a[0]==='WEBGL_debug_renderer_info'?{UNMASKED_RENDERER_WEBGL:0x9246}:a[0]==='EXT_color_buffer_float'&&process.env.RALLY_HDR_PROFILE==='1'?{}:null;
  // Override only the game’s capability decision for controlled comparisons.
  // The EGL replay still names its actual device and is not a phone benchmark.
  if(k==='getParameter')return a[0]===0x9246?'Intel Iris Xe Graphics':a[0]===0x8b4d||a[0]===0x8872||a[0]===0x8b4c?32:16384;
  if(k==='getInternalformatParameter')return process.env.RALLY_MSAA_PROFILE==='4'?new Int32Array([4]):new Int32Array([]);
  if(k==='getShaderParameter')return true;
  if(k==='getProgramParameter')return a[1]===constants.ACTIVE_UNIFORMS?a[0].names.length:true;
  if(k==='getShaderInfoLog'||k==='getProgramInfoLog')return '';
  if(k==='getActiveUniform')return{name:a[0].names[a[1]]};
  if(k==='checkFramebufferStatus')return constants.FRAMEBUFFER_COMPLETE;
  if(k==='getError')return 0;
  if(k.startsWith('create')){const h=obj(k.slice(6));rec(k,[h.i,...a]);return h;}
  if(k==='shaderSource')a[0].src=a[1];
  if(k==='attachShader')(a[0].sh??=[]).push(a[1]);
  if(k==='linkProgram'){const uniforms=new Set();for(const sh of a[0].sh){for(const m of sh.src.matchAll(/\buniform\s+(?:highp\s+|mediump\s+|lowp\s+)?\w+\s+([\w\s,]+);/g))for(let n of m[1].split(','))uniforms.add(n.trim());}a[0].names=Array.from(uniforms);}
  if(k==='getUniformLocation')return {loc:a[0].i,s:a[1]};
  if(k==='bufferData'&&typeof a[1]!=='number')a[1]=bin(a[1]);
  if(k==='bufferSubData'){const v=a[2];a[2]=bin(a.length>=5?v.subarray(a[3],a[3]+a[4]):v);a.length=3;}
  if(k==='texSubImage3D'&&ArrayBuffer.isView(a[10]))a[10]=bin(a[10]);if(k==='texImage3D'&&ArrayBuffer.isView(a[9]))a[9]=bin(a[9]);if(k==='texImage2D'&&a.length===9&&ArrayBuffer.isView(a[8]))a[8]=bin(a[8]);if(k==='texImage2D'&&a.length===6)a[5]=a[5].file?{image:a[5].file}:{image:'dash',draws:dashDraws.slice()};
  if(k==='uniformMatrix4fv')a[2]=typed(a[2]);if(k==='uniform4fv'||k==='uniform3fv')a[1]=typed(a[1]);
  rec(k,a.map(x=>x?.i?{i:x.i}:x??null));
 };
}});
let dashDraws=[];
const dummy2d={fillStyle:"#000",strokeStyle:"#000",font:"10px monospace",textAlign:"left",lineWidth:1,
 fillRect(x,y,w,h){if(x===0&&y===0&&w===384&&h===192)dashDraws=[];dashDraws.push({kind:"rect",x,y,w,h,color:this.fillStyle})},
 fillText(value,x,y){dashDraws.push({kind:"text",value:String(value),x,y,color:this.fillStyle,font:this.font,align:this.textAlign})},
 strokeText(value,x,y){dashDraws.push({kind:"stroke",value:String(value),x,y,color:this.strokeStyle,font:this.font,align:this.textAlign,width:this.lineWidth})}};
const width=Number(process.env.RALLY_WIDTH||1000),height=Number(process.env.RALLY_HEIGHT||360),aspect=width/height;
const sweep=process.env.RALLY_SWEEP==='1',touch=process.env.RALLY_DEVICE==='touch';
const ctx={console,TextDecoder,URLSearchParams,performance,atob:b=>Buffer.from(b,"base64").toString("binary"),location:{search:"?qa=1&graphics=high&damage=off&visual124="+(process.env.RALLY_VISUAL124||"0")+"&csm124="+(process.env.RALLY_CSM124||"0")+"&car="+(process.env.RALLY_CAR||"works")+(process.env.QA_WORLD?"&mode=world&x="+(process.env.WORLD_X||0)+"&z="+(process.env.WORLD_Z||0):"")},matchMedia:()=>({matches:touch}),innerWidth:width,innerHeight:height,devicePixelRatio:1,addEventListener(){},document:{createElement:()=>({getContext:()=>dummy2d})}};
let weatherWorkers=[];
if(process.env.QA_WORLD_WORKERS){
 const {Worker}=require('node:worker_threads');
 const bridge=`const {parentPort,workerData}=require('node:worker_threads'),fs=require('fs');globalThis.postMessage=(v,t)=>parentPort.postMessage(v,t);new Function('module',fs.readFileSync(workerData.path,'utf8'))(undefined);parentPort.on('message',data=>globalThis.onmessage({data}));`;
 class WorkerAdapter{constructor(url){const name=path.basename(String(url));if(!/^world-geometry-worker-[a-f0-9]{16}\.js$/.test(name))throw Error('unexpected worker '+name);this.worker=new Worker(bridge,{eval:true,workerData:{path:path.resolve('dist',name)}});weatherWorkers.push(this.worker);this.worker.on('message',v=>this.onmessage?.({data:v}));this.worker.on('error',e=>this.onerror?.(e));this.worker.on('messageerror',e=>this.onmessageerror?.(e));}postMessage(v,t){this.worker.postMessage(v,t);}terminate(){return this.worker.terminate();}}
 Object.assign(ctx,{Worker:WorkerAdapter,URL,Float32Array,Float64Array,Uint16Array,Uint32Array,Int32Array,Uint8Array,ArrayBuffer,navigator:{hardwareConcurrency:8,deviceMemory:8}});
}
vm.createContext(ctx);vm.runInContext('let _r=12345;Math.random=()=>((_r=(Math.imul(_r,1664525)+1013904223)>>>0)/4294967296);',ctx);let cut=src.indexOf('var Cn=');if(cut==-1)throw Error('Renderer boundary changed.');
vm.runInContext(src.slice(0,cut)+';globalThis.qa={preload141:typeof whiteRidgePreloadV141!=="undefined"?whiteRidgePreloadV141:null,Hs,Sn,RallyCameraTransitionV128,Ri,RallyStage,ie,cockpitVariants,parseCockpitVariant,RallyWorld,RallyWorldAssets,RallyWorldWeather,WorldRender,rallyPreviewInput,nt,rallyWiperContacts,Tn,fullTextures:typeof fullTextureManifestV119!=="undefined"?fullTextureManifestV119:null};})();',ctx);
if(ctx.qa.preload141&&process.env.QA_WORLD){
 Object.assign(ctx,{Uint8Array,Uint32Array,Int16Array,DataView,Blob,Response,DecompressionStream,AbortController,setTimeout,clearTimeout,crypto:require('node:crypto').webcrypto,fetch:async(url)=>new Response(fs.readFileSync(path.join('dist',String(url))))});
 const pack=await ctx.qa.preload141();if(!pack)throw Error('White Ridge preload fallback');console.log('Verified sidecar before course creation',pack.sha256);
}
const assets={},base='dist/assets/';
const aliases=JSON.parse(src.match(/const leaves=(\{[^}]+\});/)?.[1]||'{}');
for(const file of ctx.qa.Ri){
 if(file.endsWith('.json'))assets[file]=JSON.parse(fs.readFileSync(base+file));
 else if(file.endsWith('.raw')){const b=zlib.gunzipSync(fs.readFileSync(base+file+'.gz'));assets[file]=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);}
 else assets[file]={file:aliases[file]||file,close(){}};
}
const selected=process.argv[5];
if(selected&&selected!=='fir-pass'){
 const descriptor=ctx.qa.RallyStage.find(selected);
 if(descriptor.id!==selected)throw Error("Unknown stage: "+selected);
 if(descriptor.fullWrc){
  const builder=ctx.RallyFullWRCBuilder,payload=JSON.parse(zlib.gunzipSync(fs.readFileSync('dist/'+descriptor.fullPack)));
  const visual='dist/assets/full-wrc-v135/'+descriptor.id+'.json.gz';if((src.includes('full-wrc-stage-worker-v135.js')||src.includes('full-wrc-stage-worker-v136.js')||src.includes('full-wrc-stage-worker-v137.js')||src.includes('full-wrc-stage-worker-v138.js')||src.includes('full-wrc-stage-worker-v139.js')||src.includes('full-wrc-stage-worker-v140.js')||src.includes('full-wrc-stage-worker-v141.js')||src.includes('full-wrc-stage-worker-v142.js'))&&fs.existsSync(visual))payload.visualTerrain=JSON.parse(zlib.gunzipSync(fs.readFileSync(visual)));
  const cover='dist/assets/full-wrc-v136/'+descriptor.id+'.json.gz';
  if(src.includes('landCoverV136')&&fs.existsSync(cover))payload.landCover=JSON.parse(zlib.gunzipSync(fs.readFileSync(cover)));
  const hi='dist/assets/full-wrc-v139/'+descriptor.id+'.json.gz';if(src.includes('visualTerrainHighRes')&&fs.existsSync(hi))payload.visualTerrainHighRes=JSON.parse(zlib.gunzipSync(fs.readFileSync(hi)));
  const hi140='dist/assets/full-wrc-v140/'+descriptor.id+'.json.gz';if((src.includes('full-wrc-stage-worker-v140.js')||src.includes('full-wrc-stage-worker-v141.js')||src.includes('full-wrc-stage-worker-v142.js'))&&fs.existsSync(hi140))payload.visualTerrainHighRes=JSON.parse(zlib.gunzipSync(fs.readFileSync(hi140)));
  const hi142='dist/assets/full-wrc-v142/'+descriptor.id+'.json.gz';if(src.includes('assets/full-wrc-v142/manifest.json')&&fs.existsSync(hi142))payload.visualTerrainHighRes=JSON.parse(zlib.gunzipSync(fs.readFileSync(hi142)));
  const raw=zlib.gunzipSync(fs.readFileSync('dist/'+descriptor.houseFile));payload.house=new Float32Array(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
  const stageAssets=builder.build(descriptor,payload);builder.attachHeight(stageAssets['course.json'],payload);Object.assign(assets,stageAssets);
 }else{ const b=zlib.gunzipSync(fs.readFileSync(base+'stage-tour/'+descriptor.pack));
 Object.assign(assets,ctx.qa.RallyStage.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),descriptor));}

}

const raw=assets["earth.raw"],course=assets["course.json"],ranges=assets["ranges.json"],a=new Float32Array(raw);
const before=require('node:crypto').createHash('sha256').update(Buffer.from(raw)).digest('hex');
const t=performance.now(),guarded=ctx.RallyPhase0RoadWearBuffer(raw,course.stage,course,ranges),elapsed=performance.now()-t;
const b=new Float32Array(guarded);let changed=0,road=0;
for(let i=0;i<a.length;i+=12){if(a[i+11]===1)road++;for(let j=0;j<12;j++)if(a[i+j]!==b[i+j]){if(j!==10||a[i+11]!==1)throw Error('unexpected mutation');changed++;}}
const after=require('node:crypto').createHash('sha256').update(Buffer.from(raw)).digest('hex');if(before!==after)throw Error('original mutated');
if(raw.byteLength>96*1024*1024&&guarded!==raw)throw Error('memory fallback not exact');
if(raw.byteLength<=96*1024*1024&&guarded===raw)throw Error('unexpected no-op');
console.log(JSON.stringify({id:course.stage.id,length:course.length,rawBytes:raw.byteLength,guardBytes:96*1024*1024,guardFallback:guarded===raw,roadVertices:road,changed,originalHashUnchanged:before===after,elapsedMs:elapsed}));
fs.closeSync(fd);
})().catch(e=>{console.error(e);process.exitCode=1});
