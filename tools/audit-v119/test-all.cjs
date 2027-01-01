'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path'),assert=require('node:assert/strict'),header=require(path.resolve('tools/audit-v101/image-header.cjs'));
const {context,catalog}=require('./entry-fixture.cjs');const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function ready(sys){let start=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<240000)await delay(20);assert(sys.c.stageTest,sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));return sys.c.stageTest;}
async function until(f,ms=30000){let start=Date.now();while(!f()){if(Date.now()-start>ms)throw Error('Garage timeout');await delay(20);}}
(async()=>{
const stages=[],pairs=new Map;const captureShaders=q=>{const digest=crypto.createHash("sha256").update(JSON.stringify(q)).digest("hex");pairs.set(digest,q);};
for(const slug of process.argv.includes('--world-only')?[]:['',...catalog.map(d=>d.id)]){
 const sys=context(slug,{'firPass.car':'supra'},true,null,{mobile:false,captureShaders}),st=await ready(sys),g=st.run;assert.equal(sys.node('#cars').children.length,4);assert.equal(g.c.stage?.id||'',slug);g.reset(false);for(let i=0;i<300;i++)g.tick(1/120,{gas:1,auto:true});assert(g.vel>1);assert(Number.isFinite(g.vel));assert(sys.draws.n>0);assert(sys.draws.maxTextureUnit>=0&&sys.draws.maxTextureUnit<32);
 const maps=sys.c.rallyFullTexturesV119;assert(maps?.hits?.length>0,'full texture path not executed '+slug+' '+JSON.stringify(maps));stages.push({stage:slug||'fir-pass',speedKmh:g.vel*3.6,draws:sys.draws.n,maxTextureUnit:sys.draws.maxTextureUnit,fullTextures:maps.hits,textureFallbacks:maps.fallbacks});console.log('PASSED',slug||'fir-pass','HQ',maps.hits.length);
}
if(process.argv.includes('--stages-only')){if(process.env.RALLY_SHADER_CAPTURE)fs.writeFileSync(process.env.RALLY_SHADER_CAPTURE,JSON.stringify([...pairs]));console.log(JSON.stringify({passed:true,stages,uniqueShaderPairs:pairs.size},null,2));return;}
const sys=context('',{},true,{x:-11246,z:-2602},{mobile:false,captureShaders,search:'?mode=world&x=-11246&z=-2602&start=1&car=supra&graphics=low&qa=1'});
const c=sys.c,n=sys.node,canvas=n('#showroom');c.cancelAnimationFrame=()=>{};
const fallback=c.createImageBitmap;c.createImageBitmap=async(blob,opts)=>{if(blob.type!=='image/webp'&&blob.type!=='image/png')return fallback(blob,opts);const [width,height]=header(Buffer.from(await blob.arrayBuffer()));return {width,height,close(){}};};
const st=await ready(sys);const maps=sys.c.rallyFullTexturesV119;assert(maps?.hits?.length>0,JSON.stringify(maps));const worldTextureHits=maps.hits.slice(),worldTextureFallbacks=maps.fallbacks.slice();const run=st.run,world=run.c.world;assert.equal(n('#cars').children.length,7);canvas.clientWidth=900;canvas.clientHeight=380;canvas.setPointerCapture=()=>{};
const cars=[];
for(const id of ['works','a3','gr','i20','bmw','ferrari','supra']){
 n('#garage-open').click();await until(()=>n('#car-status').textContent===''&&canvas.style.opacity===1);
 const card=n('#cars').children.find(b=>b.dataset.car===id);assert(card,id);const position=run.c.pose;card.click();await until(()=>n('#car-status').textContent===''&&canvas.style.opacity===1);
 await n('#accept-car').onclick();assert.equal(c.stageTest.run,run);assert.equal(run.c.world,world);assert.equal(run.c.pose,position);assert.equal(new URL(c.location.href).searchParams.get('car'),id);
 run.reset(false);for(let i=0;i<240;i++)run.tick(1/120,{gas:1,auto:true});assert(run.vel>1&&Number.isFinite(run.vel));assert(sys.draws.maxTextureUnit<32);
 cars.push({id,speedKmh:run.vel*3.6,draws:sys.draws.n,maxTextureUnit:sys.draws.maxTextureUnit});
}
assert(!sys.log.some(x=>x.startsWith('ERROR')),sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));
if(process.env.RALLY_SHADER_CAPTURE)fs.writeFileSync(process.env.RALLY_SHADER_CAPTURE,JSON.stringify([...pairs]));
console.log(JSON.stringify({passed:true,stages,cars,worldTextureHits,worldTextureFallbacks,uniqueShaderPairs:pairs.size,method:'production HTML asset loading, physics and garage with instrumented WebGL; hard 32-unit activeTexture gate; native image checks separate'},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
