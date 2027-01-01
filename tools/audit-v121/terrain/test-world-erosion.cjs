"use strict";const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),crypto=require('crypto');
const [base,cand,worker]=process.argv.slice(2);function open(f){const s=fs.readFileSync(f,'utf8'),c={console,Math,TextDecoder,URLSearchParams,location:{search:'?mode=world'},matchMedia:()=>({matches:false}),innerWidth:640,innerHeight:360,devicePixelRatio:1,addEventListener(){},postMessage(){}};vm.createContext(c);let stop=s.indexOf('var Cn=');
if(stop>=0)vm.runInContext(s.slice(0,stop)+';globalThis.W=RallyWorld.get();})();',c);else {vm.runInContext(s,c);c.W=c.WorldGeography.create(61);}
return {w:c.W,r:c.WorldRender,sha:crypto.createHash('sha256').update(s).digest('hex')};}
const A=open(base),B=open(cand),C=open(worker),w=B.w,wa=A.w,wc=C.w;
let roadDeltaMax=0,roadSamples=0,shoreDeltaMax=0,shoreSamples=0,workerMax=0,worldMax=0,worldChanged=0,nativeContactMax=0,contactN=0,allRoadLength=0;
assert.equal(wa.edges.length,w.edges.length);assert.equal(wa.nodes.length,w.nodes.length);assert.equal(wa.lakes.length,w.lakes.length);
for(const e of w.edges){
 const a=wa.edges[e.id];assert.equal(a.length,e.length);assert.equal(a.points.length,e.points.length);allRoadLength+=a.length;
 for(let i=0;i<e.points.length;i++){
 const p=e.points[i],q=e.points[Math.min(e.points.length-1,i+1)],r=e.points[Math.max(i-1,0)],dx=q.x-r.x,dz=q.z-r.z,ln=Math.hypot(dx,dz)||1;
 const aP=a.points[i];assert.equal(aP.x,p.x);assert.equal(aP.y,p.y);assert.equal(aP.z,p.z);
 for(const off of [-e.width*.5-4,0,e.width*.5+4]){
  const x=p.x-dz/ln*off,z=p.z+dx/ln*off;
  roadDeltaMax=Math.max(roadDeltaMax,Math.abs(w.erosionDeltaV115(x,z)-wa.erosionDeltaV115(x,z)));roadSamples++;
  if(i%12===0){
   nativeContactMax=Math.max(nativeContactMax,Math.abs(A.r.driveHeight(wa,x,z)-B.r.driveHeight(w,x,z)));contactN++;
  }
 }
 }
}
for(const j of w.junctions){for(const ang of [0,Math.PI/4,Math.PI/2,3*Math.PI/4,Math.PI,5*Math.PI/4,3*Math.PI/2,7*Math.PI/4])for(const rr of [0,j.radius,j.radius+5]){const x=j.x+rr*Math.cos(ang),z=j.z+rr*Math.sin(ang);roadDeltaMax=Math.max(roadDeltaMax,Math.abs(w.erosionDeltaV115(x,z)-wa.erosionDeltaV115(x,z)));roadSamples++;}}
for(const l of w.lakes){const a=wa.lakes[l.id];assert.equal(a.level,l.level);assert.equal(a.shoreline.length,l.shoreline.length);for(let k=0;k<l.shoreline.length;k++){const p=l.shoreline[k],aP=a.shoreline[k];assert.equal(aP.x,p.x);assert.equal(aP.z,p.z);for(const off of [-15,0,15,50]){const x=p.x+p.nx*off,z=p.z+p.nz*off;shoreDeltaMax=Math.max(shoreDeltaMax,Math.abs(w.erosionDeltaV115(x,z)-wa.erosionDeltaV115(x,z)));shoreSamples++;}}}
for(let z=-8950;z<=9000;z+=157)for(let x=-15980;x<=16000;x+=167){const d=w.erosionDeltaV115(x,z)-wa.erosionDeltaV115(x,z);worldMax=Math.max(worldMax,Math.abs(d));worldChanged+=d!==0;workerMax=Math.max(workerMax,Math.abs(w.erosionDeltaV115(x,z)-wc.erosionDeltaV115(x,z)));if((x+z)%5===0){const a=wa.terrainHeight(x,z),b=w.terrainHeight(x,z),c=wc.terrainHeight(x,z);assert(Math.abs(b-a-d)<1e-8);assert(Math.abs(b-c)<1e-8);}}
const out={nodes:w.nodes.length,edges:w.edges.length,roadLengthKm:allRoadLength/1000,lakes:w.lakes.length,roadSamples,roadDeltaMax,shoreSamples,shoreDeltaMax,contactN,nativeContactMax,worldMax,worldChanged,workerMax,pass:roadDeltaMax===0&&shoreDeltaMax===0&&nativeContactMax===0&&workerMax===0&&worldChanged>1000};console.log(JSON.stringify(out,null,2));assert(out.pass);
