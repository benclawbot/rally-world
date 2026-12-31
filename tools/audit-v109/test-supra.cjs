'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),zlib=require('node:zlib');
const {context}=require('../test_stage_entry.cjs'),header=require('../audit-v101/image-header.cjs');
const m=JSON.parse(fs.readFileSync('docs/audit-v109/supra-model.json')),v=m.meta;
const wait=async(fn,ms=120000)=>{const start=Date.now();while(!fn()){if(Date.now()-start>ms)throw Error('test timeout');await new Promise(r=>setTimeout(r,50));}};
const verify=(f,sha)=>{const b=fs.readFileSync('dist/assets/'+f);assert.equal(crypto.createHash('sha256').update(b).digest('hex'),sha);return b};
(async()=>{
 const raw=zlib.gunzipSync(verify(v.file,v.sha256)),count=raw.readUInt32LE(12),solid=raw.readUInt32LE(16);
 assert.equal(raw.subarray(0,8).toString(),'FIRCAR01');assert.equal(raw.readUInt32LE(8),v.vertices);assert.equal(count,298720*3);assert.equal(raw.length,24+v.vertices*32+count*4);
 const roles=new Set(),joints=new Set();
 for(let i=0;i<count;i++){const k=raw.readUInt32LE(24+v.vertices*32+i*4);assert(k<v.vertices);const tag=raw[24+k*32+23];assert.equal(tag%32===2,i>=solid);roles.add(tag%32);joints.add(tag>>5);}
 assert.deepEqual([...joints].sort(),[0,1,2,3,4]);for(const tag of [17,2,23,24,25,26,27,28,29,30,31])assert(roles.has(tag),'missing material role '+tag);
 assert.deepEqual(header(verify(m.paint.file,m.paint.sha)),[4096,4096]);assert.deepEqual(header(verify(m.low.file,m.low.sha)),[1024,1024]);verify(m.thumb.file,m.thumb.sha);
 // Real hashed entry and full asset decoding through the production UI; WebGL is instrumented.
 let sys=context('',{},true,{x:-11246,z:-2602},{mobile:false,search:'?mode=world&x=-11246&z=-2602&start=1&car=supra&graphics=low&qa=1'});
 const c=sys.c,n=sys.node,canvas=n('#showroom');c.cancelAnimationFrame=()=>{};
 const fallback=c.createImageBitmap;c.createImageBitmap=async(blob,opts)=>{if(blob.type!=='image/webp'&&blob.type!=='image/png')return fallback(blob,opts);const [width,height]=header(Buffer.from(await blob.arrayBuffer()));return {width,height,close(){}};};
 await wait(()=>c.stageTest||sys.log.some(x=>x.startsWith('ERROR')));
 assert(c.stageTest,sys.log.slice(-50).join('\n'));assert.equal(c.stageTest.run.c.world!=null,true);
 assert(sys.log.some(x=>x.includes(v.file)));assert(sys.log.some(x=>x.includes(m.low.file)));assert(!sys.log.some(x=>x.startsWith('ERROR')),sys.log.slice(-10).join('\n'));
 const cards=n('#cars').children;assert.equal(cards.length,7);let car=cards.find(x=>x.dataset.car==='supra');assert(car.innerHTML.includes('Toyota Supra DEKZTRAX #34'));assert(car.innerHTML.includes(m.thumb.file));assert(car.innerHTML.includes('street estimate'));
 canvas.clientWidth=900;canvas.clientHeight=380;canvas.setPointerCapture=()=>{};
 n('#garage-open').click();await wait(()=>n('#car-status').textContent===''&&canvas.style.opacity===1);
 const run=c.stageTest.run,world=run.c.world,position=run.c.pose;
 cards.find(x=>x.dataset.car==='bmw').click();await wait(()=>n('#car-status').textContent===''&&canvas.style.opacity===1);await n('#accept-car').onclick();assert.equal(c.stageTest.run,run);assert.equal(run.c.world,world);assert.equal(run.c.pose,position);
 n('#garage-open').click();car.click();await wait(()=>n('#car-status').textContent===''&&canvas.style.opacity===1);await n('#accept-car').onclick();assert.equal(c.stageTest.run,run);assert.equal(run.c.world,world);
 assert(new URL(c.location.href).searchParams.get('car')==='supra');
 run.reset(false);for(let i=0;i<400;i++)run.tick(1/120,{gas:1,auto:true});assert(run.vel>1);assert(Number.isFinite(run.vel));
 let s=context('fafe',{'firPass.car':'supra'},false,null,{mobile:false});await wait(()=>s.c.stageTest||s.log.some(x=>x.startsWith('ERROR')));assert(s.c.stageTest,s.log.join('\n'));assert.equal(s.node('#cars').children.length,4);assert(!s.node('#cars').children.some(x=>x.dataset.car==='supra'));assert(!s.log.some(x=>x.includes(v.file)));
 assert(!sys.log.some(x=>x.startsWith('ERROR')),sys.log.filter(x=>x.startsWith('ERROR')).join('\n'));
 console.log(JSON.stringify({meshTriangles:count/3,roles:[...roles],joints:[...joints],worldGarageCount:cards.length,stageGarageCount:s.node('#cars').children.length,worldDriveSpeedKmh:run.vel*3.6,drawCalls:sys.draws.n,passed:true,verification:'Production UI/physics and asset decoding with instrumented WebGL; actual native GLES screenshot separate.'}));
})().catch(e=>{console.error(e);process.exitCode=1;});
