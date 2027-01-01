'use strict';
// Extract exactly the expanded program pairs actually passed by the shipping
// HTML entry to WebGL; the next test really compiles and links each pair.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {context,catalog}=require('../audit-v119/entry-fixture.cjs');
const profiles={
 'low-sdr':{graphics:'low',renderer:'Intel Iris Xe Graphics',hdr:false,mobile:false},
 'auto-hdr':{graphics:'auto',renderer:'Intel Iris Xe Graphics',hdr:true,mobile:false},
 'medium-hdr':{graphics:'medium',renderer:'AMD Radeon 780M',hdr:true,mobile:false},
 'high-sdr':{graphics:'high',renderer:'NVIDIA GeForce RTX 3060',hdr:false,mobile:false},
 'ultra-hdr':{graphics:'ultra',renderer:'NVIDIA GeForce RTX 3060',hdr:true,mobile:false,msaa:true},
 'mobile-sdr':{graphics:'low',renderer:'Adreno',hdr:false,mobile:true},
};
const profile=process.argv[2],p=profiles[profile];assert(p,'unknown profile');const out=process.argv[3];assert(out);const picks=process.argv.slice(4),pairs=new Map(),results=[];
async function main(){
 for(const slug of picks.length?picks:['',...catalog.map(d=>d.id),'world']){
  const world=slug==='world',id=slug||'fir-pass',q=new URLSearchParams({qa:'1',start:'1',car:'supra',graphics:p.graphics,visual124:'1',csm124:'1'});
  if(world){q.set('mode','world');q.set('x','-11246');q.set('z','-2602');}else if(slug)q.set('stage',slug);
  const keys=new Set();const sys=context(world?'':slug,{'firPass.car':'supra'},true,world?{x:-11246,z:-2602}:null,{...p,search:'?'+q, captureShaders(shader){const k=crypto.createHash('sha256').update(JSON.stringify(shader)).digest('hex');keys.add(k);if(!pairs.has(k))pairs.set(k,{shader,contexts:[]});}});
  const start=Date.now();while(!sys.c.stageTest&&!sys.log.some(x=>x.startsWith('ERROR'))&&Date.now()-start<240000)await new Promise(r=>setTimeout(r,20));
  assert(sys.c.stageTest,`${profile}/${id}: ${sys.log.filter(x=>x.startsWith('ERROR')).join('\n')}`);const g=sys.c.stageTest.run;g.reset(false);for(let i=0;i<120;i++)g.tick(1/120,{gas:1,auto:true});assert(g.vel>0&&Number.isFinite(g.vel));assert(sys.draws.n>0&&sys.draws.maxTextureUnit<32);assert(keys.size>0);
  for(const k of keys)pairs.get(k).contexts.push(`${profile}/${id}`);
  results.push({stage:id,profile,programs:keys.size,draws:sys.draws.n,maxTextureUnit:sys.draws.maxTextureUnit,speed:g.vel*3.6});console.log('PASS',profile,id,keys.size,sys.draws.maxTextureUnit,Math.round(g.vel*3.6));
  fs.writeFileSync(out,JSON.stringify({results,pairs:[...pairs]}));
 }
}
main().catch(e=>{console.error(e.stack);process.exitCode=1});
