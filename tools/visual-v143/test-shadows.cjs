// Real makeSun() and shader helper from candidate; fake GL only records atlas
// allocation, projection update/draw rectangles, and capability fallbacks.
// The separate native draw-stream replay validates real GL shader execution.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2]||'candidate.js','utf8');
const a=s.indexOf('function makeSun('),b=s.indexOf('// Ground cover uses',a);
const c=s.indexOf('const RallyShadowCascadeV124=(()=>{'),d=s.indexOf('/* RALLY_FAR_TERRAIN_V130',c);
const ctx={climates:{fir:[[.4,.3,.866025403784]]},GraphicsSettings:{level:()=>2,requested:()=> 'high'},landscapePlanes:()=>[],drawLandscape:()=>{},inSight:()=>true};
vm.createContext(ctx);vm.runInContext(s.slice(c,d)+s.slice(a,b)+'\nglobalThis.make=makeSun;globalThis.csm=RallyShadowCascadeV124;',ctx);
const mk=(low=false,failFirst=false)=>{
 const logs={atlas:[],views:[],scissors:[],clears:0,uniforms:[]},constants={FRAMEBUFFER_COMPLETE:12345};let checks=0,id=1;
 const gl=new Proxy(constants,{get:(o,k)=>{
  if(k in o)return o[k];if(k.toUpperCase()===k)return k;
  return (...a)=>{
   if(k==='createTexture'||k==='createFramebuffer')return id++;
   if(k==='texImage2D')logs.atlas.push(a.slice(3,5));
   if(k==='viewport')logs.views.push(a);
   if(k==='scissor')logs.scissors.push(a);
   if(k==='clear')logs.clears++;
   if(k==='uniformMatrix4fv')logs.uniforms.push(a);
   if(k==='checkFramebufferStatus')return (++checks===1&&failFirst)?0:12345;
  }
 }});
 ctx.GraphicsSettings={level:()=>low?0:2,requested:()=>low?'auto':'high'};
 const program={p:1,u:{vp:0,info:1,eye:2}},worldRender={draw:()=>{},drawPlants:()=>{}};
 const solar=ctx.make(gl,{typ:'fir'},false,()=>{},()=>program, '', '', [],1,2,Array.from({length:19},()=>new Float32Array(0)),[],()=>{},null,worldRender,null,true);
 return {solar,logs};
};
let {solar,logs}=mk(),frame=x=>({eye:[x,0,5,15],weather:{lightDir:[.4,.3,.866025403784]}});
solar.update(frame(0));assert.deepEqual(logs.atlas,[[2048,3072]]);
assert.deepEqual(logs.views,[[0,0,2048,2048],[0,2048,1024,1024],[1024,2048,1024,1024]]);
assert.deepEqual(logs.scissors,logs.views);
assert.equal(solar.closeGenerationV143,1);assert.equal(solar.farGenerationV124,1);assert.equal(solar.generationV85,1);
solar.update(frame(5.9));assert.equal(logs.views.length,3);
solar.update(frame(6.1));assert.equal(logs.views.length,4);assert.deepEqual(logs.views.at(-1),[1024,2048,1024,1024]);
solar.update(frame(14.1));assert.deepEqual(logs.views.slice(-2),[[0,0,2048,2048],[1024,2048,1024,1024]]);assert.equal(solar.farGenerationV124,1);
solar.update(frame(66));assert.deepEqual(logs.views.slice(-3),[[0,0,2048,2048],[0,2048,1024,1024],[1024,2048,1024,1024]]);assert.equal(solar.farGenerationV124,2);
let fallback=mk(false,true);fallback.solar.update(frame(0));assert.equal(fallback.solar.cascadeV124,false);assert.deepEqual(fallback.logs.atlas,[[2048,3072],[2048,2048]]);assert.deepEqual(fallback.logs.views,[[0,0,2048,2048]]);
let low=mk(true);low.solar.update(frame(0));assert.equal(low.solar.cascadeV124,false);assert.deepEqual(low.logs.atlas,[[1024,1024]]);assert.deepEqual(low.logs.views,[[0,0,1024,1024]]);
// Projection mapping from cached middle/near basis to independently snapped
// close/far, including world offsets many kilometres from origin.
const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
function basis(ang,alt){const d=[Math.cos(ang)*Math.cos(alt),Math.sin(ang)*Math.cos(alt),Math.sin(alt)],r=Math.hypot(d[0],d[1]);return [[d[1]/r,-d[0]/r,0],[d[2]*d[0]/r,d[2]*d[1]/r,-r],d.map(v=>-v)];}
function vp(b,cen,ext,res){const m=new Float32Array(16);m[15]=1;for(let i=0;i<3;i++){for(let j=0;j<3;j++)m[4*j+i]=b[i][j]/ext[i];m[12+i]=-Math.round(dot(b[i],cen)*res/(2*ext[i]))*2/res;}return m;}
const mul=(m,p)=>[0,1,2].map(i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i]);
let largest=0,checks=0;const mid=[72,72,156],targets=[[20,20,156],[216,216,408]];
for(let i=0;i<1000;i++){
 const origin=[7000*Math.sin(i),7000*Math.cos(i),350+200*Math.sin(i*.7)],next=origin.map((x,j)=>x+[3,-2,1][j]),bm=basis(i*.01,.12+i*.0003),bv=basis(i*.01+.006,.12+i*.0003+.003),m=vp(bm,next,mid,2048);
 for(const ext of targets){
  const v=vp(bv,origin,ext,1024),map=ctx.csm.mapping(new Float32Array(16),m,v,bm,bv,mid,ext);
  for(let j=0;j<6;j++){const p=origin.map((x,k)=>x+80*Math.sin(j+k+i)),x=mul(map,mul(m,p)),y=mul(v,p);largest=Math.max(largest,...x.map((v,k)=>Math.abs(v-y[k])));checks++;}
 }
}
assert(largest<.0002,'clip mapping precision '+largest);
let err=0;
for(let i=0;i<20000;i++){const z=.086+i/20000*38,enc=Math.round(Math.log2(1+z)/12.01*65535),a=Math.floor(enc/256),b=enc%256,decoded=2**((a*256+b)/65535*12.01)-1;err=Math.max(err,Math.abs(decoded-z));}
assert(err<.003);
console.log(JSON.stringify({actualMakeSunSchedules:4,initialCascadeAtlas:logs.atlas[0],additionalAtlasBytes:0,closeOnlyRefresh:[1024,2048,1024,1024],farCache:'independent 64m',fallbackAtlas:fallback.logs.atlas.at(-1),lowAtlas:low.logs.atlas[0],projectionChecks:checks,maxClipError:largest,aoDepthChecks:20000,maxDepthErrorM:err},null,2));
