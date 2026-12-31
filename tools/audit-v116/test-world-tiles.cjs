"use strict";const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),crypto=require('crypto'),performance=require('perf_hooks').performance;
const [base,cand,worker]=process.argv.slice(2);function open(f){const s=fs.readFileSync(f,'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){},postMessage(){}};vm.createContext(c);let stop=s.indexOf('var Cn=');
if(stop>=0)vm.runInContext(s.slice(0,stop)+';globalThis.W=RallyWorld.get();})();',c);else {vm.runInContext(s,c);c.W=c.WorldGeography.create(61);}
return {w:c.W,r:c.WorldRender};}
const A=open(base),B=open(cand),C=open(worker),tests=[];
function meshSHA(mesh){const a=Float64Array.from(mesh),b=Float64Array.from(mesh.transition||[]);return crypto.createHash('sha256').update(Buffer.from(a.buffer)).update(Buffer.from(b.buffer)).digest('hex')}
for(const [name,x,z] of [['Glacier',-8148,-5571],['Redstone',4022,5078],['Pinehaven',-11246,-2602],['Highland',-2240,-4500],['Sunset Mesa',14176,1908],['Greenvale',-3840,900]]){
 const ix=Math.floor(x/256),iz=Math.floor(z/256),step=32;
 const ms=performance.now(),a=A.r.makeTerrain(A.w,ix,iz,step,true),m1=performance.now(),b=B.r.makeTerrain(B.w,ix,iz,step,true),m2=performance.now(),c=C.r.makeTerrain(C.w,ix,iz,step,true),m3=performance.now();
 assert.equal(a.length,b.length);assert.equal(meshSHA(b),meshSHA(c));
 const rA=A.r.makeRoad(A.w,ix,iz),rB=B.r.makeRoad(B.w,ix,iz),rC=C.r.makeRoad(C.w,ix,iz);assert.equal(meshSHA(rA),meshSHA(rB));assert.equal(meshSHA(rB),meshSHA(rC));
 let count=0,max=0;for(let i=2;i<a.length;i+=13){let d=Math.abs(a[i]-b[i]);if(d>1e-7)count++;max=Math.max(max,d);}
 tests.push({name,ix,iz,step,vertices:a.length/13,changedHeightVertices:count,maxDelta:max,roadVertices:rA.length/13,roadHashExact:true,workerMeshAndTransitionHashExact:true,ms:[m1-ms,m2-m1,m3-m2].map(x=>+x.toFixed(2))});
}
console.log(JSON.stringify({terrainTests:tests,pass:true},null,2));
