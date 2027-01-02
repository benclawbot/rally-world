'use strict';const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const dirs=['baseline','pruned'];
const entries=['rally-284b9ea5126774f8.js','rally-c3d0c08b9cd8251f.js','world-geometry-worker-d61e4179bc68adf2.js','world-geometry-worker-af84fab7e496c540.js'];
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{
 let pairs=[];
 for(const entry of entries){const results=[];
  for(const dir of dirs){
   const d=dir+'/dist/',s=fs.readFileSync(d+entry,'utf8'),a=s.indexOf('var RallyWorldAssets='),marker="return {parse,load,transform};",b=s.indexOf("})();",s.indexOf(marker,a))+5;assert(a>=0&&b>a);
   const fetches=[];const context={URL,TextDecoder,DataView,Uint8Array,Float32Array,ArrayBuffer,DecompressionStream,Response,Blob,crypto:crypto.webcrypto,fetch:async url=>{
    const p=new URL(url,'http://localhost/').pathname.slice(1);const buf=fs.readFileSync(d+p);fetches.push({path:p,sha:sha(buf),bytes:buf.length});return new Response(buf)}};
   vm.createContext(context);vm.runInContext(s.slice(a,b)+';globalThis.api=RallyWorldAssets;',context);
   const v=await context.api.load();const models=Object.fromEntries(Object.entries(v).map(([k,v])=>[k,{quads:v.quads,sha:sha(Buffer.from(v.vertices.buffer)),bounds:v.bounds}]));
   assert.equal(fetches.length,2);assert(fetches[0].path==='assets/openworld/world-assets.json');assert(fetches[1].path==='assets/openworld/world-assets-bc07248f3e0443.bin.gz');
   results.push({fetches,models});
  }
  assert.equal(JSON.stringify(results[0]),JSON.stringify(results[1]));pairs.push({entry,models:Object.keys(results[0].models).length,exact:true,data:results[0]});
 }
 console.log(JSON.stringify({pairs},null,2));
})().catch(e=>{console.error(e);process.exit(1)})
