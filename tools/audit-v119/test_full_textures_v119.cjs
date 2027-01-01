const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto').webcrypto;
const source=fs.readFileSync(require('node:path').join(__dirname,'full-texture-runtime-v119.js'),'utf8');
const buf=Buffer.from('source-detail-test-material');
const sha=crypto=>require('node:crypto').createHash('sha256').update(crypto).digest('hex');
const parts=[buf.subarray(0,10),buf.subarray(10)],m={file:'full-v119/a.webp',sha256:sha(buf),bytes:buf.length,size:[2048,2048],parts:parts.map((p,i)=>({file:'full-v119/chunks/a.part-'+i,bytes:p.length,sha256:sha(p)}))};
function context({local=false,corrupt=false,search='',cap=16384,memory=8,level=2,missing=false}={}){
 const seen=[],hits=[],GLOBALS={URLSearchParams,location:{search},AbortController,crypto,Blob,Uint8Array,Number,Array,Promise,GraphicsSettings:{level:()=>level},document:{getElementById:()=>({getContext:()=>({getParameter:()=>cap})})},navigator:{deviceMemory:memory},setTimeout,clearTimeout,globalThis:null,rallyBootV85:{seen:u=>seen.push(u)},createImageBitmap:async()=>({width:2048,height:2048,close(){}})};
 GLOBALS.fetch=async(url)=>{hits.push(url);let b;
 if(url==='assets/'+m.file&&local)b=buf;
 else if(url.includes('raw.githubusercontent')&&!missing){const i=Number(url.slice(-1));b=corrupt&&i===1?Buffer.from('X'.repeat(parts[i].length)):parts[i];}
 return {ok:!!b,status:b?200:404,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}};
 GLOBALS.globalThis=GLOBALS;vm.createContext(GLOBALS);
 vm.runInContext(source.replace('/*V119_MANIFEST*/',JSON.stringify({'old.jpg':m})),GLOBALS);
 return {G:GLOBALS,seen,hits};
}
(async()=>{
 let p=context({local:true});p.G.beginFullTexturePhaseV119(null);assert.ok(await p.G.tryFullTextureV119('old.jpg'));assert.equal(p.hits.length,1);assert.equal(p.G.rallyFullTexturesV119.hits[0].source,'site');assert.deepEqual(p.seen,['assets/old.jpg']);p.G.beginFullTexturePhaseV119(null);
 p=context();p.G.beginFullTexturePhaseV119(null);assert.ok(await p.G.tryFullTextureV119('old.jpg'));assert.equal(p.hits.length,3);assert.equal(p.G.rallyFullTexturesV119.hits[0].source,'repo');p.G.beginFullTexturePhaseV119(null);
 p=context({corrupt:true});p.G.beginFullTexturePhaseV119(null);assert.equal(await p.G.tryFullTextureV119('old.jpg'),null);assert.equal(p.G.rallyFullTexturesV119.fallbacks.length,1);p.G.beginFullTexturePhaseV119(null);
 p=context({missing:true});p.G.beginFullTexturePhaseV119(null);assert.equal(await p.G.tryFullTextureV119('old.jpg'),null);p.G.beginFullTexturePhaseV119(null);
 p=context({search:'?fullTextures=0',level:2});assert.equal(p.G.fullTextureCandidateV119('old.jpg'),null);assert.equal(p.G.lowSelectionV119(),false);
 p=context({search:'?fullTextures=0',level:0});assert.equal(p.G.fullTextureCandidateV119('old.jpg'),null);assert.equal(p.G.lowSelectionV119(),true);
 p=context({level:0,memory:4});assert.equal(p.G.fullTextureCandidateV119('old.jpg'),null);assert.equal(p.G.lowSelectionV119(),true);
 p=context({level:2,cap:1024});assert.equal(p.G.fullTextureCandidateV119('old.jpg'),null);assert.equal(p.G.lowSelectionV119(),false);
 p=context({level:0,memory:8});assert.ok(p.G.fullTextureCandidateV119('old.jpg'));assert.equal(p.G.lowSelectionV119(),false);
 p=context({local:true});p.G.beginFullTexturePhaseV119(null);vm.runInContext('fullTexturePhaseV119.ctrl.abort()',p.G);assert.equal(await p.G.tryFullTextureV119('old.jpg'),null);assert.equal(p.hits.length,0);
 console.log('10 loader checks passed: local priority, content-addressed repo fallback, corruption/missing fallback, baseline and constrained Low policy, phase abort and zero network requests.');
 process.exit(0);
})().catch(e=>{console.error(e);process.exit(1)});
