'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto'),assert=require('node:assert/strict'),zlib=require('zlib'),{pathToFileURL}=require('node:url');
const cwd=path.resolve('stage/dist'),src=fs.readFileSync(path.join(cwd,'rally.js'),'utf8');
const source=src.slice(0,src.indexOf('var Cn='))+';globalThis.qaTrafficLoad=RallyWorldTrafficRender.load;})();';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const manifest=JSON.parse(fs.readFileSync('codec-manifest.json','utf8'));
async function run(mode){
 const log=[],imports=[];const loc=new URL('http://localhost/?qa=1&mode=world&gpuCodec=1');
 const c={console,TextDecoder,URLSearchParams,URL,Uint8Array,Int16Array,Uint32Array,Float64Array,DataView,Blob,Response,DecompressionStream,AbortController,ArrayBuffer,crypto:crypto.webcrypto,setTimeout,clearTimeout,atob,btoa,location:loc,document:{baseURI:loc.href,createElement:()=>({getContext:()=>({})})},navigator:{onLine:mode!=='offline',userAgent:mode==='coarse'?'Android QA':'Desktop QA'},matchMedia:()=>({matches:mode==='coarse'}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){},
 fetch:async u=>{const x=new URL(u,loc),p=x.pathname.slice(1);log.push(p);assert(x.origin===loc.origin&&p.startsWith('assets/')&&!p.includes('..'));if(mode==='missing'&&p.includes('gpu-v143/'))return new Response('',{status:404});let b=fs.readFileSync(path.join(cwd,p));if(mode==='corrupt'&&p.includes('gpu-v143/'))b[0]^=1;return new Response(b);},
 createImageBitmap:async blob=>({bytes:(await blob.arrayBuffer()).byteLength,close(){}})
 };if(mode==='noWasm')c.WebAssembly=undefined;
 vm.createContext(c);vm.runInContext(source,c,{importModuleDynamically:async spec=>{imports.push(spec);if(mode==='modulefail')throw Error('QA codec module unavailable');const p=new URL(spec).pathname.slice(1);return import(pathToFileURL(path.join(cwd,p)).href);}});
 const data=await c.qaTrafficLoad();let rawChecks=0,rawBytes=0;
 for(const [id,record] of Object.entries(data))for(const [field,m] of [['bytes',record.meta.npc||record.meta],['far',record.meta.npcFar],['close',record.meta.npcClose]]){
  const raw=record[field];if(!raw){assert(field==='close'&&mode==='coarse'&&id==='bmw'||!m);continue;}
  const original=fs.readFileSync(path.join(cwd,'assets',m.file));assert.equal(sha(original),m.sha256);assert.equal(sha(Buffer.from(raw)),sha(zlib.gunzipSync(original)));rawChecks++;rawBytes+=raw.byteLength;
 }
 const result={mode,mesh:c.rallyGPUCodecPilotV143.mesh,fallback:c.rallyGPUCodecPilotV143.fallback,imports,pilotFetch:log.filter(p=>p.includes('gpu-v143/')),originalFetch:log.filter(p=>p.endsWith('.gz')&&!p.includes('gpu-v143/')),rawChecks,rawBytes,atlasBytes:data.atlas.bytes};
 if(mode==='success'||mode==='coarse'){assert.equal(result.mesh.length,5);assert.equal(result.fallback.length,0);assert.equal(result.rawChecks,mode==='coarse'?5:6)}
 else{assert.equal(result.mesh.length,0);assert.equal(result.rawChecks,6);assert.equal(result.originalFetch.length,6);if(['offline','noWasm'].includes(mode)){assert.equal(result.imports.length,0);assert.equal(result.pilotFetch.length,0);}else assert.equal(result.fallback.length,5);}
 return result;
}
(async()=>{const results=[];for(const mode of ['success','modulefail','corrupt','missing','offline','noWasm','coarse'])results.push(await run(mode));console.log(JSON.stringify(results,null,2));})().catch(e=>{console.error(e);process.exitCode=1});
