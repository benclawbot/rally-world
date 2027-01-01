'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict'),{performance}=require('perf_hooks');
const src=fs.readFileSync(process.argv[2],'utf8'),ctx={console,TextDecoder,URLSearchParams,location:{search:'?mode=world&x=-11246&z=-2602'},matchMedia:()=>({matches:false}),innerWidth:960,innerHeight:540,devicePixelRatio:1,addEventListener(){}};
const cut=src.indexOf('var Cn=');assert(cut>0);vm.createContext(ctx);vm.runInContext(src.slice(0,cut)+';globalThis.qa={RallyWorld,WorldRender};})();',ctx);
const {RallyWorld,WorldRender:R}=ctx.qa,w=RallyWorld.get(),poses=[[-8150,-5573],[3094,-5324],[-10227,-3881],[-11246,-2602],[-4300,-4200],[-3800,240],[8917,776],[-11527,3074],[7100,5200],[12100,5450],[10450,2600]];
let seed=912731,rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
const morph=(x,z,ox,oz)=>{let v=Math.max(0,Math.min(1,(Math.hypot(x-ox,z-oz)-385)/155));return v*v*(3-2*v);};
const vertex=(a,i,stride,ox,oz)=>Math.fround(a[i*stride+2])+Math.fround(a[i*stride+12])*morph(a[i*stride],a[i*stride+1],ox,oz);
const results={terrainSamples:0,roadSamples:0,seamSamples:0,near:0,morph:0,coarse:0,oldWorstFloat:0,oldFloating:0,newWorstFloat:-Infinity,maxNumericError:0,maxRoadError:0,terrainTiles:0,accentChecks:0,ms:0};
for(const [x,z] of poses)for(const step of [8,32]){
 const ix=Math.floor(x/256),iz=Math.floor(z/256),a=R.makeTerrain(w,ix,iz,step,true),g=R.plantGridV121(a,ix,iz,step),N=a.gridN;results.terrainTiles++;
 for(let i=0;i<150;i++){
  const row=Math.floor(rand()*(N-1)),col=Math.floor(rand()*(N-1)),u=rand(),v=rand(),q=row*N+col,x0=ix*256+(col+u)*step,z0=iz*256+(row+v)*step;
  const angle=rand()*6.2831853,d=[90,360,400,460,535,580,900][i%7],ox=x0-d*Math.cos(angle),oz=z0-d*Math.sin(angle);
  const A=vertex(a,q,13,ox,oz),B=vertex(a,q+1,13,ox,oz),C=vertex(a,q+N+1,13,ox,oz),D=vertex(a,q+N,13,ox,oz),ref=u>=v?A*(1-u)+B*(u-v)+C*v:A*(1-v)+C*u+D*(v-u);
  const slope={},actual=R.plantHeightV121(g,x0,z0,ox,oz,slope),err=Math.abs(actual-ref);assert(err<.0002,err);results.maxNumericError=Math.max(results.maxNumericError,err);
  const h=.25+rand()*1.7,alphaPad=.10*h,old=R.lattice(w,x0,z0)-.085*h+alphaPad-ref,now=actual-R.plantBurialV121(h,'cover')+alphaPad-ref;
  results.oldWorstFloat=Math.max(results.oldWorstFloat,old);if(old>.035)results.oldFloating++;results.newWorstFloat=Math.max(results.newWorstFloat,now);assert(now<-.02);
  assert(Number.isFinite(slope.plantGX)&&Number.isFinite(slope.plantGZ));results.terrainSamples++;results[d<385?'near':step===32||d>540?'coarse':'morph']++;
 }
 if(step===8){
  const sample=new Float32Array(26),xx=ix*256+123,zz=iz*256+137;
  sample[0]=sample[13]=xx;sample[1]=sample[14]=zz;sample[2]=sample[15]=R.plantHeightV121(g,xx,zz,xx,zz)+.2;sample[11]=20;sample[24]=21;
  const before=sample.slice(),expected=R.plantHeightV121(g,xx,zz,xx+1000,zz)-R.plantHeightV121(g,xx,zz,xx,zz);R.plantAccentV121(sample,g,null);
  assert(Math.abs((before[2]-sample[2])-.065)<.0001);assert(Math.abs(sample[12]-expected)<.0001);for(let j=13;j<26;j++)assert.equal(sample[j],before[j]);results.accentChecks++;
  const road=R.makeRoad(w,ix,iz),index=R.plantRoadIndexV121(road);
  if(index)for(let q=0;q<road.length;q+=52){
   const tag=Math.round(road[q+11]);if(tag<50||tag>58||rand()>.05)continue;
   const x0=(road[q]+road[q+13]+road[q+26])/3,z0=(road[q+1]+road[q+14]+road[q+27])/3;
   for(const d of [200,475,700]){const ox=x0-d,oz=z0,ref=[q/13,q/13+1,q/13+2].reduce((y,k)=>y+vertex(road,k,13,ox,oz)/3,0);
    const hits=R.plantRoadHitsV121(index,x0,z0,[]),actual=R.plantRoadHeightV121(hits,ox,oz);assert(actual>=ref-.006,actual+' '+ref);results.maxRoadError=Math.max(results.maxRoadError,Math.max(0,ref-actual));results.roadSamples++;}
  }
  const n=R.makeTerrain(w,ix+1,iz,32,true),coarse=R.plantGridV121(n,ix+1,iz,32);
  for(let k=0;k<=32;k++){const x0=(ix+1)*256,z0=iz*256+8*k,ox=x0-800,oz=z0,ha=R.plantHeightV121(g,x0,z0,ox,oz),hb=R.plantHeightV121(coarse,x0,z0,ox,oz);assert(Math.abs(ha-hb)<.0003);results.seamSamples++;}
 }
}
assert(results.roadSamples>100);assert(results.oldFloating>100);console.log(JSON.stringify(results,null,2));
